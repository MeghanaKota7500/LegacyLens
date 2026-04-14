"""
LegacyLens — Streamlit UI.

Run with:  streamlit run app.py
"""
import os
import streamlit as st
from src.analyzer import LegacyAnalyzer
from src.rag import KnowledgeBase

st.set_page_config(
    page_title="LegacyLens — GenAI Legacy Code Modernization Assistant",
    page_icon="🔍",
    layout="wide",
)

# ---- Header ----
st.title("🔍 LegacyLens")
st.caption(
    "A GenAI-powered assistant for understanding and modernizing legacy COBOL code. "
    "Built to demonstrate RAG, multi-model routing, and responsible AI practices."
)

# ---- Sidebar: setup and knowledge base ----
with st.sidebar:
    st.header("Setup")

    if not os.getenv("GROQ_API_KEY"):
        st.error(
            "GROQ_API_KEY not found.\n\n"
            "1. Get a free key at console.groq.com\n"
            "2. Copy .env.example to .env\n"
            "3. Paste your key and restart the app"
        )
        st.stop()
    else:
        st.success("Groq API key loaded")

    st.divider()
    st.header("Knowledge Base")
    st.caption("The RAG knowledge base contains COBOL patterns and modernization risks.")

    if st.button("Rebuild Knowledge Base"):
        with st.spinner("Indexing knowledge base..."):
            kb = KnowledgeBase()
            count = kb.ingest()
            st.success(f"Indexed {count} chunks")

    st.divider()
    st.header("About")
    st.markdown(
        "**LegacyLens** uses Retrieval-Augmented Generation to ground LLM outputs "
        "in a curated knowledge base of COBOL patterns. It routes different tasks "
        "to different models (Llama 3.3 70B for reasoning, Llama 3.1 8B for speed) "
        "via Groq's free tier.\n\n"
        "Built by a beginner who wanted to learn legacy modernization with AI — "
        "which is, itself, the story of why this tool matters."
    )

# ---- Auto-build KB on first run ----
if "kb_built" not in st.session_state:
    with st.spinner("First-time setup: indexing knowledge base..."):
        kb = KnowledgeBase()
        kb.ingest()
        st.session_state.kb_built = True

# ---- Main input area ----
st.header("Paste COBOL code")

# Let user pick a sample
col1, col2 = st.columns([1, 3])
with col1:
    sample_choice = st.selectbox(
        "Load a sample:",
        ["(none)", "billcalc.cob", "latefee.cob"],
    )
with col2:
    st.write("")  # spacer

default_code = ""
if sample_choice != "(none)":
    sample_path = os.path.join("sample_code", sample_choice)
    if os.path.exists(sample_path):
        with open(sample_path, "r") as f:
            default_code = f.read()

code_input = st.text_area(
    "COBOL code:",
    value=default_code,
    height=300,
    placeholder="Paste your COBOL code here, or select a sample from the dropdown above.",
)

# ---- Action buttons ----
st.header("Analyze")
col_a, col_b, col_c = st.columns(3)
explain_btn = col_a.button("📖 Explain", use_container_width=True)
review_btn = col_b.button("🔎 Review", use_container_width=True)
modernize_btn = col_c.button("⚙️ Modernize to Python", use_container_width=True)

# ---- Results area ----
if explain_btn or review_btn or modernize_btn:
    if not code_input.strip():
        st.warning("Please paste some COBOL code first.")
    else:
        try:
            analyzer = LegacyAnalyzer()

            if explain_btn:
                with st.spinner("Explaining code (using Llama 3.3 70B with RAG)..."):
                    result = analyzer.explain(code_input)
                st.subheader("📖 Explanation")
                st.markdown(result)

            elif review_btn:
                with st.spinner("Reviewing code for modernization risks..."):
                    result = analyzer.review(code_input)
                st.subheader("🔎 Code Review")
                st.markdown(result)

            elif modernize_btn:
                with st.spinner("Translating to Python..."):
                    result = analyzer.modernize(code_input)
                st.subheader("⚙️ Python Translation")
                st.markdown(result)

        except Exception as e:
            st.error(f"Error: {e}")

# ---- Footer ----
st.divider()
st.caption(
    "⚠️ **Responsible AI notice**: LLM-generated code translations can silently "
    "change business logic. Always have a human review the output before using it "
    "in production. This tool is a *starting point*, not a final answer."
)
