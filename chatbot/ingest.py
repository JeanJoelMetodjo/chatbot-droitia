"""
chatbot/ingest.py
-----------------
Charge les PDFs juridiques, les découpe en chunks,
génère les embeddings et sauvegarde l'index FAISS.

Usage :
    python -m chatbot.ingest
"""

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
#from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import (
    DATA_DIR,
    FAISS_INDEX_DIR,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


# ─── Chargement des PDFs ──────────────────────────────────────────────────────

def load_documents() -> list:
    """Charge tous les PDFs du dossier data/"""
    documents = []
    pdf_files = list(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"Aucun PDF trouvé dans '{DATA_DIR}'.\n"
            "👉 Placez vos fichiers juridiques dans le dossier data/"
        )

    for pdf_path in pdf_files:
        print(f"  📄 Chargement : {pdf_path.name}")
        loader = PyPDFLoader(str(pdf_path))
        docs = loader.load()

        # Ajouter le nom du fichier source dans les métadonnées
        for doc in docs:
            doc.metadata["source_file"] = pdf_path.name

        documents.extend(docs)

    print(f"\n✅ {len(documents)} pages chargées depuis {len(pdf_files)} fichier(s).\n")
    return documents


# ─── Découpage en chunks ──────────────────────────────────────────────────────

def split_documents(documents: list) -> list:
    """Découpe les documents en petits morceaux exploitables par le LLM."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"✅ {len(chunks)} chunks créés (taille ~{CHUNK_SIZE} caractères).\n")
    return chunks


# ─── Création de l'index FAISS ────────────────────────────────────────────────

def build_faiss_index(chunks: list) -> None:
    """Génère les embeddings et sauvegarde l'index FAISS."""
    print(f"⏳ Chargement du modèle d'embedding...")
    print("   (Premier lancement : téléchargement ~120 Mo, patientez...)\n")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    print("⏳ Construction de l'index FAISS...")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Sauvegarde
   
    FAISS_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    index_path = str(FAISS_INDEX_DIR.resolve())  # Chemin absolu résolu
    vectorstore.save_local(index_path)

    print(f"✅ Index FAISS sauvegardé dans '{FAISS_INDEX_DIR}/'.\n")


# ─── Point d'entrée ───────────────────────────────────────────────────────────

def run_ingestion():
    """Lance le processus complet d'ingestion."""
    print("=" * 55)
    print("   CHATBOT JURIDIQUE BÉNIN — Ingestion des documents")
    print("=" * 55 + "\n")

    docs   = load_documents()
    chunks = split_documents(docs)
    build_faiss_index(chunks)

    print("🎉 Ingestion terminée ! Index FAISS prêt.")


if __name__ == "__main__":
    run_ingestion()