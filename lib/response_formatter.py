"""Response formatting helpers for the LangChain RAG API."""

CHAIN_EXPRESSION = "ChatPromptTemplate | ChatOllama | StrOutputParser"

COMPONENTS = {
    "vector_store": "Chroma",
    "retrieval_method": "similarity_search_with_score",
    "prompt_template": "ChatPromptTemplate",
    "chat_model": "ChatOllama",
    "output_parser": "StrOutputParser",
}

SCORE_TYPE = "Chroma distance; lower usually means closer in this lesson setup"

FALLBACK_ANSWER = (
    "I do not have enough approved runbook context to answer that reliably."
)


def format_sources(scored_documents):
    """Format retrieved documents as source metadata for the API response."""

    sources = []

    for document, distance in scored_documents:
        metadata = document.metadata or {}

        # only metadata goes in the source, not the full text
        source = {
            "source_id": metadata.get("source_id", "unknown"),
            "title": metadata.get("title", "Untitled"),
            "category": metadata.get("category", "Uncategorized"),
            "section": metadata.get("section", "Unspecified"),
            "chunk_id": metadata.get("chunk_id", "unknown"),
            "distance": round(float(distance), 4),
        }
        sources.append(source)

    return sources


def format_langchain_debug(scored_documents, context, top_k, fallback):
    """Return LangChain debug metadata for inspectability."""

    chunk_ids = []
    for document, distance in scored_documents:
        metadata = document.metadata or {}
        chunk_ids.append(metadata.get("chunk_id", "unknown"))

    return {
        "chain_expression": CHAIN_EXPRESSION,
        "components": COMPONENTS,
        "retrieved_count": len(scored_documents),
        "retrieved_chunk_ids": chunk_ids,
        "top_k": top_k,
        "context_characters": len(context),
        "fallback": fallback,
        "score_type": SCORE_TYPE,
    }


def format_success_response(answer, sources, debug):
    """Format a successful RAG response."""

    return {
        "answer": answer.strip(),
        "sources": sources,
        "langchain": debug,
    }


def format_fallback_response(debug):
    """Format a safe response when no usable context is available."""

    return {
        "answer": FALLBACK_ANSWER,
        "sources": [],
        "langchain": debug,
    }


def format_error_response(error, message):
    """Format an API error response."""

    return {
        "error": error,
        "message": message,
    }
