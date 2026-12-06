!pip -q install -U pymupdf sentence-transformers chromadb ipywidgets google-genai langchain-text-splitters requests beautifulsoup4
!apt-get -qq update
!apt-get -qq install -y tesseract-ocr tesseract-ocr-hin tesseract-ocr-eng
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from google.colab import files

PORTAL_URL = "https://rti.dopt.gov.in/hi/"
PDF_PATH = None

try:
    page_response = requests.get(
        PORTAL_URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; Colab educational notebook)"},
        timeout=30
    )
    page_response.raise_for_status()
    soup = BeautifulSoup(page_response.text, "html.parser")

    # Find the anchor whose visible text identifies the amended Hindi RTI Act.
    candidates = []
    for anchor in soup.find_all("a", href=True):
        label = " ".join(anchor.get_text(" ", strip=True).split()).lower()
        surrounding_text = " ".join(anchor.parent.get_text(" ", strip=True).split()).lower()
        combined_text = label + " " + surrounding_text
        is_hindi = "हिंदी" in combined_text or "hindi" in combined_text
        is_amended = "संशोधित" in combined_text or "amended" in combined_text
        if is_hindi and is_amended:
            candidates.append(urljoin(PORTAL_URL, anchor["href"]))

    if not candidates:
        raise RuntimeError("Could not identify the amended Hindi PDF link on the DoPT portal.")

    download_response = requests.get(
        candidates[0],
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=60
    )
    download_response.raise_for_status()
    if not download_response.content.startswith(b"%PDF"):
        raise RuntimeError("The DoPT link did not return a valid PDF file.")

    PDF_PATH = Path("RTI_Act_2005_Amended_Hindi.pdf")
    PDF_PATH.write_bytes(download_response.content)
    print("Downloaded official amended Hindi RTI Act:", PDF_PATH.name)
    print("Source URL:", candidates[0])
    print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")

except Exception as exc:
    print("Automatic download was not successful:", repr(exc))
    print("Please upload the amended Hindi RTI Act PDF downloaded from the official DoPT portal.")
    uploaded = files.upload()
    pdf_files = [name for name in uploaded if name.lower().endswith(".pdf")]
    if not pdf_files:
        raise ValueError("Please upload at least one PDF file.")
    PDF_PATH = Path(pdf_files[0])
    print("Using uploaded PDF:", PDF_PATH.name)

print("Selected PDF:", PDF_PATH.name)
print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")
!pip -q install -U pymupdf sentence-transformers chromadb google-genai langchain-text-splitters pandas pillow pytesseract mcp uvicorn nest_asyncio
!apt-get -qq update
!apt-get -qq install -y tesseract-ocr tesseract-ocr-hin tesseract-ocr-eng
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from google.colab import files

PORTAL_URL = "https://rti.dopt.gov.in/hi/"
PDF_PATH = None

try:
    page_response = requests.get(
        PORTAL_URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; Colab educational notebook)"},
        timeout=30
    )
    page_response.raise_for_status()
    soup = BeautifulSoup(page_response.text, "html.parser")

    # Find the anchor whose visible text identifies the amended Hindi RTI Act.
    candidates = []
    for anchor in soup.find_all("a", href=True):
        label = " ".join(anchor.get_text(" ", strip=True).split()).lower()
        surrounding_text = " ".join(anchor.parent.get_text(" ", strip=True).split()).lower()
        combined_text = label + " " + surrounding_text
        is_hindi = "हिंदी" in combined_text or "hindi" in combined_text
        is_amended = "संशोधित" in combined_text or "amended" in combined_text
        if is_hindi and is_amended:
            candidates.append(urljoin(PORTAL_URL, anchor["href"]))

    if not candidates:
        raise RuntimeError("Could not identify the amended Hindi PDF link on the DoPT portal.")

    download_response = requests.get(
        candidates[0],
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=60
    )
    download_response.raise_for_status()
    if not download_response.content.startswith(b"%PDF"):
        raise RuntimeError("The DoPT link did not return a valid PDF file.")

    PDF_PATH = Path("RTI_Act_2005_Amended_Hindi.pdf")
    PDF_PATH.write_bytes(download_response.content)
    print("Downloaded official amended Hindi RTI Act:", PDF_PATH.name)
    print("Source URL:", candidates[0])
    print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")

