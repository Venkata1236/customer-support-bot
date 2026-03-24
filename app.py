import os
import sys
from dotenv import load_dotenv
from graph.support_graph import build_support_graph, get_thread_config
from graph.state import SupportState

load_dotenv()


def print_separator():
    print("\n" + "=" * 60 + "\n")


def print_welcome():
    print_separator()
    print("🎧  CUSTOMER SUPPORT BOT — CLI MODE")
    print("    Powered by LangGraph + OpenAI")
    print_separator()
    print("Departments I can help with:")
    print("  👥 HR      — Leave, salary, benefits, onboarding")
    print("  💰 Finance — Invoices, expenses, budgets, reimbursements")
    print("  💻 Tech    — Software, hardware, VPN, passwords, IT support")
    print_separator()
    print("Commands:")
    print("  'quit'  → Exit")
    print("  'reset' → Start new session")
    print_separator()


def check_api_key():
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file.")
        sys.exit(1)
    print("✅ API key loaded.\n")


def run_cli():
    """
    Main CLI loop — runs the customer support bot in terminal.
    """
    print_welcome()
    check_api_key()

    # --- Build graph ---
    print("🔧 Building support bot...")
    graph = build_support_graph()
    thread_id = "cli_session_1"
    config = get_thread_config(thread_id)
    chat_history = []

    print("✅ Support bot ready!\n")
    print_separator()
    print("👋 Hello! I'm your Customer Support Assistant.")
    print("   How can I help you today?\n")

    while True:
        # --- Get user input ---
        try:
            user_input = input("You: ").strip()
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break

        if not user_input:
            continue

        # --- Handle commands ---
        if user_input.lower() == "quit":
            print("\n👋 Thank you for using Customer Support. Goodbye!")
            break

        elif user_input.lower() == "reset":
            print("\n🔄 Starting new session...\n")
            chat_history = []
            thread_id = f"cli_session_{os.urandom(4).hex()}"
            config = get_thread_config(thread_id)
            print("✅ New session started!\n")
            continue

        # --- Build state ---
        state: SupportState = {
            "user_query": user_input,
            "department": None,
            "confidence": None,
            "response": None,
            "retry_count": 0,
            "max_retries": 3,
            "chat_history": chat_history,
            "current_node": None,
            "error": None
        }

        # --- Run graph ---
        try:
            result = graph.invoke(state, config=config)

            response = result.get("response", "")
            department = result.get("department", "unknown")
            current_node = result.get("current_node", "")

            # --- Display department badge ---
            badges = {
                "hr":       "👥 [HR]",
                "finance":  "💰 [Finance]",
                "tech":     "💻 [Tech]",
                "retry":    "🔄 [Clarifying]",
                "fallback": "⚠️  [Support]"
            }
            badge = badges.get(department, "🎧 [Support]")

            print(f"\n{badge} Support Bot:")
            print(f"{response}\n")

            # --- Update chat history ---
            chat_history.append({
                "role": "user",
                "content": user_input
            })
            chat_history.append({
                "role": "assistant",
                "content": response
            })

        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


if __name__ == "__main__":
    run_cli()