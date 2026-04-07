"""
ingest_file_descriptions.py — Generate LLM descriptions for every TV3 source
file and store them as embeddings in the `file_descriptions` pgvector table.

Each file gets a single concise natural-language description produced by GPT.
The description is then embedded and upserted into `file_descriptions`.

The agent's `search_file_descriptions` tool queries this table so it can decide
*which files to open* before reading their raw content with `read_file`.

Usage:
    cd tv3_agent
    python scripts/ingest_file_descriptions.py

Optional flags:
    --project GW.Televisit.SystemManager   — regenerate only one project
    --dry-run                              — print descriptions without touching DB or APIs
    --no-skip-existing                     — re-describe files that already have a row

Environment variables required (same as ingest_code.py):
    AZURE_OPENAI_ENDPOINT
    AZURE_OPENAI_API_KEY
    AZURE_OPENAI_API_VERSION
    AZURE_OPENAI_DEPLOYMENT_NAME        — chat model for description generation
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT   — embedding model
    DATABASE_URL
"""

import argparse
import os
import sys
import time
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from openai import AzureOpenAI

# ── Config ─────────────────────────────────────────────────────────────────────

load_dotenv(Path(__file__).parent.parent / ".env")

AZURE_OPENAI_ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT"]
AZURE_OPENAI_API_KEY = os.environ["AZURE_OPENAI_API_KEY"]
AZURE_OPENAI_API_VERSION = os.environ["AZURE_OPENAI_API_VERSION"]
AZURE_OPENAI_DEPLOYMENT_NAME = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"]
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.environ.get(
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002"
)
DATABASE_URL = os.environ["DATABASE_URL"]

REPO_ROOT = Path(r"D:\GW\TV3\gw.televisit3")
SRC_ROOT = REPO_ROOT / "src"

# ── What to index ──────────────────────────────────────────────────────────────

PROJECTS = [
    ("GW.Televisit.SystemManager", "GW.Televisit.SystemManager"),
    ("GW.Televisit.Scheduler", "GW.Televisit.Scheduler"),
    ("GW.Televisit.Models", "GW.Televisit.Models"),
    ("GW.Televisit.Codecs", "GW.Televisit.Codecs"),
    ("GW.Televisit.Redis", "GW.Televisit.Redis"),
    ("SPS.Televisit3.VideoEngineManager", "SPS.Televisit3.VideoEngineManager"),
    ("sps.televisit3.web", "sps.televisit3.web"),
]

LANGUAGE_MAP = {
    ".cs": "csharp",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".json": "json",
    ".csproj": "xml",
}

SKIP_DIRS = {
    "bin", "obj", ".vs", ".git", "node_modules", "Migrations",
    ".next", "dist", "out", "__pycache__",
}

MAX_CONTENT_FOR_LLM = 6000
LLM_CALL_DELAY = 0.3

# ── File collection ────────────────────────────────────────────────────────────


def iter_source_files(project_dir: Path) -> list[Path]:
    results = []
    for path in project_dir.rglob("*"):
        if any(skip in path.parts for skip in SKIP_DIRS):
            continue
        if path.suffix.lower() in LANGUAGE_MAP:
            results.append(path)
    return sorted(results)


# ── LLM description generation ────────────────────────────────────────────────

_openai = AzureOpenAI(
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
)

DESCRIPTION_SYSTEM_PROMPT = """\
You are a senior software engineer documenting the TeleVisit 3 (TV3) codebase.
TV3 is a managed video visitation system for correctional facilities, built on
ASP.NET Core Web API (SystemManager + Scheduler), Next.js 15 frontend, Entity
Framework Core, and integrates Cisco/RoomOS/RMB video codecs with MediaMTX for
WebRTC live streaming.

Given a source file, write a concise description (3–6 sentences) that covers:
1. What this file does and its primary responsibility
2. The key classes, interfaces, controllers, or top-level constructs it defines
3. The domain concepts it handles (calls, codecs, recordings, inmates, permissions, etc.)
4. How it fits into the broader TV3 architecture

Rules:
- Be specific — name key types, methods, or patterns you see
- Do NOT just restate the filename; explain the CONTENT
- Do NOT include boilerplate ("This file is part of…")
- Keep it under 150 words
- Output ONLY the description text, no headings or markdown
"""


