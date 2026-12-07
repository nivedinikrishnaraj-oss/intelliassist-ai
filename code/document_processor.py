import io
import pypdf
import docx

def read_pdf(file_bytes, filename):
    try:
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        pages = []
        page_no = 1
        for p in reader.pages:
            t = p.extract_text()
            if t:
                pages.append({"page": page_no, "text": t.strip(), "source": filename})
            page_no = page_no + 1
        print("reading pdf done, pages count:", len(pages))
        return pages
    except Exception as e:
        print("error in reading pdf:", e)
        return []

def read_docx(file_bytes, filename):
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        text_list = []
        for p in doc.paragraphs:
            if p.text.strip():
                text_list.append(p.text.strip())
        full_text = "\n".join(text_list)
        print("reading docx done, paras count:", len(text_list))
        return [{"page": 1, "text": full_text, "source": filename}]
    except Exception as e:
        print("error in reading docx:", e)
        return []

def read_txt(file_bytes, filename):
    try:
        text = file_bytes.decode("utf-8", errors="ignore").strip()
        print("reading txt done")
        return [{"page": 1, "text": text, "source": filename}]
    except Exception as e:
        print("error in reading txt:", e)
        return []

def process_uploaded_file(file_bytes, filename):
    fname = filename.lower()
    if fname.endswith(".pdf"):
        return read_pdf(file_bytes, filename)
    elif fname.endswith(".docx"):
        return read_docx(file_bytes, filename)
    elif fname.endswith(".txt"):
        return read_txt(file_bytes, filename)
    else:
        print("this file format not supported:", filename)
        return []

def split_into_chunks(pages):
    chunk_size = 350
    overlap = 50
    chunks = []
    c_id = 1

    for p in pages:
        words = p["text"].split()
        start = 0
        while start < len(words):
            end = start + chunk_size
            part_words = words[start:end]
            part_text = " ".join(part_words)

            chunks.append({
                "id": c_id,
                "text": part_text,
                "page": p["page"],
                "source": p["source"]
            })
            c_id = c_id + 1
            start = start + (chunk_size - overlap)

    print("chunking completed, total chunks:", len(chunks))
    return chunks
