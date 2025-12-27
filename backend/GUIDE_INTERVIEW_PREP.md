# 🎯 Guide - Système de Préparation d'Entretien avec IA Locale

## 📋 Vue d'ensemble

Ce système génère des questions d'entretien **personnalisées** basées sur les compétences extraites du CV du candidat, en utilisant **Ollama** (IA locale) avec le modèle **llama3.1**.

---

## 🚀 Installation et Configuration

### 1. Prérequis

- **Docker** installé et fonctionnel
- **Ollama** via Docker
- **PostgreSQL** avec la base de données SmartHire
- **Python 3.9+** avec les dépendances installées

### 2. Démarrer Ollama

```bash
# Démarrer le conteneur Ollama
docker run -d -p 11434:11434 --name ollama ollama/ollama

# Télécharger le modèle llama3.1
docker exec -it ollama ollama pull llama3.1

# Vérifier que le modèle est installé
docker exec -it ollama ollama list
```

### 3. Configuration `.env`

Ajoutez ces variables dans votre fichier `.env` :

```env
# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
LOCAL_AI_MODEL=llama3.1
```

### 4. Installer les dépendances

```bash
cd backend
pip install -r requirements.txt
```

La dépendance `httpx` est déjà ajoutée pour les appels HTTP vers Ollama.

---

## 🧪 Tests

### Test de connexion Ollama

```bash
python test_interview_prep.py
```

Ce script teste :
1. ✅ Connexion à Ollama
2. ✅ Génération de questions d'entretien avec des données de test

---

## 📡 API Endpoint

### POST `/api/v1/interview-prep/generate`

Génère des questions d'entretien personnalisées pour un CV.

#### Headers
```
Authorization: Bearer <token>
Content-Type: application/json
```

#### Request Body
```json
{
  "cv_id": 1,
  "num_questions": 8,
  "experience_level": "intermediaire"
}
```

**Paramètres:**
- `cv_id` (int, requis) : ID du CV dans la base de données
- `num_questions` (int, optionnel, défaut: 6) : Nombre de questions à générer (1-30)
- `experience_level` (string, optionnel, défaut: "intermediaire") : Niveau d'expérience
  - Valeurs possibles: `"junior"`, `"intermediaire"`, `"senior"`

#### Response (200 OK)
```json
{
  "candidate_summary": "Résumé du profil du candidat...",
  "focus_areas": [
    "Développement backend avec Python",
    "APIs REST avec FastAPI",
    "Gestion de bases de données PostgreSQL"
  ],
  "questions": [
    {
      "skill": "Python",
      "question": "Expliquez comment vous avez utilisé Python dans vos projets récents. Donnez un exemple concret.",
      "difficulty": "intermediaire",
      "tips": "Structurez votre réponse avec un contexte, votre action, et le résultat obtenu.",
      "key_points": [
        "Exemple concret de projet",
        "Bibliothèques utilisées",
        "Résultats obtenus"
      ]
    },
    {
      "skill": "FastAPI",
      "question": "Décrivez votre expérience avec FastAPI pour créer des APIs REST. Quels sont les avantages que vous avez constatés?",
      "difficulty": "intermediaire",
      "tips": "Mentionnez la performance, la facilité d'utilisation, et donnez un exemple d'endpoint que vous avez créé.",
      "key_points": [
        "Architecture de l'API",
        "Gestion des dépendances",
        "Validation des données"
      ]
    }
  ]
}
```

#### Erreurs possibles

**404 - CV introuvable**
```json
{
  "detail": "CV introuvable"
}
```

**400 - Aucune compétence**
```json
{
  "detail": "Aucune compétence trouvée dans ce CV. Veuillez extraire les compétences avant de générer des questions."
}
```

**500 - Erreur de génération**
```json
{
  "detail": "Erreur lors de la génération des questions d'entretien"
}
```

---

## 🔧 Architecture

### Fichiers créés

```
backend/
├── app/
│   ├── core/
│   │   └── config.py                    # Configuration Ollama (OLLAMA_HOST, LOCAL_AI_MODEL)
│   ├── services/
│   │   ├── local_ai_service.py          # Service HTTP vers Ollama
│   │   └── interview_generator.py       # Générateur de questions
│   ├── schemas/
│   │   └── interview.py                 # Schémas Pydantic (Request/Response)
│   └── api/v1/endpoints/
│       └── interview_prep.py            # Endpoint FastAPI
├── test_interview_prep.py               # Script de test
└── GUIDE_INTERVIEW_PREP.md             # Ce guide
```

