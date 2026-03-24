def route_query(state: dict) -> str:
    """
    Conditional edge function.
    Reads state["department"] and routes to correct node.

    Returns:
        "hr"      → routes to hr_node
        "finance" → routes to finance_node
        "tech"    → routes to tech_node
        "retry"   → routes to retry_node
    """
    department = state.get("department", "unknown").lower()
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)

    print(f"\n🔀 [Router] Department: {department} | Retry: {retry_count}/{max_retries}")

    # --- Max retries hit — force retry node to show fallback ---
    if department == "unknown" and retry_count >= max_retries:
        print("   → Routing to retry (fallback)")
        return "retry"

    # --- Route based on department ---
    if department == "hr":
        print("   → Routing to HR node")
        return "hr"

    elif department == "finance":
        print("   → Routing to Finance node")
        return "finance"

    elif department == "tech":
        print("   → Routing to Tech node")
        return "tech"

    else:
        # unknown or anything else → retry
        print("   → Routing to Retry node")
        return "retry"


def route_after_retry(state: dict) -> str:
    """
    Conditional edge function after retry_node.
    If max retries reached → END
    Otherwise → back to classifier

    Returns:
        "classifier" → loops back to classify again
        "end"        → exits graph with fallback message
    """
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)
    department = state.get("department", "unknown")

    # Fallback triggered → end graph
    if department == "fallback":
        print("   → Routing to END (fallback reached)")
        return "end"

    # Max retries reached → end
    if retry_count >= max_retries:
        print("   → Routing to END (max retries)")
        return "end"

    # Still retrying → back to classifier
    print("   → Routing back to Classifier")
    return "classifier"
