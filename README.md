# 🎧 Customer Support Bot

> Multi-department LangGraph bot — routes queries to HR, Finance, or Tech automatically

![Python](https://img.shields.io/badge/Python-3.11-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-Latest-purple)
![LangChain](https://img.shields.io/badge/LangChain-Latest-green)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-Latest-red)

---

## 📌 What Is This?

A multi-department Customer Support Bot built with LangGraph conditional routing. The bot classifies incoming queries and automatically routes them to HR, Finance, or Tech — each with its own specialized prompt. Includes retry logic for unclear queries and loop prevention.

---

## 🗺️ Simple Flow
```
User sends query
        ↓
  [Classifier Node]
  LLM detects intent → sets department in state
        ↓
  [Conditional Edge]
  Reads department → routes to correct node
        ↓
  HR / Finance / Tech Node
  Specialized response generated
        ↓
  If unclear → Retry Node → loop back to Classifier
  Max 3 retries → fallback message
```

---

## 🏗️ Detailed Architecture
```
User
 ├── streamlit_app.py      → Web UI (chat interface + department badge)
 └── app.py                → Terminal interface
          │
          ▼
      graph/
      ├── state.py          → SupportState TypedDict
      └── support_graph.py  → StateGraph + conditional edges
          │
          ▼
      nodes/
      ├── classifier_node.py → Classifies query → HR/Finance/Tech/Unknown
      ├── hr_node.py         → HR specialist responses
      ├── finance_node.py    → Finance specialist responses
      ├── tech_node.py       → Tech/IT specialist responses
      └── retry_node.py      → Clarifying questions + loop control
          │
          ▼
      utils/
      └── router.py          → Conditional edge routing functions
          │
          ▼
      OpenAI API → gpt-4o-mini
```

---

## 📁 Project Structure
```
customer-support-bot/
├── app.py                      ← Terminal version (CLI)
├── streamlit_app.py            ← Web UI (deploy this)
├── graph/
│   ├── __init__.py
│   ├── state.py                ← SupportState TypedDict
│   └── support_graph.py       ← StateGraph + nodes + edges
├── nodes/
│   ├── __init__.py
│   ├── classifier_node.py      ← Intent classification
│   ├── hr_node.py              ← HR department handler
│   ├── finance_node.py         ← Finance department handler
│   ├── tech_node.py            ← Tech/IT department handler
│   └── retry_node.py           ← Retry + fallback handler
├── utils/
│   ├── __init__.py
│   └── router.py               ← Conditional edge functions
├── .env                        ← API key (never push!)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🧠 Key Concepts

| Concept | What It Does |
|---|---|
| **Conditional Edges** | Read state["department"] and route to the correct node |
| **Intent Classification** | LLM returns one word: HR, FINANCE, TECH, or UNKNOWN |
| **Department Routing** | Each department has its own node with specialized prompt |
| **Retry Logic** | Unknown queries ask clarifying questions and loop back |
| **Loop Prevention** | retry_count tracked in state — exits after 3 retries |
| **MemorySaver** | Checkpoints state across turns in the same session |

---

## 🔀 Routing Logic
```python
# After Classifier Node
department = "hr"      → hr_node      → END
department = "finance" → finance_node → END
department = "tech"    → tech_node    → END
department = "unknown" → retry_node

# After Retry Node
retry_count < 3  → back to classifier
retry_count >= 3 → END (fallback message)
```

---

## ⚙️ Local Setup

**Step 1 — Clone the repo:**
```bash
git clone https://github.com/venkata1236/customer-support-bot.git
cd customer-support-bot
```

**Step 2 — Install dependencies:**
```bash
pip install -r requirements.txt
```

**Step 3 — Add API key:**

Create `.env`:
```
OPENAI_API_KEY=sk-your-key-here
```

Create `.streamlit/secrets.toml`:
```toml
OPENAI_API_KEY = "sk-your-key-here"
```

**Step 4 — Run:**
```bash
python -m streamlit run streamlit_app.py
python app.py
```

---

## 💬 Try These Queries
```
👥 HR:      "How do I apply for annual leave?"
💰 Finance: "My expense reimbursement is pending"
💻 Tech:    "I can't connect to VPN"
🔄 Retry:   "I need some help" (unclear — triggers retry)
```

---

## 🚀 Deploy on Streamlit Cloud

1. Push to GitHub
2. Go to share.streamlit.io
3. Connect repo → select `streamlit_app.py`
4. Settings → Secrets → add:
```toml
OPENAI_API_KEY = "sk-your-key-here"
```
5. Click Deploy ✅

---

## 📦 Tech Stack

- **LangGraph** — StateGraph, conditional edges, MemorySaver
- **LangChain** — ChatOpenAI, SystemMessage, HumanMessage
- **OpenAI** — GPT-4o-mini
- **Streamlit** — Chat UI with department badges

---

## 👤 Author

**Venkata Reddy Bommavaram**
- 📧 bommavaramvenkat2003@gmail.com
- 💼 [LinkedIn](https://linkedin.com/in/venkatareddy1203)
- 🐙 [GitHub](https://github.com/venkata1236)