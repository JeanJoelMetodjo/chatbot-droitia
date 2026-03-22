# """
# main.py

# Point d'entrée principal de l'API chatbot juridique béninois.
# """

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from contextlib import asynccontextmanager

# from routes import router, init_services

# import asyncio

# from config import API_HOST, API_PORT
# import os

# # ─── Cycle de vie ─────────────────────────────────────────────────────────────

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     print("\n Démarrage du serveur...")
#     print("=" * 50)
#     init_services()
#     print("=" * 50)
#     print(" Serveur prêt !\n")
#     yield
#     print("\n Arrêt du serveur.")


# # ─── Application ──────────────────────────────────────────────────────────────

# app = FastAPI(
#     title="Chatbot Juridique Bénin",
#     description="API REST du chatbot juridique spécialisé en droit pénal béninois.",
#     version="1.0.0",
#     lifespan=lifespan,
# )


# # ─── CORS ─────────────────────────────────────────────────────────────────────

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],   # En production : remplace par l'URL du frontend
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # ─── Routes ───────────────────────────────────────────────────────────────────

# app.include_router(router, prefix="/api/v1")


# # ─── Route racine ─────────────────────────────────────────────────────────────

# @app.get("/", tags=["Général"])
# async def root():
#     return {
#         "message" : "Bienvenue sur l'API du Chatbot Juridique Bénin 🇧🇯",
#         "version" : "1.0.0",
#         "docs"    : "/docs",
#         "endpoints": {
#             "chat"    : "POST /api/v1/chat",
#             "stream"  : "POST /api/v1/chat/stream",
#             "reset"   : "DELETE /api/v1/chat/session/{session_id}",
#             "health"  : "GET /api/v1/chat/health",
#         }
#     }


# # ─── Lancement ────────────────────────────────────────────────────────────────

# if __name__ == "__main__":
#     import uvicorn
#     port = int(os.getenv("PORT", 8000))
#     uvicorn.run(
#         "main:app",
#         host="0.0.0.0",
#         port=port,
#         reload=False,
#     )




from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from routes import router, init_services
from config import API_HOST, API_PORT
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Lancer init_services en arrière-plan pour ne pas bloquer le démarrage
    asyncio.create_task(init_services_async())
    yield

async def init_services_async():
    try:
        print("Chargement des services en arrière-plan...")
        init_services()
        print("Services chargés avec succès.")
    except Exception as e:
        print(f"Erreur chargement services: {e}")

app = FastAPI(
    title="Chatbot Juridique Bénin",
    description="API REST du chatbot juridique spécialisé en droit pénal béninois.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Bienvenue sur l'API du Chatbot Juridique Bénin",
        "version": "1.0.0",
        "docs":    "/docs",
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
