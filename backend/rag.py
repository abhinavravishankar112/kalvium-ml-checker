import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from llama_index.core import Document, StorageContext, VectorStoreIndex, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.embeddings import BaseEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
from chromadb import PersistentClient
from pypdf import PdfReader

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "chroma_db")
PDF_PATH = os.path.join(os.path.dirname(__file__), "data", "medical_leave_policy.pdf")
COLLECTION_NAME = "policy"

logger = logging.getLogger(__name__)


@dataclass
class RetrievedSnippet:
    page: int
    snippet: str


class RAGHelper:
    def __init__(self) -> None:
        self.index: Optional[VectorStoreIndex] = None
        self.pdf_available = False
        self.fallback_pages: List[RetrievedSnippet] = []
        self.llm: Optional[Any] = None

    def index_policy(self) -> None:
        if not os.path.exists(PDF_PATH):
            logger.warning("Policy PDF not found; RAG citations disabled.")
            self.pdf_available = False
            return

        try:
            reader = PdfReader(PDF_PATH)
            docs: List[Document] = []
            splitter = SentenceSplitter(chunk_size=512, chunk_overlap=50)

            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if not text.strip():
                    continue
                self.fallback_pages.append(RetrievedSnippet(page=i + 1, snippet=text[:500]))
                for chunk in splitter.split_text(text):
                    docs.append(Document(text=chunk, metadata={"page": i + 1}))

            # Use default embeddings instead of HuggingFace
            # Ollama is optional
            try:
                from llama_index.llms.ollama import Ollama
                Settings.llm = Ollama(model="llama3.1")
                self.llm = Settings.llm
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning("Ollama not available, staying in no-LLM mode: %s", exc)
                self.llm = None
            
            # Skip vector indexing, use keyword search instead
            # This avoids needing OpenAI API key or HuggingFace dependencies
            if docs:
                logger.info("Using keyword search mode (no vector embeddings)")
                self.pdf_available = True  # PDF is loaded for keyword search
                self.index = None  # No vector index, will use keyword fallback
            else:
                logger.warning("No text extracted from policy PDF.")
                self.pdf_available = False
        except Exception as exc:  # pylint: disable=broad-except
            import traceback
            logger.error("Failed to index policy: %s", exc)
            logger.error(traceback.format_exc())
            self.pdf_available = False
            self.index = None

    def retrieve_clauses(self, query: str) -> List[RetrievedSnippet]:
        if not self.pdf_available or not self.index:
            return self._keyword_search(query)
        try:
            query_engine = self.index.as_query_engine(similarity_top_k=3)
            response = query_engine.query(query)
            snippets: List[RetrievedSnippet] = []
            for node in response.source_nodes:
                page = node.metadata.get("page") or 0
                text = node.get_content().strip()
                snippets.append(RetrievedSnippet(page=page, snippet=text[:500]))
            return snippets[:3]
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Vector retrieval failed, falling back to keyword: %s", exc)
            return self._keyword_search(query)

    def _keyword_search(self, query: str) -> List[RetrievedSnippet]:
        if not self.fallback_pages:
            return self._demo_citations()
        terms = [t for t in query.lower().split() if len(t) > 3]
        scored: List[tuple[int, RetrievedSnippet]] = []
        for snippet in self.fallback_pages:
            score = sum(snippet.snippet.lower().count(term) for term in terms)
            scored.append((score, snippet))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [item for score, item in scored[:3] if score > 0] or self.fallback_pages[:3]

    def _demo_citations(self) -> List[RetrievedSnippet]:
        """Return hardcoded demo citations when no PDF is available."""
        return [
            RetrievedSnippet(
                page=1,
                snippet="[Demo citation] Students must submit medical leave requests within 3 calendar days of returning to campus. Medical certificate from a registered practitioner is mandatory for leaves exceeding 2 days."
            ),
            RetrievedSnippet(
                page=2,
                snippet="[Demo citation] For infectious illnesses, lab reports or doctor-documented symptoms are required. Minor ailments like common cold may require additional justification if no doctor consultation occurred."
            ),
        ]

    def generate_policy_advice(
        self, details: Dict[str, Any], retrieved: List[RetrievedSnippet]
    ) -> Dict[str, List[str]]:
        advice_reasons: List[str] = []
        advice_steps: List[str] = []

        if retrieved:
            for snip in retrieved:
                advice_reasons.append(
                    f"Policy page {snip.page} highlights: {snip.snippet[:160]}"
                )
                advice_steps.append(
                    f"Cite page {snip.page} when submitting documents for clarity."
                )

        # Keep advice aligned with deterministic rules; avoid conflicting outcomes.
        if not details.get("has_certificate"):
            advice_steps.append("Attach a doctor-signed certificate to strengthen the request.")
        if not details.get("doctor_visited"):
            advice_steps.append("Include visit notes or plan a consultation to validate symptoms.")
        if details.get("deadline_status") == "Missed Deadline":
            advice_steps.append("Add a brief explanation for late submission as per policy.")

        if self.llm and retrieved:
            try:
                context = "\n".join([f"Page {r.page}: {r.snippet}" for r in retrieved])
                prompt = (
                    "Given the policy excerpts, list two short next steps for a student seeking medical leave. "
                    "Keep suggestions under 20 words each and align with policy; do not contradict provided evidence cues.\n"
                    f"Policy context:\n{context}"
                )
                llm_response = self.llm.complete(prompt)
                for line in llm_response.text.split("\n"):
                    clean = line.strip("- ").strip()
                    if clean:
                        advice_steps.append(clean)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning("LLM generation failed, using deterministic steps only: %s", exc)

        dedup_reasons = list(dict.fromkeys(advice_reasons))
        dedup_steps = list(dict.fromkeys(advice_steps))

        return {"reasons": dedup_reasons, "next_steps": dedup_steps}
