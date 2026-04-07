"""
code_search.py — Tool for searching TV3 source code via pgvector.

Tool:
    search_code(query, project, language) -> str
"""

from ..vectorstore import format_code_for_llm, search_code as _search_code


def search_code(
    query: str,
    project: str = "",
    language: str = "",
) -> str:
    """Search the TV3 source code using semantic similarity."""
    try:
        results = _search_code(
            query=query,
            project=project.strip() or None,
            language=language.strip() or None,
        )
        return format_code_for_llm(results)
    except Exception as e:
        return f"Code search error: {e}"


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_code",
            "description": (
                "Search the TV3 source code using semantic similarity. "
                "Use this when you need to find where a specific class, method, or feature "
                "is implemented, understand how a component works, locate files related to "
                "a bug or error, or explore the code structure of a project."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "What to search for, e.g. 'RecordingsController list endpoint', "
                            "'codec dial command implementation', "
                            "'call lifecycle state machine'."
                        ),
                    },
                    "project": {
                        "type": "string",
                        "description": (
                            "Optional. Filter to a specific project, e.g. "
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
    "search_code": search_code,
}

ALL_TOOLS = []
