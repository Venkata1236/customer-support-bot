import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()


def get_api_key():
    try:
        import streamlit as st
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


def retry_node(state: dict) -> dict:
    """
    Node — Handles unclear/unknown queries.
    Asks clarifying questions and loops back to classifier.
    Reads:  state["user_query"]
            state["retry_count"]
            state["max_retries"]
            state["chat_history"]
    Writes: state["response"]
            state["retry_count"]
            state["current_node"]
    """
    print("\n🔄 [Retry Node] Handling unclear query...")

    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)
    user_query = state.get("user_query", "")

    # --- Max retries reached — exit gracefully ---
    if retry_count >= max_retries:
        print(f"   Max retries ({max_retries}) reached — sending fallback response")
        fallback_response = """I'm sorry, I'm having trouble understanding your query. 

Here's how I can help you:

👥 **HR queries** — Leave, salary, onboarding, benefits, resignation
💰 **Finance queries** — Invoices, expenses, budgets, reimbursements  
💻 **Tech queries** — Software, hardware, VPN, passwords, IT support

Please try rephrasing your question with more details, or contact our support team directly:
📧 support@company.com
📞 +1-800-SUPPORT"""

        return {
            **state,
            "response": fallback_response,
            "retry_count": retry_count,
            "current_node": "retry",
            "department": "fallback"
        }

    # --- Ask clarifying question ---
    llm = ChatOpenAI(
        model_name="gpt-4o-mini",
        temperature=0.5,
        openai_api_key=get_api_key()
    )

    system_prompt = """You are a helpful customer support assistant.
The user's query was unclear and could not be routed to the correct department.
Your job is to ask ONE clear, specific clarifying question to understand what they need.

We have three departments:
- HR: Leave, salary, payroll, benefits, performance, onboarding
- Finance: Invoices, expenses, budgets, reimbursements, purchase orders
- Tech/IT: Software, hardware, VPN, passwords, email, network issues

Ask a friendly clarifying question to understand which department can help them.
Keep it short and friendly. Ask only ONE question.
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"User said: {user_query}\n\nAsk a clarifying question:")
    ]

    response = llm.invoke(messages)
    clarifying_question = response.content

    print(f"   Retry {retry_count + 1}/{max_retries} — asking clarifying question")

    return {
        **state,
        "response": clarifying_question,
        "retry_count": retry_count + 1,
        "current_node": "retry",
        "department": "unknown"       # reset so classifier runs again
    }