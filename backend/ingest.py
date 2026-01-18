"""Utility to rebuild the policy index manually."""

from rag import RAGHelper


def run_ingest() -> None:
    helper = RAGHelper()
    helper.index_policy()
    print("Indexing completed. PDF available:", helper.pdf_available)


if __name__ == "__main__":
    run_ingest()
