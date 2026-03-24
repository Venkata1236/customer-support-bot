import streamlit as st
import os
import uuid
from dotenv import load_dotenv
from graph.support_graph import build_support_graph, get_thread_config
from graph.state import SupportState

load_dotenv()


# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Customer Support Bot",
    page_icon="🎧",
    layout="centered"
)


# ─────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────
def initialize_session():
    if "graph" not in st.session_state:
        st.session_state.graph = None
    if "thread_config" not in st.session_state:
        st.session_state.thread_config = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "current_department" not in st.session_state:
        st.session_state.current_department = None
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())


def reset_session():
    for key in list(st.session_state.keys()):
        del st.session_state[key]


initialize_session()

# --- Build graph once per session ---
if st.session_state.graph is None:
    st.session_state.graph = build_support_graph()
    st.session_state.thread_config = get_thread_config(
        st.session_state.session_id
    )


# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
with st.sidebar:
    st.title("🎧 Customer Support Bot")
    st.markdown("---")

    st.markdown("### 🏢 Departments")
    st.markdown("👥 **HR** — Leave, salary, benefits")
    st.markdown("💰 **Finance** — Invoices, expenses, budgets")
    st.markdown("💻 **Tech** — Software, hardware, IT support")

    st.markdown("---")

    # --- Current department badge ---
    if st.session_state.current_department:
        dept = st.session_state.current_department
        badges = {
            "hr":       ("👥", "HR", "green"),
            "finance":  ("💰", "Finance", "blue"),
            "tech":     ("💻", "Tech", "orange"),
            "retry":    ("🔄", "Clarifying", "gray"),
            "fallback": ("⚠️", "Support", "red"),
            "unknown":  ("🔄", "Classifying", "gray")
        }
        emoji, name, color = badges.get(
            dept, ("🎧", "Support", "gray")
        )
        st.markdown("### 📍 Last Routed To")
        st.markdown(f"**{emoji} {name} Department**")

    st.markdown("---")

    # --- Stats ---
    st.markdown("### 📊 Session Stats")
    total = len(st.session_state.chat_history)
    user_msgs = len([
        m for m in st.session_state.chat_history
        if m["role"] == "user"
    ])
    st.metric("Total Messages", total)
    st.metric("Your Queries", user_msgs)

    st.markdown("---")

    # --- Reset button ---
    if st.button("🔄 New Session", use_container_width=True):
        reset_session()
        st.rerun()

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.caption(
        "Multi-department support bot using "
        "LangGraph conditional routing. "
        "Routes your query to HR, Finance, "
        "or Tech automatically."
    )


# ─────────────────────────────────────────
# MAIN AREA — HEADER
# ─────────────────────────────────────────
st.title("🎧 Customer Support Bot")
st.caption(
    "Ask me anything about HR, Finance, or Tech. "
    "I'll route your query to the right department automatically."
)
st.markdown("---")

# ─────────────────────────────────────────
# EXAMPLE QUERIES
# ─────────────────────────────────────────
if not st.session_state.chat_history:
    st.markdown("### 💡 Try asking:")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**👥 HR**")
        if st.button("How do I apply for leave?", use_container_width=True):
            st.session_state.starter = "How do I apply for leave?"
            st.rerun()
        if st.button("What is the notice period?", use_container_width=True):
            st.session_state.starter = "What is the notice period policy?"
            st.rerun()

    with col2:
        st.markdown("**💰 Finance**")
        if st.button("How to claim expenses?", use_container_width=True):
            st.session_state.starter = "How do I claim travel expenses?"
            st.rerun()
        if st.button("How to raise a PO?", use_container_width=True):
            st.session_state.starter = "How do I raise a purchase order?"
            st.rerun()

    with col3:
        st.markdown("**💻 Tech**")
        if st.button("VPN not working", use_container_width=True):
            st.session_state.starter = "My VPN is not connecting"
            st.rerun()
        if st.button("Reset my password", use_container_width=True):
            st.session_state.starter = "I forgot my system password"
            st.rerun()

    st.markdown("---")


# ─────────────────────────────────────────
# DISPLAY CHAT HISTORY
# ─────────────────────────────────────────
for message in st.session_state.chat_history:
    if message["role"] == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(message["content"])
    else:
        # Show department badge with response
        dept = message.get("department", "")
        badges = {
            "hr":       "👥 HR Department",
            "finance":  "💰 Finance Department",
            "tech":     "💻 Tech Department",
            "retry":    "🔄 Clarifying",
            "fallback": "⚠️ Support Team",
            "unknown":  "🔄 Classifying"
        }
        badge = badges.get(dept, "🎧 Support")
        with st.chat_message("assistant", avatar="🎧"):
            st.caption(badge)
            st.markdown(message["content"])


# ─────────────────────────────────────────
# HANDLE STARTER BUTTONS
# ─────────────────────────────────────────
if "starter" in st.session_state:
    starter_query = st.session_state.pop("starter")

    with st.chat_message("user", avatar="👤"):
        st.markdown(starter_query)

    with st.chat_message("assistant", avatar="🎧"):
        with st.spinner("🔍 Routing your query..."):
            state: SupportState = {
                "user_query": starter_query,
                "department": None,
                "confidence": None,
                "response": None,
                "retry_count": 0,
                "max_retries": 3,
                "chat_history": st.session_state.chat_history,
                "current_node": None,
                "error": None
            }

            try:
                result = st.session_state.graph.invoke(
                    state,
                    config=st.session_state.thread_config
                )
                response = result.get("response", "")
                department = result.get("department", "unknown")

                badges = {
                    "hr":       "👥 HR Department",
                    "finance":  "💰 Finance Department",
                    "tech":     "💻 Tech Department",
                    "retry":    "🔄 Clarifying",
                    "fallback": "⚠️ Support Team"
                }
                badge = badges.get(department, "🎧 Support")

                st.caption(badge)
                st.markdown(response)

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": starter_query
                })
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "department": department
                })
                st.session_state.current_department = department

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    st.rerun()


# ─────────────────────────────────────────
# CHAT INPUT
# ─────────────────────────────────────────
user_input = st.chat_input("Type your support query here...")

if user_input:
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="🎧"):
        with st.spinner("🔍 Routing your query..."):
            state: SupportState = {
                "user_query": user_input,
                "department": None,
                "confidence": None,
                "response": None,
                "retry_count": 0,
                "max_retries": 3,
                "chat_history": st.session_state.chat_history,
                "current_node": None,
                "error": None
            }

            try:
                result = st.session_state.graph.invoke(
                    state,
                    config=st.session_state.thread_config
                )
                response = result.get("response", "")
                department = result.get("department", "unknown")

                badges = {
                    "hr":       "👥 HR Department",
                    "finance":  "💰 Finance Department",
                    "tech":     "💻 Tech Department",
                    "retry":    "🔄 Clarifying",
                    "fallback": "⚠️ Support Team"
                }
                badge = badges.get(department, "🎧 Support")

                st.caption(badge)
                st.markdown(response)

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_input
                })
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "department": department
                })
                st.session_state.current_department = department

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    st.rerun()