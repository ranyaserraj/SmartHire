# 🎯 Simulation d'Entretien Interactive - SmartHire

## 🚀 Fonctionnalité Complète Implémentée

Système de simulation d'entretien avec **reconnaissance vocale** permettant aux candidats de s'entraîner à des entretiens pour des offres d'emploi spécifiques.

---

## ✨ Fonctionnalités

### 🎤 Reconnaissance Vocale
- **Enregistrement audio** directement depuis le navigateur
- **Transcription automatique** avec Whisper (OpenAI)
- **Support multi-formats** : WebM, MP3, WAV
- **Contrôles avancés** : Pause, Reprendre, Arrêter

### 🤖 Intelligence Artificielle
- **Génération de questions** adaptées à l'offre d'emploi
- **Évaluation automatique** des réponses
- **Feedback détaillé** avec points forts et axes d'amélioration
- **Score et note finale** (A+, A, B, C, D, F)

### 📊 Évaluation Complète
- **Score global** sur 100
- **Évaluation par question** avec feedback spécifique
- **Points clés couverts** identifiés
- **Recommandations personnalisées** pour progresser
- **Seuil de réussite** : 60%

---

## 📁 Architecture

### Backend (FastAPI)

```
backend/
├── app/
│   ├── services/
│   │   ├── whisper_service.py          # 🎤 Transcription Whisper
│   │   ├── interview_evaluator.py      # 🤖 Génération & Évaluation
│   │   └── local_ai_service.py         # 🧠 Service Ollama
│   ├── schemas/
│   │   └── interview_simulation.py     # 📋 Schémas Pydantic
│   └── api/v1/endpoints/
│       └── interview_simulation.py     # 🔌 Endpoints API
├── test_interview_simulation.py        # 🧪 Tests
├── GUIDE_INTERVIEW_SIMULATION.md       # 📖 Guide complet
└── ENV_EXAMPLE.txt                     # ⚙️ Configuration exemple
```

### Frontend (Next.js)

```
app/
├── dashboard/
│   └── interview-simulation/
│       └── page.tsx                    # 🎬 Page d'entretien interactive
hooks/
└── useAudioRecorder.ts                 # 🎙️ Hook enregistrement audio
components/dashboard/
└── job-search-tabs.tsx                 # 🔘 Bouton "S'entraîner"
lib/
└── config.ts                           # 🔧 Configuration API
```

---

## 🛠️ Installation Rapide

### 1. Backend

```bash
cd backend

# Installer les dépendances
pip install -r requirements.txt

# Configurer l'API OpenAI
# Créer un fichier .env avec :
OPENAI_API_KEY=sk-your-key-here

# Démarrer Ollama (si pas déjà fait)
docker run -d -p 11434:11434 --name ollama ollama/ollama
docker exec -it ollama ollama pull llama3.2:3b

# Tester les services
python test_interview_simulation.py

# Démarrer le serveur
uvicorn app.main:app --reload
```

### 2. Frontend

```bash
cd ..  # Retour à la racine

# Installer les dépendances (si pas déjà fait)
npm install

# Démarrer le serveur de développement
npm run dev
```

---

## 📖 Utilisation

### 1. Depuis l'Interface Web

1. **Accéder au Dashboard** : http://localhost:3000/dashboard
2. **Rechercher une offre** dans "Offres Recommandées" ou "Rechercher"
3. **Cliquer sur "S'entraîner"** (bouton violet) à côté d'une offre
4. **Autoriser le microphone** quand le navigateur le demande
5. **Suivre les étapes** :
   - Lire la question affichée
   - Cliquer sur "Commencer à répondre"
   - Parler clairement dans le microphone
   - Cliquer sur "Arrêter" puis "Envoyer ma réponse"
   - Passer à la question suivante automatiquement
6. **Recevoir l'évaluation** après la dernière question

### 2. Via l'API

#### Démarrer une session

```bash
POST /api/v1/interview-simulation/start
{
  "job_offer_id": 123,
  "num_questions": 5
}
```

#### Transcrire un audio

```bash
POST /api/v1/interview-simulation/transcribe
Content-Type: multipart/form-data

audio_file: (fichier audio)
session_id: "uuid"
question_id: 1
```

#### Obtenir l'évaluation

```bash
POST /api/v1/interview-simulation/evaluate/{session_id}
```

---

## 🎯 Endpoints API

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/interview-simulation/start` | Démarrer une session |
| POST | `/interview-simulation/transcribe` | Transcrire un audio |
| POST | `/interview-simulation/submit-answer` | Soumettre une réponse texte |
| GET | `/interview-simulation/session/{id}/status` | Statut de la session |
| POST | `/interview-simulation/evaluate/{id}` | Évaluer l'entretien |
| GET | `/interview-simulation/health` | Santé des services |

**Documentation complète** : http://localhost:8000/docs

---

## 📊 Système de Notation

| Score | Note | Statut |
|-------|------|--------|
| 95-100 | A+ | Excellent |
| 90-94 | A | Très bien |
| 85-89 | A- | Bien |
| 80-84 | B+ | Satisfaisant |
| 75-79 | B | Moyen |
| 70-74 | B- | Passable |
| 60-69 | C | Faible |
| < 60 | F | Échec |

**Seuil de réussite : 60%**

---

## 🔧 Configuration Requise

### Services Externes

1. **OpenAI API** (Whisper)
   - Clé API requise : https://platform.openai.com/api-keys
   - Coût : ~$0.006 par minute d'audio
   - Variable d'environnement : `OPENAI_API_KEY`

2. **Ollama** (Local AI)
   - Installation Docker : `docker run -d -p 11434:11434 --name ollama ollama/ollama`
   - Modèle recommandé : `llama3.2:3b` (2.0 GB)
   - Gratuit et local

### Navigateur

- **Chrome/Edge** : Recommandé (meilleur support MediaRecorder)
- **Firefox** : Supporté
- **Safari** : Supporté (nécessite HTTPS en production)

---

## 🐛 Dépannage

### ❌ "Service Whisper non disponible"

**Cause** : Clé API OpenAI manquante

**Solution** :
```bash
# Ajouter dans backend/.env
OPENAI_API_KEY=sk-your-key-here

