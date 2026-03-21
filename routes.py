"""
routes.py
---------
Endpoints du chatbot juridique béninois.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from uuid import uuid4

from chatbot import (
    load_retriever,
    get_context,
    get_mistral_client,
    generate_response,
)
from chatbot.llm import SYSTEM_PROMPT
from config import MISTRAL_MODEL

router = APIRouter()

# ─── Initialisation ───────────────────────────────────────────────────────────

retriever      = None
mistral_client = None

# Stockage des historiques en mémoire
# { session_id: [ {role, content}, ... ] }
conversation_store = {}


def init_services():
    """Initialise le retriever FAISS et le client Mistral."""
    global retriever, mistral_client
    retriever      = load_retriever()
    mistral_client = get_mistral_client()


# ─── Schémas de données ───────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    question:   str
    session_id: str = ""


class ChatResponse(BaseModel):
    answer:     str
    sources:    list[str]
    session_id: str


class SessionResponse(BaseModel):
    session_id: str
    message:    str


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Poser une question juridique",
    tags=["Chatbot"],
)
async def chat(request: ChatRequest):
    """
    Reçoit une question juridique et retourne
    une réponse basée sur les textes de loi béninois.
    """
    try:
        session_id = request.session_id or str(uuid4())

        if session_id not in conversation_store:
            conversation_store[session_id] = []

        history = conversation_store[session_id]

        # 1. Rechercher le contexte juridique
        context, sources = get_context(retriever, request.question)

        # 2. Générer la réponse
        answer = generate_response(
            client=mistral_client,
            question=request.question,
            context=context,
            chat_history=history,
        )

        # 3. Mettre à jour l'historique
        history.append({"role": "user",      "content": request.question})
        history.append({"role": "assistant", "content": answer})

        # Limiter aux 10 derniers échanges
        if len(history) > 20:
            conversation_store[session_id] = history[-20:]

        return ChatResponse(
            answer=answer,
            sources=sources,
            session_id=session_id,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/chat/stream",
    summary="Réponse en streaming mot par mot",
    tags=["Chatbot"],
)
async def chat_stream(request: ChatRequest):
    """Retourne la réponse du chatbot mot par mot."""
    try:
        session_id = request.session_id or str(uuid4())

        if session_id not in conversation_store:
            conversation_store[session_id] = []

        history = conversation_store[session_id]

        context, sources = get_context(retriever, request.question)

        from mistralai.models import UserMessage, SystemMessage

        user_message = f"""Contexte juridique extrait des textes de loi :
\"\"\"
{context}
\"\"\"

Question du citoyen : {request.question}

Réponds de manière claire, pédagogique et précise.
"""
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            *history,
            UserMessage(content=user_message),
        ]

        full_answer = []

        async def stream_generator():
            with mistral_client.chat.stream(
                model=MISTRAL_MODEL,
                messages=messages,
                temperature=0.2,
                max_tokens=4096,
            ) as stream:
                for chunk in stream:
                    delta = chunk.data.choices[0].delta.content
                    if delta:
                        full_answer.append(delta)
                        yield delta

            history.append({"role": "user",      "content": request.question})
            history.append({"role": "assistant", "content": "".join(full_answer)})
            if len(history) > 20:
                conversation_store[session_id] = history[-20:]

        return StreamingResponse(
            stream_generator(),
            media_type="text/plain",
            headers={"X-Session-Id": session_id},
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/chat/session/{session_id}",
    response_model=SessionResponse,
    summary="Réinitialiser une conversation",
    tags=["Chatbot"],
)
async def reset_session(session_id: str):
    """Efface l'historique d'une session de conversation."""
    if session_id in conversation_store:
        del conversation_store[session_id]
        return SessionResponse(
            session_id=session_id,
            message="✅ Conversation réinitialisée avec succès."
        )
    return SessionResponse(
        session_id=session_id,
        message="ℹ️ Session introuvable ou déjà réinitialisée."
    )


@router.get(
    "/chat/health",
    summary="Vérifier l'état du chatbot",
    tags=["Chatbot"],
)
async def chat_health():
    """Vérifie que le chatbot est opérationnel."""
    return {
        "status"  : "ok",
        "module"  : "chatbot",
        "sessions": len(conversation_store),
    }