### Flux de données

```
1. Client → POST /api/v1/interview-prep/generate
2. Endpoint → Récupère CV depuis DB (avec compétences extraites)
3. InterviewGenerator → Construit prompt personnalisé
4. LocalAIService → Appel HTTP vers Ollama (llama3.1)
5. Ollama → Génère JSON structuré avec questions
6. Endpoint → Retourne réponse au client
```

---

## 💡 Exemples d'utilisation

### cURL

```bash
# Générer 8 questions pour le CV ID 1
curl -X POST "http://localhost:8000/api/v1/interview-prep/generate" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cv_id": 1,
    "num_questions": 8,
    "experience_level": "intermediaire"
  }'
```

### Python (httpx)

```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8000/api/v1/interview-prep/generate",
        headers={"Authorization": "Bearer YOUR_TOKEN"},
        json={
            "cv_id": 1,
            "num_questions": 8,
            "experience_level": "intermediaire"
        }
    )
    result = response.json()
    print(result)
```

### JavaScript (fetch)

```javascript
const response = await fetch('http://localhost:8000/api/v1/interview-prep/generate', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    cv_id: 1,
    num_questions: 8,
    experience_level: 'intermediaire'
  })
});

const data = await response.json();
console.log(data);
```

---

## 🐛 Dépannage

### Erreur: "Erreur réseau vers Ollama"

**Cause:** Ollama n'est pas démarré ou inaccessible.

**Solution:**
```bash
# Vérifier que le conteneur est en cours d'exécution
docker ps | grep ollama

# Démarrer Ollama si nécessaire
docker start ollama

# Vérifier l'URL dans .env
echo $OLLAMA_HOST  # Doit être http://localhost:11434
```

### Erreur: "Réponse Ollama non conforme au JSON attendu"

**Cause:** Le modèle n'a pas généré un JSON valide.

**Solution:**
- Vérifiez que le modèle `llama3.1` est bien installé
- Le prompt demande explicitement un format JSON, mais certains modèles peuvent avoir des difficultés
- Augmentez le `temperature` dans `local_ai_service.py` si nécessaire (actuellement 0.4)

### Erreur: "Aucune compétence trouvée dans ce CV"

**Cause:** Le CV n'a pas de compétences extraites (`competences_extraites` est vide ou null).

**Solution:**
1. Assurez-vous que le CV a été uploadé et traité
2. Vérifiez que l'extraction de compétences a fonctionné
3. Consultez la table `cvs` dans la DB pour vérifier `competences_extraites`

### Le backend ne démarre pas

**Cause:** Erreur d'import ou de configuration.

**Solution:**
```bash
# Vérifier les imports
python -c "from app.services.local_ai_service import LocalAIService; print('OK')"

# Vérifier la configuration
python -c "from app.core.config import settings; print(settings.OLLAMA_HOST)"
```

---

## 📊 Performance

- **Temps de génération:** ~5-15 secondes (dépend du nombre de questions et de la puissance de la machine)
- **Ressources:** Ollama nécessite ~4-8 GB de RAM pour llama3.1
- **Concurrence:** L'endpoint est async, peut gérer plusieurs requêtes simultanées

---

## 🔒 Sécurité

- ✅ Authentification requise (JWT token)
- ✅ Vérification que le CV appartient à l'utilisateur
- ✅ Validation des entrées (Pydantic schemas)
- ✅ Gestion d'erreurs complète
- ✅ Logging des erreurs

---

## 🚀 Prochaines améliorations possibles

1. **Cache des questions** : Éviter de régénérer les mêmes questions
2. **Historique** : Sauvegarder les questions générées dans la DB
3. **Évaluation des réponses** : Permettre au candidat de répondre et évaluer
4. **Questions adaptatives** : Ajuster les questions suivantes selon les réponses
5. **Intégration avec les offres** : Générer des questions alignées sur une offre spécifique

---

## 📝 Notes

- Les questions sont générées **dynamiquement** pour chaque CV
- Chaque compétence du CV reçoit au moins une question personnalisée
- Le niveau de difficulté est adapté à l'`experience_level`
- Les questions couvrent différents types : technique, pratique, comportementale

---

**✅ Le système est prêt à être utilisé !**

Pour tester, démarrez le backend et utilisez l'endpoint `/api/v1/interview-prep/generate`.