# Redémarrer le backend
uvicorn app.main:app --reload
```

### ❌ "Service Ollama non disponible"

**Cause** : Ollama n'est pas démarré

**Solution** :
```bash
docker run -d -p 11434:11434 --name ollama ollama/ollama
docker exec -it ollama ollama pull llama3.2:3b
```

### ❌ "Impossible d'accéder au microphone"

**Cause** : Permissions non accordées

**Solution** :
1. Vérifier les paramètres du navigateur
2. Autoriser l'accès au microphone pour `localhost:3000`
3. En production, utiliser HTTPS (obligatoire)

### ⚠️ Génération trop lente

**Cause** : Modèle Ollama trop lourd pour votre CPU

**Solution** :
```bash
# Utiliser un modèle plus léger
docker exec ollama ollama pull llama3.2:1b

# Modifier backend/app/core/config.py
LOCAL_AI_MODEL = "llama3.2:1b"
```

---

## 💡 Conseils pour les Candidats

### Avant l'entretien
✅ Tester son microphone  
✅ Préparer des exemples concrets de projets  
✅ Relire attentivement l'offre d'emploi  
✅ S'installer dans un endroit calme  

### Pendant l'entretien
✅ Parler clairement et distinctement  
✅ Utiliser la méthode STAR (Situation, Tâche, Action, Résultat)  
✅ Donner des exemples concrets et mesurables  
✅ Structurer ses réponses (intro, développement, conclusion)  

### Après l'entretien
✅ Lire attentivement le feedback  
✅ Noter les points à améliorer  
✅ Recommencer pour s'entraîner davantage  
✅ Travailler sur les compétences identifiées comme faibles  

---

## 📈 Améliorations Futures Possibles

- [ ] **Stockage persistant** des sessions (PostgreSQL/Redis)
- [ ] **Historique** des entretiens passés
- [ ] **Comparaison** avec d'autres candidats (anonymisé)
- [ ] **Vidéo** en plus de l'audio (analyse du langage corporel)
- [ ] **Multi-langues** (anglais, arabe, espagnol)
- [ ] **Analyse émotionnelle** (sentiment analysis)
- [ ] **Feedback en temps réel** pendant l'enregistrement
- [ ] **Mode "Mock Interview"** avec plusieurs interviewers IA
- [ ] **Export PDF** du rapport d'évaluation
- [ ] **Partage** du rapport avec un recruteur

---

## 📞 Support & Documentation

- **Guide complet** : `backend/GUIDE_INTERVIEW_SIMULATION.md`
- **API Documentation** : http://localhost:8000/docs
- **Tests** : `python backend/test_interview_simulation.py`
- **Vérifier santé** : http://localhost:8000/api/v1/interview-simulation/health

---

## 🎓 Ressources Utiles

- [Whisper API Documentation](https://platform.openai.com/docs/guides/speech-to-text)
- [Ollama Documentation](https://ollama.ai/docs)
- [MediaRecorder API](https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder)
- [Méthode STAR pour entretiens](https://www.indeed.com/career-advice/interviewing/how-to-use-the-star-interview-response-technique)
- [Préparer un entretien technique](https://www.freecodecamp.org/news/how-to-prepare-for-a-technical-interview/)

---

## 🎉 Résumé de l'Implémentation

### ✅ Backend Complet
- [x] Service Whisper pour transcription audio
- [x] Service d'évaluation avec Ollama
- [x] Endpoints API complets
- [x] Gestion des sessions d'entretien
- [x] Évaluation automatique avec scoring
- [x] Health check des services
- [x] Tests automatisés

### ✅ Frontend Complet
- [x] Page d'entretien interactive
- [x] Hook d'enregistrement audio
- [x] Contrôles audio (pause, reprendre, arrêter)
- [x] Affichage des questions
- [x] Transcription en temps réel
- [x] Page de résultats avec score et feedback
- [x] Bouton "S'entraîner" dans les offres
- [x] Design moderne et responsive

### ✅ Documentation
- [x] Guide complet d'utilisation
- [x] Configuration exemple
- [x] Script de test
- [x] README récapitulatif

---

## 🚀 Prêt à Utiliser !

Le système est **100% fonctionnel** et prêt à être utilisé. Il suffit de :

1. **Configurer l'API OpenAI** (clé dans `.env`)
2. **Démarrer Ollama** (Docker)
3. **Lancer le backend** (`uvicorn app.main:app --reload`)
4. **Lancer le frontend** (`npm run dev`)
5. **Accéder à** http://localhost:3000/dashboard

**Bonne chance pour vos entretiens ! 🎯**

