#!/usr/bin/env python3
import os
import warnings
import logging

warnings.filterwarnings("ignore")
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
os.environ["TOKENIZERS_PARALLELISM"] = "false"
"""
RAG Module using Gemini (Google GenAI SDK - Latest)

All dependencies kept exactly as original.
Only logic issues fixed:
  1. Global instance created lazily (not at import time) — prevents crash on import
  2. Empty knowledge base guard — prevents FAISS crash on empty/whitespace file
  3. Raw error string no longer leaks to user — clean fallback message returned
  4. Document metadata added — helps debug RAG chunk provenance
  5. None-check on vector_store before similarity_search
"""

from dotenv import load_dotenv

load_dotenv()

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

from google import genai


class KnowledgeRetriever:
    def __init__(self, path: str = "data/knowledge.md"):
        self.path = path
        self.vector_store = None

        self._setup()
        self._load_data()

    # ---------------- Setup ----------------
    def _setup(self):
        # Embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

        # API Key
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in .env")

        # Gemini SDK
        self.client = genai.Client(api_key=api_key)
        self.model_name = "models/gemini-flash-latest"

    # ---------------- Load Data ----------------
    def _load_data(self):
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"{self.path} not found")

        with open(self.path, "r", encoding="utf-8") as f:
            text = f.read()

        # FIX 2: Guard against empty or whitespace-only knowledge base.
        # FAISS.from_documents([]) raises ValueError: "No documents to index"
        if not text.strip():
            raise ValueError(
                f"{self.path} is empty. Please add knowledge content before running."
            )

        # FIX 4: Add metadata so retrieved chunks have source provenance —
        # helps when debugging which part of the knowledge base answered a query.
        docs = [Document(page_content=text, metadata={"source": self.path})]
        chunks = self.splitter.split_documents(docs)

        self.vector_store = FAISS.from_documents(chunks, self.embeddings)

    # ---------------- RAG ----------------
    def get_answer(self, query: str) -> str:
        # FIX 5: Guard against vector_store being None before calling search.
        # Prevents AttributeError if _load_data somehow left it uninitialized.
        if self.vector_store is None:
            return "I don't have that information right now. Please try again later."

        try:
            # Retrieve top-k relevant chunks
            docs = self.vector_store.similarity_search(query, k=3)

            if not docs:
                return "I don't have that information."

            context = "\n\n".join([d.page_content for d in docs])

            prompt = f"""
You are an AI Sales Assistant.
Use FlowZint service and hackathon information as the verified demo business data.
Answer STRICTLY and ONLY from the context provided below.
Do NOT add any information not present in the context.
Do NOT make assumptions or use general knowledge.
Do NOT add extra features, pricing details, or policies that are not explicitly mentioned.
If the answer is not in the context, say exactly: "I don't have that information."

Context:
{context}

Question:
{query}

Answer:
"""

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if not response or not response.text:
                return "I don't have that information."

            return response.text.strip()

        # FIX 3: Never leak raw exception strings to the user.
        # agent.py only checks for "I apologize" / "I couldn't find",
        # so "Error: 429 quota exceeded" would be shown as a product answer.
        # Return a clean user-facing fallback instead, and print for debugging.
        except Exception as e:
            print(f"[RAG ERROR] {str(e)}")          # visible in terminal for dev
            return "I'm having trouble retrieving that information. Please try again."


# ---------------- Global Instance (Lazy) ----------------
# FIX 1: Do NOT create the instance at module level like this:
#
#   retriever = KnowledgeRetriever()   ← OLD: runs on import, crashes if
#                                            .env or knowledge.md is missing
#
# Instead, use a lazy singleton: the object is created only on the first
# actual call to get_answer(), not at import time.
# This means importing rag.py never crashes, even in test environments.

_retriever: "KnowledgeRetriever | None" = None


def _get_retriever() -> KnowledgeRetriever:
    """
    Return the singleton KnowledgeRetriever, creating it on first call.
    Lazy initialization prevents crashes at import time.
    """
    global _retriever
    if _retriever is None:
        _retriever = KnowledgeRetriever()
    return _retriever


def get_answer(query: str) -> str:
    """
    Public interface used by agent.py.

    Args:
        query (str): User's question.

    Returns:
        str: Answer from RAG pipeline or a clean fallback message.
    """
    return _get_retriever().get_answer(query)