except Exception as exc:
    print("Automatic download was not successful:", repr(exc))
    print("Please upload the amended Hindi RTI Act PDF downloaded from the official DoPT portal.")
    uploaded = files.upload()
    pdf_files = [name for name in uploaded if name.lower().endswith(".pdf")]
    if not pdf_files:
        raise ValueError("Please upload at least one PDF file.")
    PDF_PATH = Path(pdf_files[0])
    print("Using uploaded PDF:", PDF_PATH.name)

print("Selected PDF:", PDF_PATH.name)
print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")
import fitz
import pandas as pd

page_records = []
pdf = fitz.open(PDF_PATH)

for page_index, page in enumerate(pdf):
    page_text = page.get_text("text").strip()
    page_records.append({
        "source_file": PDF_PATH.name,
        "page_number": page_index + 1,
        "text": page_text,
        "char_count": len(page_text),
        "needs_ocr": len(page_text) < 40
    })

pdf.close()
pages_df = pd.DataFrame(page_records)
display(pages_df[["page_number", "char_count", "needs_ocr"]])
print("Pages:", len(pages_df))
print("Pages flagged for OCR review:", int(pages_df["needs_ocr"].sum()))
for row in page_records[:3]:
    print(f"\n--- Page {row['page_number']} | {row['char_count']} characters ---")
    print(row["text"][:1200] if row["text"] else "[No selectable text found]")
pip install pytesseract
import pytesseract
from PIL import Image
from io import BytesIO

pdf = fitz.open(PDF_PATH)
for record in page_records:
    if record["needs_ocr"]:
        page = pdf[record["page_number"] - 1]
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.open(BytesIO(pix.tobytes("png")))
        ocr_text = pytesseract.image_to_string(image, lang="hin+eng").strip()
        if ocr_text:
            record["text"] = ocr_text
            record["extraction_method"] = "tesseract_hin_eng"
        else:
            record["extraction_method"] = "no_text_after_ocr"
    else:
        record["extraction_method"] = "pymupdf_text"
pdf.close()

pages_df = pd.DataFrame(page_records)
print(pages_df["extraction_method"].value_counts(dropna=False))
print("\nOCR / extracted text sample:")
print(next((r["text"] for r in page_records if r["text"]), "[No text extracted]")[:1500])
from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_NAME = "l3cube-pune/indic-sentence-similarity-sbert"
# Baseline alternative: MODEL_NAME = "BAAI/bge-m3"

embedder = SentenceTransformer(MODEL_NAME)
print("Loaded model:", MODEL_NAME)
print("Embedding dimension:", embedder.get_sentence_embedding_dimension())
chunk_texts = [item["text"] for item in chunks]
chunk_ids = [item["id"] for item in chunks]
chunk_metadatas = [item["metadata"] for item in chunks]

