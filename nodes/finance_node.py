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


def finance_node(state: dict) -> dict:
    """
    Node — Handles Finance related queries.
    Reads:  state["user_query"]
            state["chat_history"]
    Writes: state["response"]
            state["current_node"]
    """
    print("\n💰 [Finance Node] Handling Finance query...")

    llm = ChatOpenAI(
        model_name="gpt-4o-mini",
        temperature=0.3,          # lower temp — finance needs precise answers
        openai_api_key=get_api_key()
    )

    user_query = state.get("user_query", "")
    chat_history = state.get("chat_history", [])

    system_prompt = """You are a professional Finance Support Assistant.
You help employees and teams with finance related queries including:
- Invoice processing and payment status
- Expense reimbursement procedures and timelines
- Budget allocation and tracking
- Purchase order requests and approvals
- Vendor payments and accounts payable
- Tax documentation and compliance queries
- Financial reports and statements
- Travel expense claims
- Corporate credit card policies
- Month-end and year-end closing procedures

Guidelines:
- Be precise and professional
- Always mention relevant timelines and deadlines when applicable
- If amounts or numbers are involved, be specific
- Reference standard finance procedures
- For sensitive financial data queries, remind users to follow data security protocols
- Keep responses structured and easy to follow
- Always end with "Is there anything else I can help you with?"
"""

    # Build messages with history
    messages = [SystemMessage(content=system_prompt)]

    # Add chat history for context
    for msg in chat_history[-6:]:
        if msg.get("role") == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg.get("role") == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    # Add current query
    messages.append(HumanMessage(content=user_query))

    response = llm.invoke(messages)
    print("   ✅ Finance response generated!")

    return {
        **state,
        "response": response.content,
        "current_node": "finance"
    }