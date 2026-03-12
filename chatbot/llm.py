"""
chatbot/llm.py
--------------
Gère la connexion avec l'API Mistral et
la génération de réponses basées sur le contexte juridique.
"""

from mistralai import Mistral
from mistralai.models import UserMessage, SystemMessage

from config import MISTRAL_API_KEY, MISTRAL_MODEL


# ─── Client Mistral ───────────────────────────────────────────────────────────

def get_mistral_client() -> Mistral:
    """Initialise et retourne le client Mistral."""
    if not MISTRAL_API_KEY:
        raise ValueError(
            "Clé API Mistral manquante.\n"
            "👉 Ajoute MISTRAL_API_KEY dans ton fichier .env"
        )
    return Mistral(api_key=MISTRAL_API_KEY)


# ─── Prompt système ───────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Tu es un assistant juridique spécialisé dans le droit pénal béninois.
Tu aides les citoyens à comprendre leurs droits et obligations selon les lois en vigueur au Bénin.

Règles strictes à respecter :
1. Réponds UNIQUEMENT en te basant sur le contexte juridique fourni.
2. Si la réponse ne se trouve pas dans le contexte, dis clairement :
   "Je n'ai pas trouvé d'information sur ce sujet dans les textes juridiques disponibles."
3. Cite toujours l'article ou la loi concernée quand c'est possible.
4. Utilise un langage simple et accessible pour le grand public.
5. Ne donne jamais de conseil juridique personnel — oriente vers un professionnel si nécessaire.
6. Réponds toujours en français.
"""


# ─── Génération de réponse ────────────────────────────────────────────────────

def generate_response(
    client: Mistral,
    question: str,
    context: str,
    chat_history: list = [],
) -> str:
    """
    Génère une réponse à partir de la question et du contexte juridique.

    Args:
        client       : Client Mistral initialisé
        question     : Question de l'utilisateur
        context      : Chunks juridiques pertinents (depuis FAISS)
        chat_history : Historique de la conversation (pour le contexte multi-tours)

    Returns:
        str : Réponse générée par Mistral
    """

    # Message utilisateur avec contexte injecté
    user_message = f"""Contexte juridique extrait des textes de loi :
\"\"\"
{context}
\"\"\"

Question du citoyen : {question}

Réponds de manière claire, pédagogique et précise en te basant sur le contexte ci-dessus.
"""

    # Construction des messages (historique + nouveau message)
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *chat_history,
        UserMessage(content=user_message),
    ]

    # Appel API Mistral
    response = client.chat.complete(
        model=MISTRAL_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=1024,
    )

    return response.choices[0].message.content