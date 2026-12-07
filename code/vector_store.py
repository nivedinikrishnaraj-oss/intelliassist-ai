import numpy as np
import faiss
from google import genai

embedding_model = "gemini-embedding-001"

def get_embedding(text, api_key, is_query=False):
    try:
        client = genai.Client(api_key=api_key, http_options={'api_version': 'v1beta'})
        res = client.models.embed_content(
            model=embedding_model,
            contents=text
        )
        vec = np.array(res.embeddings[0].values, dtype="float32")
        # normalizing vector
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec
    except Exception as e:
        print("error in getting embedding:", e)
        return None

def create_faiss_index(chunks, api_key):
    if not chunks:
        print("no chunks found to make index")
        return None

    vectors = []
    for c in chunks:
        v = get_embedding(c["text"], api_key, is_query=False)
        if v is not None:
            vectors.append(v)

    if not vectors:
        print("embeddings list is empty, index not created")
        return None

    matrix = np.array(vectors).astype("float32")
    dim = matrix.shape[1]
    print("dynamic dimension size:", dim)

    index = faiss.IndexFlatIP(dim)
    index.add(matrix)
    print("faiss index created, total items:", index.ntotal)
    return index

def search_index(query, index, chunks, api_key, top_k=3):
    if index is None or len(chunks) == 0:
        print("index is not ready for search")
        return []

    q_vec = get_embedding(query, api_key, is_query=True)
    if q_vec is None:
        print("cant get embedding for query")
        return []

    q_matrix = np.array([q_vec]).astype("float32")
    k = min(top_k, len(chunks))

    scores, indices = index.search(q_matrix, k)
    results = []

    for i in range(k):
        idx = indices[0][i]
        score = float(scores[0][i])
        if idx != -1 and idx < len(chunks):
            results.append({
                "chunk": chunks[idx],
                "score": round(score, 3)
            })

    print("search finished, found results:", len(results))
    return results
