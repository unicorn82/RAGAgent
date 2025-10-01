# RAGAgent

Retrieval-Augmented Generation agent that:
- Preprocesses and embeds documents into a Chroma vector database
- Retrieves relevant context via a Retriever tool
- Grades the relevance and routes the workflow
- Generates an answer using a chat model
- Visualizes the workflow graph (Mermaid) with robust fallbacks to avoid crashes

---

## Requirements

- Python 3.10+ (tested with 3.12)
- Dependencies defined in `src/requirements.txt` or `pyproject.toml`

---

## Installation

Option A: install from requirements.txt

```bash
pip install -r src/requirements.txt
```

Option B: install as a package via pyproject.toml

```bash
pip install .
```

Editable mode (development):

```bash
pip install -e .
```

---

## Environment Variables

Create a `.env` file in the project root (`RAGAgent/.env`) or export these in your shell:

- `OPENAI_API_KEY`: your OpenAI API key if using OpenAI chat models
- `MODEL_TYPE`: provider:model_name, e.g. `openai:gpt-4o-mini`
- `EMBEDDING_MODEL_TYPE`: provider:model_name, e.g. `openai:text-embedding-3-large`
- `TAVILY_API_KEY`: required if you use the Tavily search tool

## Project Structure

- Data is under data/, split by topic (e.g., data/interview/).
- Chroma persistent storage under chroma_data/interview/.
- The vectorDBService.py:
  - Loads HTML/Markdown/PDF via BSHTMLLoader, UnstructuredMarkdownLoader, PyPDFLoader
  - Splits text via RecursiveCharacterTextSplitter
  - Creates embeddings via OpenAI/Ollama/HuggingFace (configured in get_embedding_function.py)
  - Writes to Chroma (langchain_chroma + chromadb)




## Agent workflow
- src/URLsCrawler.py: optional URL crawler to fetch documents from web pages.
    - How to run:  python src/URLsCrawler.py --url https://example.com --filter "*.pdf" --topic interview
    - parameter `filter` e.g. "*.pdf" to filter only PDFs
    - parameter `topic` e.g. "interview" to save under data/interview/
- src/FilePreprocessor.py: optional preprocessing/ingestion of local files.
    - How to run: python src/FilePreprocessor.py --help
    - parameter `reset` to reset the vector database for a folder (clears and reinitializes storage):
        python src/FilePreprocessor.py --reset --folder data/interview
    - parameter `index` to index documents in a folder (HTML/Markdown/PDF will be loaded, split, embedded, and persisted to Chroma):
        python src/FilePreprocessor.py --index --folder data/interview
    - parameter `categorize` to categorize documents by keyword (adds categorization metadata; use --filter to pass the keyword):
        python src/FilePreprocessor.py --categorize --filter "system design" --folder data/interview
    - parameter `index + categorize` in one go:
        python src/FilePreprocessor.py --index --categorize --filter "interview" --folder data/interview

- src/ChatAgent.py builds a StateGraph with nodes:
    - How to run: python src/ChatAgent.py --question "What is the system design interview?"
    - parameter `question` to ask the agent a question:
        







