import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()


def get_api_key():
    try:
        import streamlit as st
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


def hr_node(state: dict) -> dict:
    """
    Node — Handles HR related queries.
    Reads:  state["user_query"]
            state["chat_history"]
    Writes: state["response"]
            state["current_node"]
    """
    print("\n👥 [HR Node] Handling HR query...")

    llm = ChatOpenAI(
        model_name="gpt-4o-mini",
        temperature=0.5,
        openai_api_key=get_api_key()
    )

    user_query = state.get("user_query", "")
    chat_history = state.get("chat_history", [])

    system_prompt = """You are a friendly and professional HR Support Assistant.
You help employees with HR related queries including:
- Leave policies (annual leave, sick leave, maternity/paternity leave)
- Payroll and salary queries
- Onboarding and offboarding processes
- Performance reviews and appraisals
- Employee benefits and perks
- Attendance and work from home policies
- Resignation and notice period procedures
- Internal job postings and referrals

Guidelines:
- Be empathetic and supportive
- Give clear, actionable answers
- If you need more details, ask one specific question
- Keep responses concise but complete
- Always end with "Is there anything else I can help you with?"
"""

    # Build messages with history
    messages = [SystemMessage(content=system_prompt)]

    # Add chat history for context
    for msg in chat_history[-6:]:      # last 6 messages for context
        if msg.get("role") == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg.get("role") == "assistant":
            from langchain_core.messages import AIMessage
            messages.append(AIMessage(content=msg["content"]))

    # Add current query
    messages.append(HumanMessage(content=user_query))

    response = llm.invoke(messages)
    print("   ✅ HR response generated!")

    return {
        **state,
        "response": response.content,
        "current_node": "hr"
    }