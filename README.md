# 📄 PDF-Based QnA Chatbot using RAG

A command-line chatbot that answers questions about your PDF using Retrieval-Augmented Generation (RAG), built with Python, LangChain, ChromaDB and Google Gemini.

This project was developed as a beginner-friendly introduction to building RAG applications in Python.

## ✨ Features

- Select any text-based PDF through a file picker
- Local embeddings using `all-MiniLM-L6-v2`
- Persistent ChromaDB storage, so a PDF is embedded only once
- Reuse the last selected PDF
- Automatic fallback to other Gemini models
- API error handling

## ⚙️ How It Works

1. Extracts text from the PDF
2. Splits it into overlapping chunks
3. Stores chunk embeddings in ChromaDB
4. Retrieves the 4 chunks closest to your question
5. Sends them to Gemini to generate an answer

## 🛠️ Technologies Used

- Python
- LangChain
- ChromaDB
- Hugging Face Sentence Transformers
- Google Gemini API (`google-genai`)
- pypdf
- python-dotenv
- tkinter and hashlib

## 📁 Project Structure

```text
PDF-based-QnA-chatbot-using-RAG/
│
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

> Note: `.env`, `venv/`, `rag_chroma_db/` and `last_pdf.txt` should be excluded from Git.

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Saswat-suman/PDF-based-QnA-chatbot-using-RAG.git
cd PDF-based-QnA-chatbot-using-RAG
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your API key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_api_key_here
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

### 4. Run the chatbot

```bash
python main.py
```

Choose a PDF (or reuse the last one) and start asking questions.

## 💬 Available Commands

| Command | Description |
|---|---|
| `exit`, `quit`, `q` | Exit the chatbot |

## 🔕 Avoiding Warnings

These optional lines can be added to `.env`:

```env
HF_TOKEN=your_huggingface_token
HF_HUB_DISABLE_SYMLINKS_WARNING=1
```

- `HF_TOKEN` removes the unauthenticated Hugging Face request warning. Add it only if you have a real token.
- `HF_HUB_DISABLE_SYMLINKS_WARNING` hides the Windows symlink warning.

`load_dotenv()` is called before the other imports so these settings are read in time.

## 🔐 Security

- Never upload your `.env` file or API keys to GitHub.
- `hashlib` creates an MD5 fingerprint of each PDF to identify its saved data. MD5 is **not secure** against deliberate collisions, so it is used only for identification. Use SHA-256 for integrity checks, and `bcrypt` or `argon2` for passwords.
- Your questions and the retrieved text are sent to Google's API, so avoid confidential documents.

## ⚠️ Limitations

- Scanned (image-only) PDFs are not supported
- No conversation history between questions

## 📚 Learning Outcomes

Through this project, I learned:

- Building a RAG pipeline
- Extracting and chunking PDF text
- Working with embeddings and vector databases
- Integrating the Gemini API
- Managing environment variables
- Moving a project from Google Colab to a local machine

## 👨‍💻 Author

**Saswat Sumanjeet**