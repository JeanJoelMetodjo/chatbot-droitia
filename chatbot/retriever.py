"""
chatbot/retriever.py
--------------------
Charge l'index FAISS et recherche les chunks
les plus pertinents par rapport à une question.
"""

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import (
    FAISS_INDEX_DIR,
    EMBEDDING_MODEL,
    TOP_K_RESULTS,
)


# ─── Chargement de l'index ────────────────────────────────────────────────────

def load_retriever():
    """Charge l'index FAISS depuis le disque et retourne un retriever."""

    if not FAISS_INDEX_DIR.exists():
        raise FileNotFoundError(
            f"Index FAISS introuvable dans '{FAISS_INDEX_DIR}'.\n"
            "👉 Lance d'abord : python -m chatbot.ingest"
        )

    print("⏳ Chargement de l'index FAISS...")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    vectorstore = FAISS.load_local(
        str(FAISS_INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": TOP_K_RESULTS},
    )

    print("✅ Index FAISS chargé avec succès.\n")
    return retriever


# ─── Recherche de contexte ────────────────────────────────────────────────────

def get_context(retriever, question: str) -> tuple[str, list]:
    """
    Recherche les chunks pertinents pour une question.

    Retourne :
        - context (str)  : texte assemblé des chunks
        - sources (list) : liste des fichiers sources
    """
    docs = retriever.invoke(question)

    # Assembler le contexte
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])

    # Extraire les sources uniques
    sources = list({
        doc.metadata.get("source_file", "inconnu")
        for doc in docs
    })

    return context, sources