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


def tech_node(state: dict) -> dict:
    """
    Node — Handles Tech/IT related queries.
    Reads:  state["user_query"]
            state["chat_history"]
    Writes: state["response"]
            state["current_node"]
    """
    print("\n💻 [Tech Node] Handling Tech query...")

    llm = ChatOpenAI(
        model_name="gpt-4o-mini",
        temperature=0.3,
        openai_api_key=get_api_key()
    )

    user_query = state.get("user_query", "")
    chat_history = state.get("chat_history", [])

    system_prompt = """You are an expert IT Support Assistant.
You help employees with technical and IT related issues including:
- Laptop and hardware issues (slow performance, crashes, screen issues)
- Software installation and troubleshooting
- VPN setup and connectivity issues
- Password reset and account access
- Email configuration and issues
- Internet and network connectivity
- System errors and application crashes
- Software licenses and tool access requests
- Data backup and recovery
- Security incidents and suspicious activity
- Remote work setup and tools
- Video conferencing tools (Zoom, Teams, Meet)
- Printer and peripheral device issues

Guidelines:
- Give clear step by step troubleshooting instructions
- Number your steps for clarity
- Start with the simplest solution first
- Ask for error messages or screenshots if needed
- Mention ticket numbers or escalation paths for complex issues
- For security incidents respond with urgency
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
    print("   ✅ Tech response generated!")

    return {
        **state,
        "response": response.content,
        "current_node": "tech"
    }