def describe_file(file_path: str, project: str, language: str, content: str) -> str:
    if len(content) > MAX_CONTENT_FOR_LLM:
        content = (
            content[:MAX_CONTENT_FOR_LLM]
            + "\n\n[... file truncated for description ...]"
        )

    user_message = (
        f"Project: {project}\n"
        f"File: {file_path}\n"
        f"Language: {language}\n\n"
        f"```{language}\n{content}\n```"
    )

    response = _openai.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT_NAME,
        messages=[
            {"role": "system", "content": DESCRIPTION_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.1,
        max_tokens=200,
    )
    return response.choices[0].message.content.strip()


# ── Embedding ──────────────────────────────────────────────────────────────────


def embed_texts(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    all_embeddings: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = _openai.embeddings.create(
            model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT, input=batch
        )
        all_embeddings.extend([item.embedding for item in response.data])
        if i + batch_size < len(texts):
            time.sleep(0.25)
    return all_embeddings


# ── Database ───────────────────────────────────────────────────────────────────


def get_existing_paths(conn) -> set[str]:
    with conn.cursor() as cur:
        cur.execute("SELECT file_path FROM file_descriptions")
        return {row[0] for row in cur.fetchall()}


def upsert_descriptions(conn, rows: list[dict]) -> int:
    with conn.cursor() as cur:
        for row in rows:
            vec_str = "[" + ",".join(map(str, row["embedding"])) + "]"
            cur.execute(
                """
                INSERT INTO file_descriptions
                    (file_path, project, language, description, embedding)
                VALUES (%s, %s, %s, %s, %s::vector)
                ON CONFLICT (file_path) DO UPDATE
                    SET project     = EXCLUDED.project,
                        language    = EXCLUDED.language,
                        description = EXCLUDED.description,
                        embedding   = EXCLUDED.embedding
                """,
                (
                    row["file_path"],
                    row["project"],
                    row["language"],
                    row["description"],
                    vec_str,
                ),
            )
    conn.commit()
    return len(rows)


def _flush(conn, rows: list[dict]) -> None:
    texts = [r["description"] for r in rows]
    print(f"      Embedding {len(texts)} descriptions...", end=" ", flush=True)
    embeddings = embed_texts(texts)
    for row, emb in zip(rows, embeddings):
        row["embedding"] = emb
    upsert_descriptions(conn, rows)
    print("done")


# ── Main ───────────────────────────────────────────────────────────────────────


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate LLM descriptions for TV3 source files and store embeddings."
    )
    parser.add_argument("--project", help="Process only this project (directory name)")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print descriptions without writing to DB or calling embedding API",
    )
    parser.add_argument(
        "--no-skip-existing",
        action="store_true",
        help="Re-describe files that already have a row in file_descriptions",
    )
    args = parser.parse_args()

    projects = PROJECTS
    if args.project:
        projects = [
            (d, label)
            for d, label in PROJECTS
            if d == args.project or label == args.project
        ]
        if not projects:
            print(f"ERROR: project '{args.project}' not in PROJECTS list.")
            sys.exit(1)

    print("TV3 Agent — File Description Ingestion")
    print(f"  Chat model:      {AZURE_OPENAI_DEPLOYMENT_NAME}")
    print(f"  Embedding model: {AZURE_OPENAI_EMBEDDING_DEPLOYMENT}")
    print("=" * 60)

    conn = None if args.dry_run else psycopg2.connect(DATABASE_URL)
    existing_paths: set[str] = set()
    if conn and not args.no_skip_existing:
        existing_paths = get_existing_paths(conn)
        if existing_paths:
            print(
                f"  Skipping {len(existing_paths)} already-described files "
                f"(use --no-skip-existing to force refresh)\n"
            )

    total_described = 0
    total_skipped = 0

    try:
        for dir_name, project_label in projects:
            project_dir = SRC_ROOT / dir_name
            if not project_dir.exists():
                print(f"  SKIP {dir_name} (directory not found at {project_dir})")
                continue

            files = iter_source_files(project_dir)
            if not files:
                print(f"  SKIP {dir_name} (no indexable files)")
                continue

            pending_files = []
            for f in files:
                rel = str(f.relative_to(REPO_ROOT)).replace("\\", "/")
                if rel in existing_paths:
                    total_skipped += 1
                else:
                    pending_files.append(f)

            if not pending_files:
                print(
                    f"  {project_label}: all {len(files)} files already described — skip"
                )
                continue

            print(
                f"\n  {project_label}: {len(pending_files)} files to describe "
                f"({len(files) - len(pending_files)} already done)"
            )

            described_rows: list[dict] = []
            for i, path in enumerate(pending_files, 1):
                rel_path = str(path.relative_to(REPO_ROOT)).replace("\\", "/")
                language = LANGUAGE_MAP.get(path.suffix.lower(), "text")

                try:
                    content = path.read_text(encoding="utf-8", errors="replace").strip()
                except Exception as e:
                    print(f"    [{i}/{len(pending_files)}] SKIP {path.name} — read error: {e}")
                    continue

                if not content:
                    print(f"    [{i}/{len(pending_files)}] SKIP {path.name} — empty file")
                    continue

                if args.dry_run:
                    print(f"    [{i}/{len(pending_files)}] {path.name} ({language})")
                    try:
                        desc = describe_file(rel_path, project_label, language, content)
                        print(f"      → {desc[:120]}{'...' if len(desc) > 120 else ''}")
                    except Exception as e:
                        print(f"      → LLM error: {e}")
                    total_described += 1
                    time.sleep(LLM_CALL_DELAY)
                    continue

                try:
                    desc = describe_file(rel_path, project_label, language, content)
                except Exception as e:
                    print(f"    [{i}/{len(pending_files)}] ERROR {path.name} — LLM failed: {e}")
                    time.sleep(1.0)
                    continue

                described_rows.append(
                    {
                        "file_path": rel_path,
                        "project": project_label,
                        "language": language,
                        "description": desc,
                    }
                )

                print(f"    [{i}/{len(pending_files)}] {path.name} — described ({len(desc)} chars)")
                time.sleep(LLM_CALL_DELAY)

                if len(described_rows) >= 16:
                    _flush(conn, described_rows)
                    total_described += len(described_rows)
                    described_rows = []

            if described_rows:
                if not args.dry_run:
                    _flush(conn, described_rows)
                total_described += len(described_rows)

    finally:
        if conn:
            conn.close()

    print()
    if args.dry_run:
        print(f"[DRY RUN] Would have described {total_described} files.")
    else:
        print(f"Done. Described {total_described} files, skipped {total_skipped} existing.")


if __name__ == "__main__":
    main()
