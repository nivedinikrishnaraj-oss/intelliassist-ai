import streamlit as st
from document_processor import process_uploaded_file, split_into_chunks
from vector_store import create_faiss_index, search_index
from nlp_engine import summarize_text, get_sentiment_and_intent
from rag_chain import answer_question_with_rag

st.title("IntelliAssist AI: Smart Document Assistant")

default_api_key = ""

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Enter API Key:", value=default_api_key, type="password")
    st.write("---")
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Choose a file (pdf, docx, txt):", type=["pdf", "docx", "txt"])
    process_btn = st.button("Process Document")
    if st.button("Reset All"):
        st.session_state.clear()
        st.rerun()

# session state setup
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pages" not in st.session_state:
    st.session_state.pages = []
if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "index" not in st.session_state:
    st.session_state.index = None
if "current_file" not in st.session_state:
    st.session_state.current_file = ""

# process file when user clicks button
if uploaded_file and process_btn:
    if not api_key:
        st.sidebar.error("Please enter your API Key first.")
    else:
        with st.spinner("Processing document..."):
            file_bytes = uploaded_file.read()
            filename = uploaded_file.name
            
            pages = process_uploaded_file(file_bytes, filename)
            chunks = split_into_chunks(pages)
            index = create_faiss_index(chunks, api_key)
            
            if index is not None:
                st.session_state.pages = pages
                st.session_state.chunks = chunks
                st.session_state.index = index
                st.session_state.current_file = filename
                st.session_state.chat_history = []
                st.success(f"Document processed successfully! Extracted {len(pages)} pages and {len(chunks)} chunks.")
            else:
                st.error("Could not build vector index. Check API Key or terminal logs.")

if st.session_state.current_file:
    st.caption(f"Active file: {st.session_state.current_file} ({len(st.session_state.pages)} pages)")

# Tabs are ALWAYS visible
tab1, tab2, tab3 = st.tabs(["Chat Q&A", "Summary", "Sentiment"])

# Tab 1: Chat Q&A
with tab1:
    st.subheader("Chat with your Document")
    if not st.session_state.index:
        st.info("Upload a document and click 'Process Document' in the sidebar to start asking questions.")
        
    user_q = st.text_input("Ask question from document:")
    if st.button("Ask"):
        if not api_key:
            st.error("Please provide API Key in the sidebar.")
        elif not st.session_state.index:
            st.error("Please process a document first.")
        elif user_q:
            results = search_index(user_q, st.session_state.index, st.session_state.chunks, api_key)
            out = answer_question_with_rag(user_q, results, st.session_state.chat_history, api_key)
            st.session_state.chat_history.append({"q": user_q, "a": out["answer"]})
            
            st.write("**Answer:**", out["answer"])
            if out.get("citations"):
                st.write("**Sources:**")
                for c in out["citations"]:
                    st.write(f"- Page {c['page']} ({c['source']})")

    if st.session_state.chat_history:
        st.write("---")
        st.write("**Previous Chat:**")
        for item in reversed(st.session_state.chat_history):
            st.write(f"**Q:** {item['q']}")
            st.write(f"**A:** {item['a']}")

# Tab 2: Summarization
with tab2:
    st.subheader("Document Summarization")
    style_choice = st.selectbox("Choose Summary Style:", ["Executive Summary", "Key Bullet Points", "Detailed Overview"])
    
    if st.button("Generate Summary"):
        if not api_key:
            st.error("Please provide API Key.")
        elif not st.session_state.pages:
            st.error("Please upload and process a document first.")
        else:
            full_text = "\n".join([p["text"] for p in st.session_state.pages])
            with st.spinner("Generating summary..."):
                summary = summarize_text(full_text, style_choice, api_key)
                st.write(summary)

# Tab 3: Sentiment and Intent
with tab3:
    st.subheader("Sentiment and Intent Analysis")
    sample_text = st.text_area(
        "Enter text to analyze:", 
        value="We need to upgrade our plan from Pro to Enterprise tier for 50 extra seats as soon as possible.",
        height=100
    )
    
    if st.button("Analyze Text"):
        if not api_key:
            st.error("Please provide API Key.")
        else:
            with st.spinner("Analyzing text..."):
                result = get_sentiment_and_intent(sample_text, api_key)
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Sentiment", result.get("sentiment", "Neutral"))
                    st.write(f"Reason: {result.get('reason', '')}")
                with col2:
                    st.metric("Detected Intent", result.get("intent", "Inquiry"))
                    st.write(f"Key Topic: {result.get('key_phrase', '')}")
