"""
file_search.py — Tool for finding TV3 source files by semantic description.

Tool:
    search_file_descriptions(query, project, language) -> str

This tool queries the `file_descriptions` pgvector table, where each row holds an
LLM-generated natural language description of a single source file.  It returns
matching file paths with their descriptions, allowing the agent to decide which
files to open with `read_file` — without having to scan raw code.

Recommended agent workflow:
    1. search_file_descriptions(query)  → identify relevant files
    2. read_file(file_path)             → read exact content + line numbers
    3. search_code(query)               → drill down into specific code chunks
"""

from ..vectorstore import (
    format_file_descriptions_for_llm,
    search_file_descriptions as _search_file_descriptions,
)


def search_file_descriptions(
    query: str,
    project: str = "",
    language: str = "",
) -> str:
    """Find TV3 source files whose description matches a query."""
    try:
        results = _search_file_descriptions(
            query=query,
            project=project.strip() or None,
            language=language.strip() or None,
        )
        return format_file_descriptions_for_llm(results)
    except Exception as e:
        return f"File description search error: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_file_descriptions",
            "description": (
                "Find TV3 source files whose description matches a query. "
                "Use this FIRST when you need to locate which file implements a feature, "
                "class, or concept — before opening files with read_file. "
                "Each result shows the file path, its project, and a plain-English "
                "description of what it does. "
                "Use for questions like: 'Where is the recordings controller?', "
                "'Which file handles codec dial commands?', "
                "'Find the call scheduling service in the Scheduler'."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "What you are looking for, described naturally. "
                            "e.g. 'recording policy check and override', "
                            "'REST API controller for calls', "
                            "'codec dial and hangup implementation'."
                        ),
                    },
                    "project": {
                        "type": "string",
                        "description": (
                            "Optional. Restrict to one project, e.g. "
                            "'GW.Televisit.SystemManager', 'GW.Televisit.Scheduler', "
                            "'GW.Televisit.Codecs', 'GW.Televisit.Models', "
                            "'sps.televisit3.web', 'SPS.Televisit3.VideoEngineManager'. "
                            "Leave empty to search all projects."
                        ),
                    },
                    "language": {
                        "type": "string",
                        "description": (
                            "Optional. Filter by language: 'csharp', 'typescript', 'json', 'xml'. "
                            "Leave empty to search all languages."
                        ),
                    },
                },
                "required": ["query"],
            },
        },
    }
]

TOOL_FUNCTIONS = {
    "search_file_descriptions": search_file_descriptions,
}

ALL_TOOLS = []
