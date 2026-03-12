# 🇧🇯 Chatbot Juridique Bénin — API REST

> API REST d'un chatbot spécialisé en droit pénal béninois, basé sur une architecture **RAG (Retrieval-Augmented Generation)** combinant **FAISS**, **Mistral AI** et **FastAPI**.

---

## 📖 Description

Le **Chatbot Juridique Bénin** est un assistant intelligent conçu pour aider les citoyens béninois à mieux comprendre leurs droits et obligations en matière de droit pénal. Il répond aux questions juridiques en s'appuyant exclusivement sur les textes de loi béninois indexés dans une base vectorielle FAISS.

Ce projet constitue le module **chatbot** d'une plateforme interactive de sensibilisation et de prévention juridique, développée dans le cadre d'un mémoire de fin d'études.

---

## 🏗️ Architecture

```
chatbot-juridique-benin/
│
├── chatbot/
│   ├── __init__.py       # Exposition des fonctions principales
│   ├── ingest.py         # Chargement des PDFs et création de l'index FAISS
│   ├── retriever.py      # Recherche sémantique dans l'index FAISS
│   └── llm.py            # Connexion et génération via l'API Mistral
│
├── data/                 # PDFs des textes juridiques béninois
├── faiss_index/          # Index vectoriel généré automatiquement
├── main.py               # Point d'entrée FastAPI
├── routes.py             # Définition des endpoints de l'API
├── config.py             # Configuration centrale du projet
├── .env                  # Variables d'environnement (non versionné)
├── .env.example          # Template des variables d'environnement
├── .gitignore
└── requirements.txt      # Dépendances Python
```

---

## ⚙️ Fonctionnement (RAG)

```
Utilisateur pose une question
        ↓
FastAPI reçoit la requête
        ↓
FAISS recherche les passages juridiques pertinents
        ↓
Mistral génère une réponse basée sur ces passages
        ↓
Réponse + sources retournées au client
```

---

## 🚀 Installation

### Prérequis
- Python 3.10+
- Une clé API Mistral ([console.mistral.ai](https://console.mistral.ai))

### Étapes

**1. Cloner le projet**
```bash
git clone https://github.com/ton-repo/chatbot-juridique-benin.git
cd chatbot-juridique-benin
```

**2. Créer et activer l'environnement virtuel**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / Mac
python -m venv venv
source venv/bin/activate
```

**3. Installer les dépendances**
```bash
pip install -r requirements.txt
pip install -U langchain-huggingface langchain-text-splitters
```

**4. Configurer les variables d'environnement**
```bash
cp .env.example .env
```
Ouvre `.env` et renseigne ta clé API :
```
MISTRAL_API_KEY=ta_clé_api_mistral
```

**5. Ajouter les PDFs juridiques**

Place tes fichiers PDF dans le dossier `data/` :
```
data/
├── Code_Penal_Beninois.pdf
├── Code_Procedure_Penale.pdf
└── autres_lois.pdf
```

**6. Lancer l'ingestion des documents**
```bash
python -m chatbot.ingest
```
Tu devrais voir :
```
✅ X pages chargées depuis X fichier(s).
✅ X chunks créés.
✅ Index FAISS sauvegardé.
🎉 Ingestion terminée !
```

**7. Lancer le serveur**
```bash
python main.py
```
```
✅ Index FAISS chargé avec succès.
✅ Serveur prêt !
INFO: Uvicorn running on http://0.0.0.0:8000
```

---

## 🔗 Endpoints

| Méthode | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Informations générales sur l'API |
| `POST` | `/api/v1/chat` | Poser une question juridique |
| `POST` | `/api/v1/chat/stream` | Réponse en streaming (mot par mot) |
| `DELETE` | `/api/v1/chat/session/{session_id}` | Réinitialiser une conversation |
| `GET` | `/api/v1/chat/health` | État du serveur |

---

## 📡 Utilisation de l'API

### POST `/api/v1/chat`

**Requête :**
```json
{
  "question": "Qu'est-ce que le vol selon le code pénal béninois ?",
  "session_id": ""
}
```

**Réponse :**
```json
{
  "answer": "Selon l'article X du Code pénal béninois, le vol est défini comme...",
  "sources": ["Code_Penal_Beninois.pdf"],
  "session_id": "uuid-généré-automatiquement"
}
```

> 💡 Conserve le `session_id` retourné pour maintenir le contexte de la conversation dans les requêtes suivantes.

---

### POST `/api/v1/chat/stream`

**Requête :**
```json
{
  "question": "Quelle est la peine pour homicide volontaire ?",
  "session_id": "ton-session-id"
}
```
> La réponse arrive **mot par mot** en streaming (`text/plain`).
> Le `session_id` est retourné dans le header `X-Session-Id`.

---

### DELETE `/api/v1/chat/session/{session_id}`

**Réponse :**
```json
{
  "session_id": "ton-session-id",
  "message": "✅ Conversation réinitialisée avec succès."
}
```

---

### GET `/api/v1/chat/health`

**Réponse :**
```json
{
  "status": "ok",
  "module": "chatbot",
  "sessions": 3
}
```

---

## 📚 Documentation interactive

Une fois le serveur lancé, accède à la documentation Swagger :

```
http://localhost:8000/docs
```

---

## 🧠 Technologies utilisées

| Technologie | Rôle |
|---|---|
| **FastAPI** | Framework web pour l'API REST |
| **Mistral AI** | Modèle de langage pour la génération de réponses |
| **FAISS** | Base vectorielle pour la recherche sémantique |
| **LangChain** | Orchestration du pipeline RAG |
| **HuggingFace** | Modèle d'embedding multilingue |
| **sentence-transformers** | Génération des embeddings des chunks |
| **PyPDF** | Extraction du texte des PDFs |
| **Uvicorn** | Serveur ASGI pour FastAPI |

---




