"""
docs.py — Tool for searching vectorized TV3 documentation.

Tools exposed:
    search_tv3_docs — pgvector cosine-similarity search
"""

from ..vectorstore import format_docs_for_llm, search_docs


def search_tv3_docs(query: str) -> str:
    """
    Search the TeleVisit 3 documentation for information about how the system
    works. Use this tool when the user asks HOW to do something, asks about
    system architecture, API endpoints, call lifecycle, recording policies,
    codec types, permissions, streaming, reports, or troubleshooting.

    This searches across all TV3 documentation files (developer and operator docs).
    """
    try:
        docs = search_docs(query)
        return format_docs_for_llm(docs)
    except Exception as e:
        return f"Error searching documentation: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_tv3_docs",
            "description": (
                "Search the TeleVisit 3 documentation. Use this when the user asks HOW to "
                "do something, or about system architecture, API endpoints, call lifecycle, "
                "recording policies, codec types, permissions, streaming, reports, or "
                "troubleshooting. Searches all TV3 developer and operator docs."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "A natural-language question or keyword phrase describing "
                            "what you want to find in the docs."
                        ),
                    }
                },
                "required": ["query"],
            },
        },
    }
]

TOOL_FUNCTIONS = {
    "search_tv3_docs": search_tv3_docs,
}

# Legacy alias kept for backwards-compatibility with __init__.py aggregation
ALL_TOOLS = []
