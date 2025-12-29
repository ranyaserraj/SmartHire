# 📋 Résumé Exécutif - SmartHire

## 🎯 Objectif du Projet

**SmartHire** est une plateforme intelligente de recrutement utilisant l'IA pour automatiser et optimiser le processus d'embauche au Maroc.

---

## 🔑 Fonctionnalités Principales

| Fonctionnalité | Technologies | Complexité |
|----------------|--------------|------------|
| **Analyse de CV** | PyPDF2, spaCy, Ollama | ⭐⭐⭐ NLP + IA |
| **Matching CV-Offre** | TF-IDF, Cosine Similarity, Ollama | ⭐⭐⭐⭐ ML + IA |
| **Simulation Entretien** | Web Speech API, spaCy, Ollama | ⭐⭐⭐⭐⭐ IA Conversationnelle |
| **Lettres de Motivation** | Ollama (NLG) | ⭐⭐⭐ Génération de texte |
| **Scraping d'Offres** | BeautifulSoup, Requests, APScheduler | ⭐⭐⭐ Web Mining |
| **Interface Admin** | FastAPI, Next.js, PostgreSQL | ⭐⭐ CRUD classique |
| **Système de Favoris** | PostgreSQL, REST API | ⭐ Simple |

---

## 🧠 Technologies IA/ML Utilisées

### 1. **Text Mining**
```
PDF/DOCX → Texte brut → Nettoyage → Structuration
```
- **Outils** : PyPDF2, python-docx, regex
- **Utilité** : Extraire informations depuis documents non structurés

### 2. **Natural Language Processing (NLP)**
```
Texte → Tokenization → Lemmatization → NER → Features
```
- **Outils** : spaCy (fr_core_news_sm)
- **Utilité** : Comprendre et extraire informations sémantiques
- **Techniques** :
  - Named Entity Recognition (personnes, organisations)
  - Part-of-Speech Tagging (verbes, noms)
  - Dependency Parsing (relations entre mots)

### 3. **Machine Learning**
```
Documents → Vectorisation (TF-IDF) → Similarité Cosinus → Score
```
- **Outils** : scikit-learn
- **Algorithmes** :
  - **TF-IDF** : Pondération importance des termes
  - **Cosine Similarity** : Mesure similarité entre vecteurs
- **Utilité** : Matching quantitatif CV-Offre

### 4. **Intelligence Artificielle (LLM)**
```
Prompt + Contexte → Ollama (Llama 2) → Réponse IA
```
- **Outil** : Ollama (Llama 2 en local)
- **Usages** :
  - Analyse sémantique de CV
  - Génération de questions d'entretien
  - Évaluation de réponses
  - Génération de lettres de motivation
  - Recommandations personnalisées

### 5. **Web Scraping**
```
URL → HTTP Request → HTML → Parsing → Données structurées
```
- **Outils** : BeautifulSoup4, Requests, lxml
- **Techniques** :
  - Parsing HTML avec sélecteurs CSS
  - Pagination automatique
  - Rate limiting
  - User-Agent spoofing
- **Automatisation** : APScheduler (toutes les 6h)

### 6. **Speech Recognition**
```
Voix → Web Speech API → Texte
```
- **Outil** : Web Speech API (navigateur)
- **Utilité** : Simulation entretien vocal

---

## 🏗️ Architecture Technique

### Stack Technologique

```
┌──────────────────────────────────────────┐
│  FRONTEND - Next.js 16 + TypeScript     │
│  ├─ React 18 (Composants)               │
│  ├─ Tailwind CSS (Styling)              │
│  ├─ Shadcn/UI (Composants UI)           │
│  └─ Recharts (Graphiques)               │
└────────────┬─────────────────────────────┘
             │ REST API (JSON)
             │ JWT Authentication
┌────────────▼─────────────────────────────┐
│  BACKEND - FastAPI + Python 3.11        │
│  ├─ FastAPI (Framework)                 │
│  ├─ SQLAlchemy (ORM)                    │
│  ├─ Pydantic (Validation)               │
│  ├─ spaCy (NLP)                         │
│  ├─ scikit-learn (ML)                   │
│  ├─ Ollama (IA)                         │
│  ├─ BeautifulSoup (Scraping)            │
│  └─ APScheduler (Jobs)                  │
└────────────┬─────────────────────────────┘
             │ SQLAlchemy ORM
┌────────────▼─────────────────────────────┐
│  DATABASE - PostgreSQL 14+              │
│  ├─ Tables relationnelles                │
│  ├─ JSONB pour données semi-structurées │
│  ├─ Index pour performance               │
│  └─ Contraintes d'intégrité              │
└──────────────────────────────────────────┘
```

