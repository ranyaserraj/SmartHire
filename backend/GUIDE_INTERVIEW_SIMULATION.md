# 🎯 Guide : Simulation d'Entretien Interactive

## 📋 Vue d'ensemble

Système complet de simulation d'entretien avec reconnaissance vocale permettant aux candidats de s'entraîner à des entretiens pour des offres d'emploi spécifiques.

### Fonctionnalités

✅ **Génération automatique de questions** basées sur l'offre d'emploi  
✅ **Reconnaissance vocale** avec Whisper (OpenAI)  
✅ **Transcription automatique** des réponses  
✅ **Évaluation IA** de chaque réponse  
✅ **Score final et feedback** détaillé  
✅ **Interface interactive** avec enregistrement audio  

---

## 🛠️ Configuration

### 1. Installer les dépendances

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configurer l'API OpenAI

Ajouter votre clé API OpenAI dans `.env` :

```bash
# backend/.env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

> **🔑 Obtenir une clé API :** https://platform.openai.com/api-keys

### 3. Vérifier les services

Démarrer Ollama (si pas déjà fait) :

```bash
docker run -d -p 11434:11434 --name ollama ollama/ollama
docker exec -it ollama ollama pull llama3.2:3b
```

Vérifier la santé des services :

```bash
curl http://localhost:8000/api/v1/interview-simulation/health
```

Réponse attendue :

```json
{
  "whisper": {
    "available": true,
    "error": null
  },
  "ollama": {
    "available": true,
    "error": null
  },
  "ready": true
}
```

---

## 🚀 Utilisation

### 1. Depuis l'interface (Frontend)

1. **Accéder au Dashboard** : http://localhost:3000/dashboard
2. **Rechercher une offre** dans l'onglet "Offres Recommandées" ou "Rechercher"
3. **Cliquer sur "S'entraîner"** à côté d'une offre
4. **Suivre les instructions** :
   - Autoriser l'accès au microphone
   - Lire la question
   - Cliquer sur "Commencer à répondre"
   - Parler clairement
   - Cliquer sur "Arrêter" puis "Envoyer ma réponse"
5. **Recevoir l'évaluation** après toutes les questions

### 2. Via l'API (Backend)

#### Démarrer une session

```bash
POST /api/v1/interview-simulation/start
Content-Type: application/json
Authorization: Bearer YOUR_TOKEN

{
  "job_offer_id": 123,
  "num_questions": 5
}
```

Réponse :

```json
{
  "session_id": "uuid-here",
  "job_title": "Développeur Full Stack",
  "company": "TechCorp",
  "questions": [
    {
      "question_id": 1,
      "question_text": "Parlez-moi de votre expérience avec React...",
      "skill_assessed": "React",
      "difficulty": "intermediaire",
      "expected_keywords": ["hooks", "components", "state", "props"]
    }
  ],
  "total_questions": 5
}
```

#### Transcrire un audio

```bash
POST /api/v1/interview-simulation/transcribe
Content-Type: multipart/form-data
Authorization: Bearer YOUR_TOKEN

audio_file: (fichier .webm, .mp3, .wav)
session_id: uuid-here
question_id: 1
```

Réponse :

```json
{
  "transcription": "J'ai 3 ans d'expérience avec React..."
}
```

#### Obtenir l'évaluation finale

```bash
POST /api/v1/interview-simulation/evaluate/{session_id}
Authorization: Bearer YOUR_TOKEN
```

Réponse :

```json
{
  "session_id": "uuid-here",
  "overall_score": 78.5,
  "passed": true,
  "grade": "B+",
  "strengths": [
    "Bonne maîtrise des concepts React",
    "Exemples concrets et pertinents",
    "Communication claire"
  ],
  "weaknesses": [
    "Manque de profondeur sur les hooks avancés",
    "Peu d'expérience avec Next.js"
  ],
  "recommendations": [
    "Approfondir les hooks personnalisés",
    "Pratiquer Next.js et SSR",
    "Préparer des exemples de projets complexes"
  ],
  "answers_evaluation": [
    {
      "question_id": 1,
      "score": 80.0,
      "feedback": "Bonne réponse montrant une solide compréhension...",
      "key_points_covered": ["hooks", "components", "state management"],
      "improvements": ["Détailler davantage l'architecture"]
    }
  ],
  "completed_at": "2025-12-27T10:30:00"
}
```

---

## 🎯 Architecture

### Backend

```
backend/app/
├── services/
│   ├── whisper_service.py          # Service de transcription Whisper
│   ├── interview_evaluator.py      # Génération et évaluation des entretiens
│   └── local_ai_service.py         # Service Ollama (existant)
├── schemas/
│   └── interview_simulation.py     # Schémas Pydantic
└── api/v1/endpoints/
    └── interview_simulation.py     # Endpoints API
