import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()


def get_api_key():
    try:
        import streamlit as st
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


def classifier_node(state: dict) -> dict:
    """
    Node 1 — Classifies the user query into a department.
    Reads:  state["user_query"]
            state["chat_history"]
    Writes: state["department"]
            state["confidence"]
            state["current_node"]
    """
    print("\n🔍 [Classifier Node] Classifying query...")

    llm = ChatOpenAI(
        model_name="gpt-4o-mini",
        temperature=0,              # zero temp — consistent classification
        openai_api_key=get_api_key()
    )

    user_query = state.get("user_query", "")

    # --- Classification prompt ---
    classification_prompt = f"""
You are a customer support query classifier for a company.
Your job is to classify the incoming query into exactly one department.

Departments:
- HR       → leave, salary, payroll, hiring, onboarding, resignation,
             benefits, performance review, attendance, employee policies
- FINANCE  → invoice, payment, budget, expense, reimbursement, tax,
             billing, purchase order, vendor, financial report
- TECH     → software, hardware, laptop, internet, VPN, access, password,
             email, system error, IT support, application, computer, network
- UNKNOWN  → anything that doesn't clearly fit HR, FINANCE, or TECH

User Query: {user_query}

Respond with ONLY one word — exactly one of: HR, FINANCE, TECH, UNKNOWN
No explanation. No punctuation. Just the single word.
"""

    response = llm.invoke([HumanMessage(content=classification_prompt)])
    department_raw = response.content.strip().upper()

    # --- Validate response ---
    valid_departments = ["HR", "FINANCE", "TECH", "UNKNOWN"]
    if department_raw not in valid_departments:
        department = "UNKNOWN"
    else:
        department = department_raw

    # --- Determine confidence ---
    # Ask LLM for confidence separately
    confidence_prompt = f"""
A support query was classified as {department}.
Query: {user_query}

Is this classification HIGH confidence or LOW confidence?
Respond with ONLY one word: HIGH or LOW
"""
    confidence_response = llm.invoke([HumanMessage(content=confidence_prompt)])
    confidence_raw = confidence_response.content.strip().upper()
    confidence = "HIGH" if "HIGH" in confidence_raw else "LOW"

    print(f"   Department: {department} | Confidence: {confidence}")

    return {
        **state,
        "department": department.lower(),   # store as lowercase: hr/finance/tech/unknown
        "confidence": confidence.lower(),   # store as lowercase: high/low
        "current_node": "classifier"
    }