from google import genai

model_name = "gemini-flash-lite-latest"

def answer_question_with_rag(query, search_results, history, api_key):
    try:
        client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})

        passages = []
        citations = []

        for item in search_results:
            c = item["chunk"]
            s = item["score"]
            p_no = c["page"]
            src = c["source"]
            passages.append(f"[From {src}, Page {p_no}]:\n{c['text']}")
            citations.append({
                "page": p_no,
                "source": src,
                "score": s,
                "preview": c["text"][:120] + "..."
            })

        context_text = "\n\n".join(passages)

        chat_history = ""
        for m in history[-4:]:
            r = "User" if m.get("role") == "user" or "q" in m else "AI"
            if "q" in m:
                chat_history += f"User: {m['q']}\nAI: {m['a']}\n"
            else:
                chat_history += f"{r}: {m.get('content', '')}\n"

        prompt = f"""
You are IntelliAssist AI. Answer the user question using ONLY the document text below.
If the answer is not in document, say: "I could not find information about that in the uploaded document."
At the end of key lines, mention the page number like [Page X].

Document text:
{context_text}

Previous chat:
{chat_history}

Question: {query}
"""
        print("calling gemini for rag answer...")
        res = client.models.generate_content(model=model_name, contents=prompt)
        print("got rag answer")

        return {
            "answer": res.text.strip(),
            "citations": citations
        }
    except Exception as e:
        print("error in rag answer:", e)
        return {
            "answer": "Error while getting answer from AI: " + str(e),
            "citations": []
        }