```

### Frontend

```
app/dashboard/
└── interview-simulation/
    └── page.tsx                    # Page d'entretien interactive

hooks/
└── useAudioRecorder.ts             # Hook pour enregistrement audio

components/dashboard/
└── job-search-tabs.tsx             # Bouton "S'entraîner" ajouté
```

---

## 📊 Système de notation

| Score | Note | Statut |
|-------|------|--------|
| 95-100 | A+ | Excellent |
| 90-94 | A | Très bien |
| 85-89 | A- | Bien |
| 80-84 | B+ | Satisfaisant |
| 75-79 | B | Moyen |
| 70-74 | B- | Passable |
| 65-69 | C+ | Faible |
| 60-64 | C | Très faible |
| < 60 | F | Échec |

**Seuil de réussite : 60%**

---

## 🔧 Dépannage

### Erreur : "Service Whisper non disponible"

**Cause :** Clé API OpenAI manquante ou invalide

**Solution :**

```bash
# Vérifier que la clé est configurée
echo $OPENAI_API_KEY

# Ajouter dans .env
OPENAI_API_KEY=sk-your-key-here

# Redémarrer le backend
uvicorn app.main:app --reload
```

### Erreur : "Service Ollama non disponible"

**Cause :** Ollama n'est pas démarré

**Solution :**

```bash
# Démarrer Ollama
docker run -d -p 11434:11434 --name ollama ollama/ollama

# Vérifier
curl http://localhost:11434/api/tags
```

### Erreur : "Impossible d'accéder au microphone"

**Cause :** Permissions non accordées par le navigateur

**Solution :**

1. Vérifier les paramètres du navigateur
2. Autoriser l'accès au microphone pour `localhost:3000`
3. Utiliser HTTPS en production (obligatoire pour MediaRecorder)

### Génération trop lente

**Cause :** Modèle Ollama trop lourd

**Solution :**

```bash
# Utiliser un modèle plus léger
docker exec ollama ollama pull llama3.2:1b

# Modifier config.py
LOCAL_AI_MODEL = "llama3.2:1b"
```

### Qualité de transcription faible

**Cause :** Audio de mauvaise qualité ou bruit ambiant

**Solution :**

- Utiliser un bon microphone
- Enregistrer dans un environnement calme
- Parler clairement et distinctement
- Ajuster les paramètres dans `whisper_service.py` :

```python
# Réduire la température pour plus de précision
temperature=0.0  # Plus déterministe
```

---

## 📈 Améliorations futures

- [ ] **Stockage persistant** des sessions (PostgreSQL/Redis)
- [ ] **Historique** des entretiens passés
- [ ] **Comparaison** avec d'autres candidats
- [ ] **Vidéo** en plus de l'audio
- [ ] **Multi-langues** (anglais, arabe, etc.)
- [ ] **Analyse émotionnelle** (sentiment analysis)
- [ ] **Feedback en temps réel** pendant l'enregistrement
- [ ] **Mode "Mock Interview"** avec plusieurs interviewers IA

---

## 💡 Conseils pour les candidats

### Avant l'entretien

✅ Tester son microphone  
✅ Préparer des exemples concrets  
✅ Relire l'offre d'emploi  
✅ S'installer dans un endroit calme  

### Pendant l'entretien

✅ Parler clairement et distinctement  
✅ Utiliser la méthode STAR (Situation, Tâche, Action, Résultat)  
✅ Donner des exemples concrets  
✅ Rester structuré dans ses réponses  

### Après l'entretien

✅ Lire attentivement le feedback  
✅ Noter les points à améliorer  
✅ Recommencer pour s'améliorer  
✅ Pratiquer les compétences identifiées comme faibles  

---

## 📞 Support

- **Documentation API :** http://localhost:8000/docs
- **Logs Backend :** `backend/logs/`
- **Vérifier santé :** http://localhost:8000/api/v1/interview-simulation/health

---

## 🎓 Ressources

- [Whisper API Documentation](https://platform.openai.com/docs/guides/speech-to-text)
- [Ollama Documentation](https://ollama.ai/docs)
- [MediaRecorder API](https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder)
- [Méthode STAR pour entretiens](https://www.indeed.com/career-advice/interviewing/how-to-use-the-star-interview-response-technique)

