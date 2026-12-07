# IntelliAssist AI

A simple Python web application built using Streamlit, Google Gemini, and FAISS. It allows users to upload a document (PDF, Word DOCX, or Text file) and ask questions from it with page citations, generate text summaries, and analyze sentiment and intent.

---

## What the Project Does

1. Upload Document: Users upload a PDF, DOCX, or TXT file through the sidebar.
2. Ask Questions: Users type questions, and the system searches the document to give an accurate answer and shows the source page numbers.
3. Summary: Generates bullet point, executive, or detailed summaries of the document.
4. Sentiment Analysis: Classifies text into Positive, Neutral, or Negative, and detects the intent (such as Bug Report, Upgrade Request, or Complaint).

---

## File Structure

- app.py: Streamlit user interface (73 lines).
- document_processor.py: Reads PDF, DOCX, and TXT files and splits text into chunks.
- vector_store.py: Generates embeddings using Gemini and indexes them in FAISS.
- nlp_engine.py: Generates summaries and analyzes sentiment and intent.
- rag_chain.py: Combines search results into a prompt to get answers with citations.
- requirements.txt: List of required Python packages.

---

## How to Run

1. Open terminal inside this folder:
   cd intelliassist_ai
2. Activate the virtual environment:
   .\venv\Scripts\Activate.ps1
3. Start the application:
   streamlit run app.py
4. In the web interface:

   - Enter your Gemini API key in the sidebar.
   - Upload a file (e.g. synthetic_sample_document.pdf from the documentation folder).
   - Click "Process Document".
   - Use the tabs to ask questions, generate summaries, or test sentiment.
