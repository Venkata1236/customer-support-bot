from typing import TypedDict, Optional


class SupportState(TypedDict):
    """
    Shared state that flows between all nodes in the graph.
    Every node reads from and writes to this state.
    """

    # --- User input ---
    user_query: str                     # Original query from user

    # --- Classification ---
    department: Optional[str]           # "hr" / "finance" / "tech" / "unknown"
    confidence: Optional[str]           # "high" / "low"

    # --- Response ---
    response: Optional[str]             # Final response to show user

    # --- Retry logic ---
    retry_count: Optional[int]          # How many times we've retried
    max_retries: int                    # Max retries allowed (default 3)

    # --- Chat history ---
    chat_history: Optional[list]        # List of past messages

    # --- Control ---
    current_node: Optional[str]         # Tracks which node is running
    error: Optional[str]                # Stores any error messages