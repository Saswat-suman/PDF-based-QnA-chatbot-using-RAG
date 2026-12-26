# All required imports 
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# had to move the above inputs and constants to top to avoid HUggingFace warnings

import hashlib
import os
import textwrap
import tkinter as tk

from tkinter import filedialog

import pypdf

from google import genai
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Constants
# BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = str(BASE_DIR / "rag_chroma_db")
GEMINI_MODEL = "gemini-3.5-flash-lite"
CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
BATCH_SIZE = 200

# Function to pick a PDF file using a file dialog
def pick_pdf() -> str:
    # using tkinter to open a file dialog for selecting a PDF file
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True) # Keep the dialog on top of other windows
    path = filedialog.askopenfilename(
        title="Select a PDF file",
        filetypes=[("PDF files", "*.pdf")],
    )
    root.destroy()
    if not path:
        raise SystemExit("No file selected. Exiting.")
    return path

# Function to load and split the PDF into chunks
def load_chunks(pdf_path: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, 
        chunk_overlap=CHUNK_OVERLAP,
    )
    documents = []
    reader = pypdf.PdfReader(pdf_path)
    print(f"Total pages: {len(reader.pages)}")

    for page_number, page in enumerate(reader.pages):
        text = page.extract_text()
        if not text or not text.strip():
            continue
        for chunk_index, chunk in enumerate(splitter.split_text(text)):
            page_content = chunk,
            metadata = {
                "source": pdf_path,
                "page_number": page_number + 1,
                "chunk_index": chunk_index + 1,
            }
            documents.append(Document(page_content=chunk, metadata=metadata))
    if not documents:
        print(f"No text found on page {page_number + 1}. Skipping.")
    return documents

# Function to build or load a vector store for the PDF chunks
def build_vector_store(pdf_path: str, documents: list) -> Chroma:
    # Generate a unique hash for the PDF file to use in the collection name to avoid repeated processing of the same file. 
    # This ensures that if the same PDF is processed again, it will use the existing vector store instead of creating a new one.
    file_hash = hashlib.md5(Path(pdf_path).read_bytes()).hexdigest() 
    vector_store = Chroma(
        collection_name = f"pdf_{file_hash}_{CHUNK_SIZE}_{CHUNK_OVERLAP}",
        embedding_function = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2"),
        persist_directory = CHROMA_DIR
    )

    if vector_store._collection.count() < len(documents): # If the collection has fewer documents than the current PDF, we need to add the new documents.
        print("Builidng the vector store...")
        ids = [str(i) for i in range(len(documents))]
        for i in range(0, len(documents), BATCH_SIZE):
            vector_store.add_documents(documents[i:i + BATCH_SIZE], ids=ids[i:i + BATCH_SIZE])

    else:
        print("Loaded existing database.")
    return vector_store

# Function to ask a question and get an answer using the vector store and Gemini model
def ask(client, vector_store, question: str, history: list, k: int = 4) -> str:
    recent = history[-5:]
    chat = "\n".join(
        f"user: {h['question']}\nassistant: {h['answer']}" for h in recent
    )

     # Include the previous question so follow-ups retrieve relevant chunks
    query = f"{recent[-1]['question']} {question}" if recent else question
    retrieved = vector_store.similarity_search(query, k=k)

    context = "\n\n".join(
        f"[Page {d.metadata['page_number']}]\n{d.page_content}" for d in retrieved
    )
    prompt = f"""You are a helpful assistant answering questions about a pdf document.
    use ONLY the context below to answer the question.
    Previous conversation (use it only to understand what the question refers to):
{chat} 
    If the context does not contain the answer, say "I don't have the context to answer that question."
    Context:
{context}
Question: {question}
Answer:"""
    for model in [GEMINI_MODEL, "gemini-3.5-flash", "gemini-3.8-flash"]:
        try:
            response = client.models.generate_content(model=model, contents=prompt)
            return response.text or "No answer returned."
        except Exception as e:
            print(f"Error with model {model}: {e}")
            continue
    raise RuntimeError("All models failed. Please try again later.")


# checking for existing pdf data
def choose_pdf() -> str:
    memory = BASE_DIR / "last_pdf.txt"
    if memory.exists():
        last = memory.read_text(encoding="utf-8")
        if Path(last).exists():
            reply = input(f"Use {Path(last).name} again? (y/n): ")
            if reply.strip().lower() == "y":
                return last

    path = pick_pdf()
    memory.write_text(path, encoding="utf-8")
    return path

def main():
    # load_dotenv(BASE_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY not found in .env file. Exiting.")
    client = genai.Client(api_key=api_key)

    pdf_path = choose_pdf()
    vector_store = build_vector_store(pdf_path, load_chunks(pdf_path))

    print("You can now ask questions about the PDF. Type 'exit' to quit.")
    history = []
    while True:
        question = input("You: ").strip()
        if not question:
            print("Please enter a question.")
            continue
        if question.lower() in ["exit", "quit", "q"]:
            print("Exiting. Goodbye!")
            break
        try:
            answer = ask(client, vector_store, question, history)
        except Exception as e:
            print(f"Error: {e}")
            continue
        history.append({"question": question, "answer": answer})
        print(f"Chatbot: ", textwrap.fill(answer, width=80))

if __name__ == "__main__":
    main()