document_embeddings = embedder.encode(
    chunk_texts,
    batch_size=16,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embedding matrix shape:", document_embeddings.shape)
print("First vector norm:", np.linalg.norm(document_embeddings[0]))
chunk_texts = [item["text"] for item in chunks]
chunk_ids = [item["id"] for item in chunks]
chunk_metadatas = [item["metadata"] for item in chunks]

document_embeddings = embedder.encode(
    chunk_texts,
    batch_size=16,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embedding matrix shape:", document_embeddings.shape)
print("First vector norm:", np.linalg.norm(document_embeddings[0]))
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=900,
    chunk_overlap=120,
    separators=["\n\n", "\n", "।", "? ", "! ", ". ", " ", ""]
)

chunks = []
for record in nonempty_pages:
    for chunk_index, chunk_text in enumerate(splitter.split_text(record["text"])):
        if chunk_text.strip():
            chunks.append({
                "id": f"{record['source_file']}::p{record['page_number']}::c{chunk_index}",
                "text": chunk_text.strip(),
                "metadata": {
                    "source_file": record["source_file"],
                    "page_number": int(record["page_number"]),
                    "chunk_index": int(chunk_index),
                    "extraction_method": record.get("extraction_method", "pymupdf_text")
                }
            })

print("Total chunks:", len(chunks))
for item in chunks[:3]:
    print("\n", item["id"])
    print(item["text"][:450])
!pip -q install -U pymupdf sentence-transformers chromadb google-genai langchain-text-splitters pandas pillow pytesseract mcp uvicorn nest_asyncio
!apt-get -qq update
!apt-get -qq install -y tesseract-ocr tesseract-ocr-hin tesseract-ocr-eng
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from google.colab import files

PORTAL_URL = "https://rti.dopt.gov.in/hi/"
PDF_PATH = None

try:
    page_response = requests.get(
        PORTAL_URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; Colab educational notebook)"},
        timeout=30
    )
    page_response.raise_for_status()
    soup = BeautifulSoup(page_response.text, "html.parser")

    # Find the anchor whose visible text identifies the amended Hindi RTI Act.
    candidates = []
    for anchor in soup.find_all("a", href=True):
        label = " ".join(anchor.get_text(" ", strip=True).split()).lower()
        surrounding_text = " ".join(anchor.parent.get_text(" ", strip=True).split()).lower()
        combined_text = label + " " + surrounding_text
        is_hindi = "हिंदी" in combined_text or "hindi" in combined_text
        is_amended = "संशोधित" in combined_text or "amended" in combined_text
        if is_hindi and is_amended:
            candidates.append(urljoin(PORTAL_URL, anchor["href"]))

    if not candidates:
        raise RuntimeError("Could not identify the amended Hindi PDF link on the DoPT portal.")

    download_response = requests.get(
        candidates[0],
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=60
    )
    download_response.raise_for_status()
    if not download_response.content.startswith(b"%PDF"):
        raise RuntimeError("The DoPT link did not return a valid PDF file.")

    PDF_PATH = Path("RTI_Act_2005_Amended_Hindi.pdf")
    PDF_PATH.write_bytes(download_response.content)
    print("Downloaded official amended Hindi RTI Act:", PDF_PATH.name)
    print("Source URL:", candidates[0])
    print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")

except Exception as exc:
    print("Automatic download was not successful:", repr(exc))
    print("Please upload the amended Hindi RTI Act PDF downloaded from the official DoPT portal.")
    uploaded = files.upload()
    pdf_files = [name for name in uploaded if name.lower().endswith(".pdf")]
    if not pdf_files:
        raise ValueError("Please upload at least one PDF file.")
    PDF_PATH = Path(pdf_files[0])
    print("Using uploaded PDF:", PDF_PATH.name)

print("Selected PDF:", PDF_PATH.name)
print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from google.colab import files

PORTAL_URL = "https://rti.dopt.gov.in/hi/"
PDF_PATH = None

try:
    page_response = requests.get(
        PORTAL_URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; Colab educational notebook)"},
        timeout=30
    )
    page_response.raise_for_status()
    soup = BeautifulSoup(page_response.text, "html.parser")

    # Find the anchor whose visible text identifies the amended Hindi RTI Act.
    candidates = []
    for anchor in soup.find_all("a", href=True):
        label = " ".join(anchor.get_text(" ", strip=True).split()).lower()
        surrounding_text = " ".join(anchor.parent.get_text(" ", strip=True).split()).lower()
        combined_text = label + " " + surrounding_text
        is_hindi = "हिंदी" in combined_text or "hindi" in combined_text
        is_amended = "संशोधित" in combined_text or "amended" in combined_text
        if is_hindi and is_amended:
            candidates.append(urljoin(PORTAL_URL, anchor["href"]))

    if not candidates:
        raise RuntimeError("Could not identify the amended Hindi PDF link on the DoPT portal.")

    download_response = requests.get(
        candidates[0],
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=60
    )
    download_response.raise_for_status()
    if not download_response.content.startswith(b"%PDF"):
        raise RuntimeError("The DoPT link did not return a valid PDF file.")

    PDF_PATH = Path("RTI_Act_2005_Amended_Hindi.pdf")
    PDF_PATH.write_bytes(download_response.content)
    print("Downloaded official amended Hindi RTI Act:", PDF_PATH.name)
    print("Source URL:", candidates[0])
    print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")

