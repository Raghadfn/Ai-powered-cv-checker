Markdown
# AI-Powered CV Checker

An intelligent Retrieval-Augmented Generation (RAG) web application for analyzing, querying, and evaluating resumes (CVs) against job requirements. Built with Python, LangChain, ChromaDB, Sentence Transformers, and Streamlit, with support for local LLM inference via Ollama.

---

## Key Features

- **Automated CV Ingestion:** Extracts and chunks text from PDF resumes for efficient semantic search.
- **Semantic Vector Search:** Uses dense embeddings and ChromaDB to retrieve the most relevant resume sections per query.
- **Interactive Web Interface:** Clean Streamlit UI (`app.py`) for uploading CVs, asking targeted screening questions, and reviewing candidate insights.
- **Local & Privacy-Friendly Inference:** Supports running locally with **Ollama** (`llama3.2`) to avoid cloud rate limits and keep candidate data private.

---

## Project Structure

```text
Ai-powered-cv-checker/
├── app.py               # Main Streamlit web application & query interface
├── ingest.py            # PDF parsing, text chunking, and ingestion pipeline
├── vector_store.py      # ChromaDB vector store setup and retrieval logic
├── requirements.txt     # Python dependencies
├── data/                # Sample resumes/CVs for testing
└── .gitignore           # Excludes virtual environments, local DBs, and secrets
Prerequisites
Python 3.10+ (tested on Python 3.12)

Ollama installed locally with the llama3.2 model pulled:

Bash
ollama pull llama3.2
Installation & Setup
Clone the repository:

Bash
git clone [https://github.com/Raghadfn/Ai-powered-cv-checker.git](https://github.com/Raghadfn/Ai-powered-cv-checker.git)
cd Ai-powered-cv-checker
Create and activate a virtual environment:

Bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
Install dependencies:

Bash
pip install -r requirements.txt
Usage
Ingest CVs into the vector database (if running batch ingestion from data/):

Bash
python ingest.py
Launch the Streamlit application:

Bash
streamlit run app.py
Open the local URL shown in the terminal (usually http://localhost:8501) in your browser to start analyzing CVs.

Tech Stack
Frontend: Streamlit

RAG & Orchestration: LangChain

Vector Database: ChromaDB

Embeddings: Hugging Face sentence-transformers

LLM Inference: Ollama (llama3.2)


---

### طريقة إضافته ورفعه إلى مستودعكِ خلال ثوانٍ:

1. أنشئي ملفاً جديداً في مجلد `D:\cvrag` باسم **`README.md`**.
2. الصقي المحتوى أعلاه بداخله واحفظي الملف (`Ctrl + S`).
3. ارفعيه إلى GitHub عبر الطرفية:
   ```powershell
   git add README.md
   git commit -m "Add README.md documentation"
   git push