### Design Patterns Utilisés

#### 1. **MVC (Model-View-Controller)** adapté
```
Models (SQLAlchemy)  →  Services (Business Logic)  →  Controllers (API Endpoints)
                                                      ↓
                                                   Views (React)
```

#### 2. **Repository Pattern**
```python
# Séparation données et logique
models/user.py    # ORM Models
schemas/user.py   # DTOs (Pydantic)
services/        # Business Logic
endpoints/       # API Controllers
```

#### 3. **Dependency Injection**
```python
# FastAPI injecte automatiquement
def endpoint(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    # Utilise db et user injectés
```

#### 4. **Service Layer**
```python
# Logique métier isolée
class CVAnalyzerService:
    def analyze_cv(self, file) -> dict:
        # Logique complexe ici
        
# Controller délègue au service
@router.post("/upload")
def upload_cv(file):
    service = CVAnalyzerService()
    return service.analyze_cv(file)
```

---

## 📂 Fichiers Clés

### Backend - Fichiers Importants

| Fichier | Rôle | Importance |
|---------|------|------------|
| `app/main.py` | Point d'entrée, configuration | ⭐⭐⭐⭐⭐ |
| `app/database.py` | Config PostgreSQL + SQLAlchemy | ⭐⭐⭐⭐⭐ |
| `app/core/security.py` | JWT, hashing bcrypt | ⭐⭐⭐⭐ |
| `app/core/deps.py` | Dependencies (auth, DB) | ⭐⭐⭐⭐ |
| `app/services/cv_analyzer.py` | Analyse CV (NLP + IA) | ⭐⭐⭐⭐⭐ |
| `app/services/matching_service.py` | Matching (ML + IA) | ⭐⭐⭐⭐⭐ |
| `app/services/interview_evaluator.py` | Entretiens (IA) | ⭐⭐⭐⭐⭐ |
| `app/services/cover_letter_generator.py` | Lettres (NLG) | ⭐⭐⭐⭐ |
| `app/services/scrapers/` | Web scraping | ⭐⭐⭐ |
| `app/api/v1/router.py` | Agrégateur routes | ⭐⭐⭐⭐ |
| `app/api/v1/endpoints/auth.py` | Auth endpoints | ⭐⭐⭐⭐ |
| `app/api/v1/endpoints/cvs.py` | CRUD CVs | ⭐⭐⭐⭐ |
| `app/api/v1/endpoints/matching.py` | Matching API | ⭐⭐⭐⭐ |
| `app/api/v1/endpoints/interview_simulation.py` | Entretiens API | ⭐⭐⭐⭐ |
| `app/api/v1/endpoints/admin.py` | Admin API | ⭐⭐⭐ |
| `app/models/*.py` | ORM models | ⭐⭐⭐⭐ |
| `app/schemas/*.py` | Pydantic schemas | ⭐⭐⭐ |

### Frontend - Fichiers Importants