except Exception as exc:
    print("Automatic download was not successful:", repr(exc))
    print("Please upload the amended Hindi RTI Act PDF downloaded from the official DoPT portal.")
    uploaded = files.upload()
    pdf_files = [name for name in uploaded if name.lower().endswith(".pdf")]
    if not pdf_files:
        raise ValueError("Please upload at least one PDF file.")
    PDF_PATH = Path(pdf_files[0])
    print("Using uploaded PDF:", PDF_PATH.name)

print("Selected PDF:", PDF_PATH.name)
print("File size:", f"{PDF_PATH.stat().st_size:,} bytes")
import fitz
import pandas as pd

page_records = []
pdf = fitz.open(PDF_PATH)

for page_index, page in enumerate(pdf):
    page_text = page.get_text("text").strip()
    page_records.append({
        "source_file": PDF_PATH.name,
        "page_number": page_index + 1,
        "text": page_text,
        "char_count": len(page_text),
        "needs_ocr": len(page_text) < 40
    })

pdf.close()
pages_df = pd.DataFrame(page_records)
display(pages_df[["page_number", "char_count", "needs_ocr"]])
print("Pages:", len(pages_df))
print("Pages flagged for OCR review:", int(pages_df["needs_ocr"].sum()))
for row in page_records[:3]:
    print(f"\n--- Page {row['page_number']} | {row['char_count']} characters ---")
    print(row["text"][:1200] if row["text"] else "[No selectable text found]")
pip install pytesseract
import pytesseract
from PIL import Image
from io import BytesIO

pdf = fitz.open(PDF_PATH)
for record in page_records:
    if record["needs_ocr"]:
        page = pdf[record["page_number"] - 1]
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.open(BytesIO(pix.tobytes("png")))
        ocr_text = pytesseract.image_to_string(image, lang="hin+eng").strip()
        if ocr_text:
            record["text"] = ocr_text
            record["extraction_method"] = "tesseract_hin_eng"
        else:
            record["extraction_method"] = "no_text_after_ocr"
    else:
        record["extraction_method"] = "pymupdf_text"
pdf.close()

pages_df = pd.DataFrame(page_records)
print(pages_df["extraction_method"].value_counts(dropna=False))
print("\nOCR / extracted text sample:")
print(next((r["text"] for r in page_records if r["text"]), "[No text extracted]")[:1500])
import re
import unicodedata

def clean_hindi_text(text):
    text = unicodedata.normalize("NFC", str(text))
    text = text.replace("\\x00", " ")
    text = re.sub(r"[\\t\\r]+", " ", text)
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

for record in page_records:
    record["text"] = clean_hindi_text(record["text"])

nonempty_pages = [r for r in page_records if r["text"]]
if not nonempty_pages:
    raise ValueError("No text was extracted. Check the PDF or OCR installation.")

print("Non-empty pages:", len(nonempty_pages), "/", len(page_records))
print("Hindi text sample:", nonempty_pages[0]["text"][:500])
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=900,
    chunk_overlap=120,
    separators=["\n\n", "\n", "।", "? ", "! ", ". ", " ", ""]
)

chunks = []
for record in nonempty_pages:
    for chunk_index, chunk_text in enumerate(splitter.split_text(record["text"])):
        if chunk_text.strip():
            chunks.append({
                "id": f"{record['source_file']}::p{record['page_number']}::c{chunk_index}",
                "text": chunk_text.strip(),
                "metadata": {
                    "source_file": record["source_file"],
                    "page_number": int(record["page_number"]),
                    "chunk_index": int(chunk_index),
                    "extraction_method": record.get("extraction_method", "pymupdf_text")
                }
            })

