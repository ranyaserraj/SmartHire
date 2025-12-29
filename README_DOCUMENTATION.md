# 📚 SmartHire - Documentation Complète

## 🎯 Vue d'Ensemble

**SmartHire** est une plateforme intelligente de recrutement qui utilise l'Intelligence Artificielle pour automatiser et optimiser le processus d'embauche. L'application combine des technologies avancées de **NLP**, **Machine Learning**, **Web Scraping** et **IA Conversationnelle** pour offrir une expérience complète aux candidats et recruteurs.

---

## 📖 Documentation Disponible

### 📘 Documentation Technique
**[TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md)** - Documentation technique complète (150+ pages)

#### Contenu :
- ✅ **Architecture Globale** : Diagrammes et explications détaillées
- ✅ **Intelligence Artificielle & NLP** : Implémentations complètes
  - Analyse de CV (Text Mining + NLP)
  - Matching CV-Offre (TF-IDF + Cosine Similarity)
  - Simulation d'Entretien (Conversational AI)
  - Génération de Lettres (NLG)
- ✅ **Web Scraping** : Techniques et automatisation
- ✅ **Backend FastAPI** : Design patterns, structure, communication
- ✅ **Base de Données** : Schémas, relations, optimisations
- ✅ **Flux de Données** : Diagrammes de séquence détaillés
- ✅ **Concepts Avancés** : NLP, ML, Information Retrieval

**👉 Commencez ici pour une compréhension approfondie du système**

---