| Fichier | Rôle | Importance |
|---------|------|------------|
| `app/layout.tsx` | Root layout | ⭐⭐⭐⭐ |
| `app/dashboard/page.tsx` | Dashboard candidat | ⭐⭐⭐⭐ |
| `app/admin/page.tsx` | Dashboard admin | ⭐⭐⭐⭐ |
| `app/dashboard/interview-simulation/page.tsx` | Entretien IA | ⭐⭐⭐⭐⭐ |
| `app/dashboard/cover-letter/page.tsx` | Lettres motivation | ⭐⭐⭐ |
| `components/layouts/DashboardLayout.tsx` | Layout global | ⭐⭐⭐⭐ |
| `components/dashboard/job-search-tabs.tsx` | Recherche offres | ⭐⭐⭐ |
| `contexts/AuthContext.tsx` | Gestion auth | ⭐⭐⭐⭐ |
| `hooks/useSpeechSynthesis.ts` | TTS | ⭐⭐⭐ |
| `lib/config.ts` | Configuration API | ⭐⭐⭐⭐ |

---

## 🔄 Communication Frontend ↔ Backend

### Protocole : REST API

```
1. AUTHENTICATION
   Frontend → POST /api/v1/auth/login {email, password}
   Backend  → JWT token + user info
   Frontend → Store token in localStorage
   
2. AUTHENTICATED REQUESTS
   Frontend → GET /api/v1/cvs
            Header: Authorization: Bearer <token>
   Backend  → Decode JWT → Get user → Execute logic
   Backend  → JSON response
   Frontend → Display data

3. FILE UPLOAD
   Frontend → POST /api/v1/cvs/upload
            Content-Type: multipart/form-data
   Backend  → Save file → Analyze → Store in DB
   Backend  → JSON response {cv_id, analysis}
   Frontend → Display results
```

### Format des Données

```typescript
// Request
POST /api/v1/matching/match-cv-to-offer
{
  "cv_id": 123,
  "offer_id": 456
}

// Response
{
  "status": "success",
  "data": {
    "overall_score": 85.5,
    "matched_skills": ["Python", "React", "SQL"],
    "missing_skills": ["Docker", "AWS"],
    "recommendations": "Excellent match..."
  }
}
```

---

## 📊 Base de Données

### Tables Principales

```sql
users                  -- Utilisateurs (candidats + admins)
  ├─ cvs              -- CVs uploadés
  ├─ matching_history  -- Historique matchings
  ├─ interview_history -- Historique entretiens
  └─ favorites         -- Offres favorites

scraped_offers         -- Offres scrapées
  ├─ favorites         -- Relation many-to-many avec users
  ├─ matching_history  -- Utilisé dans matchings
  └─ interview_history -- Contexte entretiens

interview_answers      -- Réponses individuelles entretiens
```

### Relations

```
users 1:N cvs
users 1:N matching_history
users 1:N interview_history
users N:M scraped_offers (via favorites)
cvs 1:N matching_history
scraped_offers 1:N matching_history
interview_history 1:N interview_answers
```

---

## 🚀 Flux Applicatifs Principaux

### 1. Upload et Analyse de CV

```
User Upload → Frontend → Backend API → Save File
                                    → PyPDF2 Extract
                                    → spaCy NLP
                                    → Ollama AI
                                    → Save to DB
                       ← Response ← Return Analysis
Frontend Display
```

### 2. Matching CV-Offre

```
User Click Match → Frontend → Backend API → Get CV from DB
                                          → Get All Offers
                                          → For Each Offer:
                                              • TF-IDF Vectorization
                                              • Cosine Similarity
                                              • Skills Matching
                                              • Weighted Score
                                          → Sort by Score
                                          → Save History
                           ← Response   ← Top N Matches
Frontend Display Results
```

### 3. Simulation Entretien

```
Start → Backend Generate Questions (Ollama AI)
     → Frontend Display Question 1
     → User Speaks → Web Speech API → Text
     → Backend Evaluate (spaCy + Ollama)
     → Frontend Show Feedback
     → Repeat for 5 questions
     → Backend Calculate Global Score
     → Backend Generate Summary (Ollama)
     → Save to interview_history
     → Frontend Display Final Results
```

### 4. Scraping Automatique

```
APScheduler (Every 6h)
  → For Each Scraper:
      → HTTP Request to Job Site
      → BeautifulSoup Parse HTML
      → Extract Structured Data
      → Check Duplicates
      → Save to scraped_offers
  → Log Results
```

---