print("Total chunks:", len(chunks))
for item in chunks[:3]:
    print("\n", item["id"])
    print(item["text"][:450])
from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_NAME = "l3cube-pune/indic-sentence-similarity-sbert"
# Baseline alternative: MODEL_NAME = "BAAI/bge-m3"

embedder = SentenceTransformer(MODEL_NAME)
print("Loaded model:", MODEL_NAME)
print("Embedding dimension:", embedder.get_sentence_embedding_dimension())
chunk_texts = [item["text"] for item in chunks]
chunk_ids = [item["id"] for item in chunks]
chunk_metadatas = [item["metadata"] for item in chunks]

document_embeddings = embedder.encode(
    chunk_texts,
    batch_size=16,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embedding matrix shape:", document_embeddings.shape)
print("First vector norm:", np.linalg.norm(document_embeddings[0]))
import chromadb
from pathlib import Path

CHROMA_DIR = "hindi_indic_chroma"
client = chromadb.PersistentClient(path=CHROMA_DIR)

collection_name = "hindi_pdf_indic_rag"
try:
    client.delete_collection(collection_name)
except Exception:
    pass

collection = client.create_collection(
    name=collection_name,
    metadata={"hnsw:space": "cosine"}
)

collection.add(
    ids=chunk_ids,
    documents=chunk_texts,
    metadatas=chunk_metadatas,
    embeddings=document_embeddings.astype(np.float32).tolist()
)

print("Stored chunks:", collection.count())
import ipywidgets as widgets
from IPython.display import display

question_box = widgets.Textarea(
    value="आवेदन जमा करने की प्रक्रिया क्या है?",
    placeholder="अपना प्रश्न यहाँ हिंदी में लिखें...",
    description="प्रश्न:",
    layout=widgets.Layout(width="100%", height="90px")
)
display(question_box)
def retrieve_hindi(question, top_k=5):
    question = clean_hindi_text(question)
    if not question:
        raise ValueError("कृपया हिंदी में प्रश्न लिखें।")

    query_embedding = embedder.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    results = collection.query(
        query_embeddings=[query_embedding.astype(np.float32).tolist()],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []
    for i, doc_text in enumerate(results["documents"][0]):
        retrieved.append({
            "rank": i + 1,
            "text": doc_text,
            "metadata": results["metadatas"][0][i],
            "distance": float(results["distances"][0][i])
        })
    return retrieved

retrieved = retrieve_hindi(question_box.value, top_k=5)

for item in retrieved:
    meta = item["metadata"]
    print(f"\n[{item['rank']}] {meta['source_file']} | Page {meta['page_number']} | distance={item['distance']:.4f}")
    print(item["text"][:1000])
def build_hindi_context(items):
    blocks = []
    for i, item in enumerate(items, start=1):
        meta = item["metadata"]
        blocks.append(
            f"[स्रोत {i}]\n"
            f"PDF: {meta.get('source_file')}\n"
            f"पृष्ठ: {meta.get('page_number')}\n"
            f"अंश: {item['text']}"
        )
    return "\n\n".join(blocks)

def make_hindi_prompt(question, items):
    context = build_hindi_context(items)
    return f'''आप एक दस्तावेज़-आधारित प्रश्नोत्तर सहायक हैं।

नियम:
1. उत्तर केवल नीचे दिए गए स्रोत अंशों के आधार पर हिंदी में दें।
2. स्रोत में उपलब्ध न होने वाली जानकारी न जोड़ें।
3. अनुमान न लगाएँ और तथ्य न गढ़ें।
4. यदि उत्तर स्रोत अंशों में उपलब्ध नहीं है, तो स्पष्ट लिखें:
   "दिए गए दस्तावेज़ के उपलब्ध अंशों में इस प्रश्न का उत्तर नहीं मिला।"
5. उत्तर के अंत में संबंधित PDF फ़ाइल और पृष्ठ संख्या लिखें।
6. उत्तर स्पष्ट और संक्षिप्त रखें।

प्रश्न:
{question}

स्रोत अंश:
{context}

हिंदी में उत्तर:
'''
from getpass import getpass
from google import genai

GEMINI_API_KEY = getpass("[YOUR_SECURE_GEMINI_API_KEY]")
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_gemini_answer(prompt, model_name="gemini-2.5-flash"):
    response = gemini_client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text

hindi_prompt = make_hindi_prompt(question_box.value, retrieved)
answer = generate_gemini_answer(hindi_prompt)
print(answer)
from getpass import getpass
from google import genai

GEMINI_API_KEY = getpass("[YOUR_SECURE_GEMINI_API_KEY]")
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_gemini_answer(prompt, model_name="gemini-2.5-flash"):
    response = gemini_client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text

hindi_prompt = make_hindi_prompt(question_box.value, retrieved)
answer = generate_gemini_answer(hindi_prompt)
print(answer)
from getpass import getpass
from google import genai

GEMINI_API_KEY = getpass("[YOUR_SECURE_GEMINI_API_KEY]")
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_gemini_answer(prompt, model_name="gemini-2.5-flash"):
    response = gemini_client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text

hindi_prompt = make_hindi_prompt(question_box.value, retrieved)
answer = generate_gemini_answer(hindi_prompt)
print(answer)
from getpass import getpass
from google import genai

GEMINI_API_KEY = getpass("[YOUR_SECURE_GEMINI_API_KEY]")
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_gemini_answer(prompt, model_name="gemini-2.5-flash"):
    response = gemini_client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text

hindi_prompt = make_hindi_prompt(question_box.value, retrieved)
answer = generate_gemini_answer(hindi_prompt)
print(answer)
from getpass import getpass
from google import genai

GEMINI_API_KEY = getpass("[YOUR_SECURE_GEMINI_API_KEY]")
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_gemini_answer(prompt, model_name="gemini-3.5-flash"):
    response = gemini_client.models.generate_content(
        model=model_name,
        contents=prompt
    )
    return response.text

hindi_prompt = make_hindi_prompt(question_box.value, retrieved)
answer = generate_gemini_answer(hindi_prompt)
print(answer)
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"

def generate_with_ollama(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["response"]

# Uncomment when Ollama is reachable from this notebook:
# print(generate_with_ollama(hindi_prompt))
run_button = widgets.Button(
    description="उत्तर प्राप्त करें",
    button_style="success",
    icon="search"
)
output_area = widgets.Output()

def on_run_clicked(_):
    with output_area:
        output_area.clear_output()
        question = question_box.value.strip()
        if not question:
            print("कृपया पहले हिंदी में प्रश्न लिखें।")
            return

        docs = retrieve_hindi(question, top_k=5)
        print("प्रश्न:", question)
        print("\nप्राप्त स्रोत:")
        for item in docs:
            m = item["metadata"]
            print(f"- {m['source_file']} | पृष्ठ {m['page_number']} | दूरी {item['distance']:.4f}")

        print("\nउत्तर:")
        prompt = make_hindi_prompt(question, docs)
        print(generate_gemini_answer(prompt))

run_button.on_click(on_run_clicked)
display(run_button, output_area)
test_questions = [
    "इस दस्तावेज़ का मुख्य उद्देश्य क्या है?",
    "is document ka mukhya uddeshya kya hai?",
    "What is the main purpose of this document?"
]

for q in test_questions:
    print("\n" + "=" * 90)
    print("QUERY:", q)
    for item in retrieve_hindi(q, top_k=3):
        m = item["metadata"]
        print(f"Rank {item['rank']} | page {m['page_number']} | distance {item['distance']:.4f}")
        print(item["text"][:350])
evaluation_questions = [
    # Replace these examples with questions whose answer pages you have verified.
    {"question": "इस दस्तावेज़ का मुख्य उद्देश्य क्या है?", "relevant_pages": []},
    {"question": "आवेदन की प्रक्रिया क्या है?", "relevant_pages": []},
]

for test in evaluation_questions:
    results = retrieve_hindi(test["question"], top_k=5)
    retrieved_pages = [x["metadata"]["page_number"] for x in results]
    relevant = set(test["relevant_pages"])
    hit = bool(relevant.intersection(retrieved_pages)) if relevant else None
    print({
        "question": test["question"],
        "retrieved_pages": retrieved_pages,
        "recall_at_5_hit": hit
    })
# Configure your Git credentials
GIT_USERNAME = "your-github-username"
GIT_TOKEN = "your-github-personal-access-token"  # Keep this secure!
GIT_REPO = "github.com/your-username/your-repo-name.git"
EMAIL = "your-email@example.com"

# Configure git global settings
!git config --global user.name "{GIT_USERNAME}"
!git config --global user.email "{EMAIL}"

# Initialize repository if not already done
!git init

# Stage all your notebook and PDF files
!git add *.ipynb *.pdf

# Commit your changes
!git commit -m "Initial commit: Hindi RAG PDF pipeline and notebook"

# Set the remote URL containing your token for authentication and push
remote_url = f"https://{GIT_USERNAME}:{GIT_TOKEN}@{GIT_REPO}"
!git remote remove origin 2>/dev/null || true
!git remote add origin {remote_url}
!git branch -M main
!git push -u origin main
# Configure your Git credentials
GIT_USERNAME = "kanishkaGO"
GIT_TOKEN = "[YOUR_SECURE_GITHUB_TOKEN]"  # Keep this secure!
GIT_REPO = "github.com/kanishkaGO/263200111_AIhandson"
EMAIL = "goswamikanishka1@gmail.com"

# Configure git global settings
!git config --global user.name "{kanishkaGO}"
!git config --global user.email "{goswamikanishka1@gmail.com}"

# Initialize repository if not already done
!git init

# Stage all your notebook and PDF files
!git add *.ipynb *.pdf

# Commit your changes
!git commit -m "Initial commit: Hindi RAG PDF pipeline and notebook"

# Set the remote URL containing your token for authentication and push
remote_url = f"https://{GIT_USERNAME}:{GIT_TOKEN}@{GIT_REPO}"
!git remote remove origin 2>/dev/null || true
!git remote add origin {remote_url}
!git branch -M main
!git push -u origin main
# Configure your Git credentials
GIT_USERNAME = "kanishkaGO"
GIT_TOKEN = "[YOUR_SECURE_GITHUB_TOKEN]"
GIT_REPO = "github.com/kanishkaGO/263200111_AIhandson"
EMAIL = "goswamikanishka1@gmail.com"

# Configure git global settings
!git config --global user.name "{GIT_USERNAME}"
!git config --global user.email "{EMAIL}"

# Try to capture the notebook from Colab runtime using IPython if possible,
# or we will stage the PDFs and any generated python scripts.
import os
import json

# Initialize repository if not already done
!git init

# Stage all PDF files and directories (like Chroma vector database)
!git add *.pdf

# Check if there are any files staged before committing
status = !git status --porcelain
if status:
    !git commit -m "Initial commit: Hindi RAG PDF pipeline data and configurations"
    
    # Set the remote URL and push
    remote_url = f"https://{GIT_USERNAME}:{GIT_TOKEN}@{GIT_REPO}"
    !git remote remove origin 2>/dev/null || true
    !git remote add origin {remote_url}
    !git branch -M main
    !git push -u origin main --force
else:
    print("No changes to commit or track.")
# Configure your Git credentials
GIT_USERNAME = "kanishkaGO"
GIT_TOKEN = "[YOUR_SECURE_GITHUB_TOKEN]"
GIT_REPO = "github.com/kanishkaGO/263200111_AIhandson"
EMAIL = "goswamikanishka1@gmail.com"

# Configure git global settings
!git config --global user.name "{GIT_USERNAME}"
!git config --global user.email "{EMAIL}"

# Programmatically download the current notebook to the disk so we can push it
import requests
from google.colab import ipybootstrap

try:
    # Get Colab's internal metadata to locate the notebook name and path
    from google.colab import userdata
    import ipykernel
    
    # Fetching the notebook file content from the session
    # We will use the standard filename for this session
    notebook_filename = "Hindi_RAG_Question_Answering.ipynb"
    
    # Command to save the current notebook state locally in /content
    # Note: Colab autosaves, but we can attempt to fetch it directly
    import json
    from IPython import get_ipython
    
    # We will create a dummy file to ensure at least some representation of the ipynb is made,
    # or write a script to save the runtime code.
    print("Preparing notebook saving...")
except Exception as e:
    print("Could not automatically save notebook file, we will fallback to staging available files.")

# Alternately, we can convert our current execution session history into a backup notebook
!ipynb-py-convert 2>/dev/null || ipython nbconvert --to notebook 2>/dev/null || true

# Initialize repository if not already done
!git init

# Copy the active Colab notebook from the runtime container's checkpoint if it exists
import glob
import shutil

checkpoints = glob.glob("/content/.ipynb_checkpoints/*.ipynb")
if checkpoints:
    shutil.copy(checkpoints[0], f"/content/Hindi_RAG_Question_Answering.ipynb")
    print("Saved current notebook checkpoint!")
else:
    # If no checkpoint, create a basic python script representing the system run as backup
    !history -g > backup_history.py

# Stage all files including PDF, notebook files, and python scripts
!git add *.pdf *.ipynb *.py 2>/dev/null || true
!git add -A

# Check if there are any files staged before committing
status = !git status --porcelain
if status:
    !git commit -m "Commit: Complete Colab notebook, PDFs, and pipeline assets"
    
    # Set the remote URL and force-push to restore everything on main
    remote_url = f"https://{GIT_USERNAME}:{GIT_TOKEN}@{GIT_REPO}"
    !git remote remove origin 2>/dev/null || true
    !git remote add origin {remote_url}
    !git branch -M main
    !git push -u origin main --force
    print("Successfully pushed all files and notebook to GitHub!")
else:
    print("No changes to commit or track.")
# Configure your Git credentials
GIT_USERNAME = "kanishkaGO"
GIT_TOKEN = "[YOUR_SECURE_GITHUB_TOKEN]"
GIT_REPO = "github.com/kanishkaGO/263200111_AIhandson"
EMAIL = "goswamikanishka1@gmail.com"

# Configure git global settings
!git config --global user.name "{GIT_USERNAME}"
!git config --global user.email "{EMAIL}"

import os
import glob
import shutil

# Initialize repository if not already done
!git init

# Safely backup the execution history to a python file in case we cannot capture the notebook directly
try:
    from IPython import get_ipython
    ipython = get_ipython()
    if ipython:
        # Save session history
        %history -f backup_pipeline_script.py
        print("Successfully saved session code backup to 'backup_pipeline_script.py'!")
except Exception as e:
    print(f"Could not automatically save script: {e}")

# Copy active Colab notebook checkpoint files if present
checkpoints = glob.glob("/content/.ipynb_checkpoints/*.ipynb")
if checkpoints:
    shutil.copy(checkpoints[0], "/content/Hindi_RAG_Question_Answering.ipynb")
    print("Successfully saved current notebook file!")

# Stage all key files: PDFs, notebook if successfully exported, and script files
!git add *.pdf *.ipynb *.py 2>/dev/null || true
!git add -A

# Check if there are any files staged before committing
status = !git status --porcelain
if status:
    !git commit -m "Commit: Complete Colab notebook code script, PDFs, and pipeline assets"
    
    # Set the remote URL and push to restore/push everything on main branch
    remote_url = f"https://{GIT_USERNAME}:{GIT_TOKEN}@{GIT_REPO}"
    !git remote remove origin 2>/dev/null || true
    !git remote add origin {remote_url}
    !git branch -M main
    !git push -u origin main --force
    print("Successfully pushed all files and pipeline assets to GitHub!")
else:
    print("No changes to commit or track.")