### 📙 Résumé Exécutif
**[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Vue d'ensemble rapide

#### Contenu :
- 🎯 Objectifs et fonctionnalités principales
- 🧠 Technologies IA/ML utilisées avec explications
- 🏗️ Architecture technique (Stack complet)
- 📂 Fichiers clés et leur importance
- 🔄 Communication Frontend ↔ Backend
- 📊 Métriques de performance
- 🎓 Compétences démontrées
- 🚀 Roadmap future

**👉 Parfait pour une vue d'ensemble rapide (15 min de lecture)**

---

### 📗 Dépendances Expliquées
**[DEPENDENCIES_EXPLAINED.md](DEPENDENCIES_EXPLAINED.md)** - Guide des technologies

#### Contenu :
- 📦 **50+ dépendances** expliquées en détail
- 🤔 **Pourquoi** chaque technologie a été choisie
- 💡 **Comment** elle est utilisée dans le projet
- 📝 **Exemples de code** pour chaque bibliothèque
- 🔄 **Alternatives** possibles et comparaisons
- 📥 **Instructions d'installation**

**Couverture complète :**
- Backend : FastAPI, SQLAlchemy, spaCy, Ollama, BeautifulSoup...
- Frontend : Next.js, React, Tailwind, Recharts...
- Database : PostgreSQL
- AI/ML : Ollama, spaCy, scikit-learn

**👉 Référence complète pour comprendre chaque choix technologique**

---

## 🎓 Documentation par Fonctionnalité

### 🤖 Interface Administrateur
- **[ADMIN_INTERFACE.md](ADMIN_INTERFACE.md)** - Documentation complète admin
- **[ADMIN_LOGIN.md](ADMIN_LOGIN.md)** - Guide de connexion admin
- **[ADMIN_CREATE_USER.md](ADMIN_CREATE_USER.md)** - Création d'utilisateurs
- **[QUICK_START_ADMIN.md](QUICK_START_ADMIN.md)** - Démarrage rapide (3 étapes)

### 📝 Lettres de Motivation
- **[COVER_LETTER_FEATURE.md](COVER_LETTER_FEATURE.md)** - Fonctionnalité complète
- **[COVER_LETTER_FIX.md](COVER_LETTER_FIX.md)** - Corrections et améliorations

### ⭐ Système de Favoris
- **[FAVORITES_FEATURE.md](FAVORITES_FEATURE.md)** - Documentation favoris
- **[FAVORITES_SYSTEM_UPDATE.md](FAVORITES_SYSTEM_UPDATE.md)** - Mises à jour
- **[FAVORITES_AUTH_FIX.md](FAVORITES_AUTH_FIX.md)** - Corrections auth

---

## 🗂️ Structure du Projet

### Backend (Python/FastAPI)
```
backend/
├── app/
│   ├── main.py                 # 🚀 Point d'entrée
│   ├── database.py             # 💾 Config SQLAlchemy
│   ├── models/                 # 📊 ORM Models
│   ├── schemas/                # 📝 Pydantic Schemas
│   ├── api/v1/endpoints/       # 🎯 API Endpoints
│   ├── services/               # 🧠 Business Logic
│   │   ├── cv_analyzer.py      # 📄 Analyse CV (NLP)
│   │   ├── matching_service.py # 🔗 Matching (ML)
│   │   ├── interview_evaluator.py  # 🎤 Entretiens (AI)
│   │   └── scrapers/           # 🕷️ Web Scraping
│   └── core/                   # 🔧 Utilitaires
└── migrations/                 # 📋 SQL Scripts
```

### Frontend (TypeScript/Next.js)
```
app/
├── dashboard/                  # 👤 Interface Candidat
│   ├── cvs/                   # 📄 Gestion CVs
│   ├── matching/              # 🔗 Matching
│   ├── interview-simulation/  # 🎤 Entretiens IA
│   ├── cover-letter/          # 📝 Lettres motivation
│   ├── favorites/             # ⭐ Favoris
│   └── history/               # 📊 Historique
├── admin/                      # 👨‍💼 Interface Admin
│   ├── users/                 # 👥 Gestion utilisateurs
│   ├── activity/              # 📈 Monitoring
│   └── settings/              # ⚙️ Configuration
└── auth/                       # 🔐 Authentification
```

---

## 🧠 Technologies Principales

### Intelligence Artificielle
| Technologie | Utilisation | Fichier Clé |
|-------------|-------------|-------------|
| **Ollama (Llama2)** | IA locale pour analyse et génération | `services/interview_evaluator.py` |
| **spaCy** | NLP (NER, POS, Lemmatization) | `services/cv_analyzer.py` |
| **scikit-learn** | ML (TF-IDF, Cosine Similarity) | `services/matching_service.py` |

### Backend
| Technologie | Utilisation | Fichier Clé |
|-------------|-------------|-------------|
| **FastAPI** | Framework web moderne | `app/main.py` |
| **SQLAlchemy** | ORM PostgreSQL | `app/database.py` |
| **BeautifulSoup** | Web scraping | `services/scrapers/` |
| **APScheduler** | Jobs automatiques | `services/background_scraper.py` |

### Frontend
| Technologie | Utilisation | Fichier Clé |
|-------------|-------------|-------------|
| **Next.js 16** | Framework React SSR | `app/layout.tsx` |
| **Tailwind CSS** | Styling utility-first | `app/globals.css` |
| **Recharts** | Visualisations | `app/admin/page.tsx` |
| **Web Speech API** | Reconnaissance vocale | `hooks/useSpeechSynthesis.ts` |

---

## 🚀 Quick Start

### 1. Installation des Dépendances

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download fr_core_news_sm

# Frontend
cd ..
npm install

# Ollama
# Télécharger depuis https://ollama.ai
ollama pull llama2
```

### 2. Configuration Base de Données

```bash
# PostgreSQL
createdb smarthire_db

# Variables d'environnement
cp backend/.env.example backend/.env
# Éditer DATABASE_URL dans .env
```

### 3. Démarrage

```bash
# Backend (terminal 1)
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (terminal 2)
npm run dev

# Ollama (terminal 3)
ollama serve
```

### 4. Accès

- **Frontend** : http://localhost:3000
- **Backend API** : http://localhost:8000
- **API Docs** : http://localhost:8000/docs
- **Admin Panel** : http://localhost:3000/admin
  - Email: `admin@smarthire.com`
  - Password: `Admin@2025`

---

## 📊 Fonctionnalités Implémentées

### ✅ Pour les Candidats
- [x] Upload et analyse automatique de CV (PyPDF2 + spaCy + Ollama)
- [x] Matching intelligent avec offres d'emploi (TF-IDF + ML)
- [x] Simulation d'entretien avec IA (Ollama + Web Speech API)
- [x] Génération de lettres de motivation (3 styles avec Ollama)
- [x] Système de favoris pour offres
- [x] Historique complet des activités
- [x] Dashboard avec statistiques

### ✅ Pour les Administrateurs
- [x] Dashboard avec analytics (Recharts)
- [x] Gestion complète des utilisateurs (CRUD)
- [x] Création de comptes (admin/candidat)
- [x] Monitoring d'activité en temps réel
- [x] Activation/désactivation de comptes
- [x] Statistiques globales du système

### ✅ Automatisation
- [x] Scraping automatique d'offres (toutes les 6h)
- [x] Background jobs avec APScheduler
- [x] Initialisation automatique du compte admin
- [x] Mise à jour automatique des statistiques

---

## 🎯 Concepts Techniques Avancés

### Natural Language Processing (NLP)
- **Tokenization** : Découpage du texte en mots
- **Lemmatization** : Forme canonique des mots
- **Named Entity Recognition** : Extraction d'entités (noms, entreprises)
- **Part-of-Speech Tagging** : Identification grammaticale
- **Dependency Parsing** : Relations syntaxiques

### Machine Learning
- **TF-IDF** : Pondération terme-document
- **Cosine Similarity** : Mesure de similarité vectorielle
- **Feature Engineering** : Extraction de features pertinentes
- **Multi-criteria Scoring** : Algorithme de scoring pondéré

### Intelligence Artificielle
- **Large Language Model** : Ollama (Llama2) pour compréhension contextuelle
- **Prompt Engineering** : Optimisation des prompts pour meilleurs résultats
- **Context Management** : Gestion de sessions conversationnelles
- **Natural Language Generation** : Génération de texte cohérent

### Web Mining
- **HTML Parsing** : BeautifulSoup pour extraction de données
- **CSS Selectors** : Ciblage précis d'éléments HTML
- **Pagination Automation** : Navigation automatique multi-pages
- **Rate Limiting** : Respect des serveurs cibles
- **Data Deduplication** : Élimination des doublons

---

## 🔐 Sécurité

### Authentication & Authorization
- **JWT** : JSON Web Tokens pour auth stateless
- **Bcrypt** : Hashing sécurisé des mots de passe
- **RBAC** : Role-Based Access Control (admin/candidat)
- **Middleware** : Protection des routes sensibles

### Validation
- **Pydantic** : Validation automatique des données backend
- **Zod** : Validation des formulaires frontend
- **SQL Injection** : Protection via ORM (SQLAlchemy)
- **XSS** : Sanitization automatique par React

---

## 📈 Performance

### Optimisations Backend
- **Async/Await** : FastAPI natif asynchrone
- **Connection Pooling** : SQLAlchemy pool
- **Index Database** : Colonnes fréquemment requêtées
- **Pagination** : Limite les requêtes volumineuses

### Optimisations Frontend
- **SSR** : Server-Side Rendering avec Next.js
- **Code Splitting** : Chargement lazy des composants
- **Image Optimization** : Next.js Image component
- **Caching** : React Query (futur)

---

## 🧪 Tests (À Implémenter)

### Backend
```python
# Unit tests (pytest)
def test_cv_analysis():
    analyzer = CVAnalyzerService()
    result = analyzer.analyze_cv("test.pdf")
    assert "skills" in result

# Integration tests
def test_matching_endpoint():
    response = client.post("/api/v1/matching/match-cv-to-offer")
    assert response.status_code == 200
```

### Frontend
```typescript
// Component tests (Jest + React Testing Library)
test('renders dashboard', () => {
  render(<Dashboard />)
  expect(screen.getByText('Dashboard')).toBeInTheDocument()
})

// E2E tests (Playwright)
test('user can upload CV', async ({ page }) => {
  await page.goto('/dashboard/cvs')
  await page.click('button:has-text("Upload CV")')
  // ...
})
```

---

## 🚀 Déploiement (Production)

### Backend
```bash
# Docker
docker build -t smarthire-backend .
docker run -p 8000:8000 smarthire-backend

# Ou direct
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend
```bash
# Build
npm run build

# Deploy to Vercel
vercel --prod
```

### Database
```bash
# Backup
pg_dump smarthire_db > backup.sql

# Restore
psql smarthire_db < backup.sql
```

---

## 📞 Support & Contribution

### Documentation Additionnelle
- **API Documentation** : http://localhost:8000/docs (Swagger UI)
- **Code Comments** : Docstrings Python + JSDoc TypeScript
- **Type Hints** : Types complets pour autocomplétion IDE

### Contribution
1. Fork le projet
2. Créer une branche (`git checkout -b feature/amazing-feature`)
3. Commit (`git commit -m 'Add amazing feature'`)
4. Push (`git push origin feature/amazing-feature`)
5. Ouvrir une Pull Request

---

## 📝 Licence

Ce projet est développé dans un cadre académique/portfolio.

---

## 🎓 Auteur

Développé pour démontrer l'utilisation pratique de :
- Intelligence Artificielle et NLP
- Machine Learning et Data Mining
- Web Scraping et automatisation
- Architecture moderne (FastAPI + Next.js)
- Design Patterns et Best Practices

---

## 📚 Liens Rapides

| Documentation | Description | Lecteurs |
|---------------|-------------|----------|
| [TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md) | Documentation technique complète | Développeurs |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Résumé exécutif | Managers, Recruteurs |
| [DEPENDENCIES_EXPLAINED.md](DEPENDENCIES_EXPLAINED.md) | Guide des technologies | Développeurs, Étudiants |
| [ADMIN_INTERFACE.md](ADMIN_INTERFACE.md) | Interface admin | Administrateurs |
| [QUICK_START_ADMIN.md](QUICK_START_ADMIN.md) | Démarrage rapide | Tous |

---

**Dernière mise à jour** : Décembre 2025  
**Version** : 1.0.0  
**Technologies** : FastAPI 0.104 • Next.js 16 • PostgreSQL 14 • Python 3.11 • TypeScript 5