## 📈 Métriques et Performance

### Complexité Algorithmique

| Opération | Complexité | Optimisation |
|-----------|------------|--------------|
| Analyse CV | O(n) | n = longueur texte |
| Matching 1 CV | O(m*k) | m = nb offres, k = longueur texte |
| TF-IDF | O(n*m) | Vectorisation |
| Cosine Similarity | O(k) | k = dimensions vecteur |
| Scraping | O(p*n) | p = pages, n = offres/page |

### Temps de Réponse Typiques

- Upload CV : 2-5 secondes
- Matching : 5-10 secondes
- Génération questions : 3-5 secondes
- Évaluation réponse : 2-4 secondes
- Génération lettre : 10-15 secondes
- Scraping : 30-60 secondes/site

---

## 🔐 Sécurité

### Authentification & Autorisation

```python
JWT Token → Decode → Get User → Check Role → Allow/Deny
```

- **JWT** : JSON Web Tokens (expiration 24h)
- **Bcrypt** : Hashing mots de passe (salt rounds: 12)
- **RBAC** : Role-Based Access Control (admin/candidat)
- **CORS** : Configured pour localhost:3000

### Validation des Données

```python
# Automatique avec Pydantic
class UserCreate(BaseModel):
    email: EmailStr           # Valide format email
    password: str             # Requis
    nom: str = Field(min_length=1)  # Non vide
```

---

## 🎯 Avantages de l'Architecture

### 1. **Séparation des Responsabilités**
- Frontend : UI/UX uniquement
- Backend : Logique métier + données
- Database : Persistance

### 2. **Modularité**
- Services indépendants
- Facile à tester
- Facile à maintenir

### 3. **Scalabilité**
- Backend stateless (JWT)
- Peut être déployé sur plusieurs serveurs
- Database séparée

### 4. **Maintenabilité**
- Code organisé par feature
- Type hints Python
- TypeScript frontend
- Documentation inline

---

## 📚 Ressources et Documentation

- [TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md) - Documentation technique complète
- [ADMIN_INTERFACE.md](ADMIN_INTERFACE.md) - Interface administrateur
- [ADMIN_LOGIN.md](ADMIN_LOGIN.md) - Guide connexion admin
- [COVER_LETTER_FEATURE.md](COVER_LETTER_FEATURE.md) - Lettres de motivation
- [FAVORITES_FEATURE.md](FAVORITES_FEATURE.md) - Système de favoris

---

## 🎓 Compétences Démontrées

### IA/ML
✅ Natural Language Processing (spaCy)  
✅ Machine Learning (TF-IDF, Cosine Similarity)  
✅ Large Language Models (Ollama/Llama2)  
✅ Text Mining & Information Extraction  
✅ Conversational AI  
✅ Natural Language Generation  

### Data Engineering
✅ Web Scraping (BeautifulSoup)  
✅ Data Cleaning & Normalization  
✅ ETL Pipelines  
✅ Background Jobs (APScheduler)  

### Backend
✅ REST API (FastAPI)  
✅ ORM (SQLAlchemy)  
✅ Authentication (JWT)  
✅ Design Patterns  
✅ Database Design  

### Frontend
✅ React/Next.js  
✅ TypeScript  
✅ State Management  
✅ API Integration  
✅ Responsive Design  

---

## 🚀 Évolutions Futures

### Court Terme
- [ ] Cache Redis pour performances
- [ ] Tests unitaires et intégration
- [ ] CI/CD Pipeline
- [ ] Monitoring (Prometheus)

### Moyen Terme
- [ ] Modèles ML custom (fine-tuning)
- [ ] OCR pour images de CV
- [ ] Chatbot assistance candidats
- [ ] Analytics avancés

### Long Terme
- [ ] Mobile App (React Native)
- [ ] Microservices architecture
- [ ] GraphQL API
- [ ] Real-time notifications (WebSocket)

---

## 📞 Contact

Pour toute question sur l'architecture ou l'implémentation, référez-vous à la documentation technique ou contactez l'équipe de développement.

