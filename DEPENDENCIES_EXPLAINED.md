# 📦 Dépendances et Technologies - Explications Détaillées

## 🐍 Backend (Python/FastAPI)

### Framework Web

#### **fastapi==0.104.1**
- **Utilité** : Framework web moderne, rapide, basé sur des standards (OpenAPI)
- **Pourquoi** : 
  - Performance élevée (comparable à NodeJS, Go)
  - Validation automatique avec Pydantic
  - Documentation API automatique (Swagger)
  - Support natif async/await
  - Type hints Python natifs
- **Alternative** : Django REST Framework (plus lourd), Flask (moins de features)

#### **uvicorn==0.24.0**
- **Utilité** : Serveur ASGI ultra-rapide pour FastAPI
- **Pourquoi** :
  - Implémentation ASGI (Asynchronous Server Gateway Interface)
  - Supporte WebSocket et HTTP/2
  - Auto-reload en développement
  - Production-ready
- **Comment** : `uvicorn app.main:app --reload`

#### **pydantic==2.5.0**
- **Utilité** : Validation de données et sérialisation
- **Pourquoi** :
  - Validation automatique des inputs API
  - Conversion automatique de types
  - Génération de schémas JSON automatique
  - Messages d'erreur clairs
- **Exemple** :
```python
class UserCreate(BaseModel):
    email: EmailStr  # Valide automatiquement le format email
    age: int = Field(ge=18)  # age >= 18
```

---

### Base de Données

#### **sqlalchemy==2.0.23**
- **Utilité** : ORM (Object-Relational Mapping) pour PostgreSQL
- **Pourquoi** :
  - Abstraction de la base de données
  - Protection contre SQL injection
  - Migration de schéma facilitée
  - Requêtes Python au lieu de SQL brut
- **Exemple** :
```python
# Au lieu de : SELECT * FROM users WHERE email = ?
user = db.query(User).filter(User.email == email).first()
```

#### **psycopg2-binary==2.9.9**
- **Utilité** : Driver/adaptateur PostgreSQL pour Python
- **Pourquoi** :
  - Connexion native à PostgreSQL
  - Performances optimales
  - Support complet des types PostgreSQL
- **Alternative** : asyncpg (pour async)

#### **alembic==1.12.1**
- **Utilité** : Gestion de migrations de base de données
- **Pourquoi** :
  - Versionning du schéma DB
  - Migrations up/down réversibles
  - Intégration avec SQLAlchemy
- **Note** : Dans le projet, on a préféré des scripts SQL manuels pour plus de contrôle

---

### Intelligence Artificielle & NLP

#### **ollama==0.1.0**
- **Utilité** : Interface Python pour Ollama (LLM local)
- **Pourquoi** :
  - IA en local (pas besoin d'API externe)
  - Gratuit et privé
  - Modèles open-source (Llama2, Mistral)
  - Pas de limite d'utilisation
- **Usages** :
  - Analyse sémantique de CV
  - Génération de questions d'entretien
  - Évaluation de réponses
  - Génération de lettres de motivation
- **Alternative** : OpenAI API (payant), Hugging Face (plus complexe)

#### **spacy==3.7.2**
- **Utilité** : Bibliothèque NLP industrielle
- **Pourquoi** :
  - Rapide et efficace
  - Modèles pré-entraînés pour le français
  - Named Entity Recognition (NER)
  - Part-of-Speech tagging
  - Dependency parsing
- **Techniques utilisées** :
  - Tokenization : Découpage en mots
  - Lemmatization : Forme canonique
  - NER : Extraction d'entités (noms, organisations)
  - Similarity : Word embeddings
- **Alternative** : NLTK (plus académique), Hugging Face Transformers (plus lourd)

#### **fr-core-news-sm**
- **Utilité** : Modèle français pour spaCy
- **Pourquoi** :
  - Optimisé pour le français
  - Comprend la grammaire française
  - Reconnaît les entités françaises
- **Installation** : `python -m spacy download fr_core_news_sm`

#### **scikit-learn==1.3.2**
- **Utilité** : Bibliothèque Machine Learning
- **Pourquoi** :
  - TF-IDF Vectorization
  - Cosine Similarity
  - Feature engineering
  - Algorithmes ML classiques
- **Techniques utilisées** :
```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# TF-IDF : Term Frequency - Inverse Document Frequency
# Mesure l'importance d'un mot dans un document
vectorizer = TfidfVectorizer()
vectors = vectorizer.fit_transform([cv_text, offer_text])

# Cosine Similarity : Mesure l'angle entre deux vecteurs
# Plus l'angle est petit, plus les documents sont similaires
similarity = cosine_similarity(vectors[0], vectors[1])
```

---

### Traitement de Documents

#### **pdfplumber==0.11.0+**
- **Utilité** : Extraction de texte depuis PDF avec coordonnées spatiales
- **Pourquoi** :
  - Extraction avec positions (x, y) pour gérer les colonnes et tableaux
  - Plus robuste que PyPDF2 pour les CV complexes
  - Préserve la structure spatiale du document
  - Support des mises en page multi-colonnes
- **Avantages sur PyPDF2** :
  - Tri spatial des blocs de texte (haut→bas, gauche→droite)
  - Gestion des CV en colonnes
  - Extraction de tableaux structurés
- **Exemple** :
```python
import pdfplumber

with open('cv.pdf', 'rb') as file:
    pdf = pdfplumber.open(file)
    for page in pdf.pages:
        # Extraction avec coordonnées
        words = page.extract_words(x_tolerance=3, y_tolerance=3)
        # Regrouper par lignes et trier spatialement
        for word in words:
            print(f"Position: ({word['x0']}, {word['top']}), Texte: {word['text']}")
```

#### **pytesseract==0.3.10+**
- **Utilité** : OCR (Optical Character Recognition) pour PDF scannés
- **Pourquoi** :
  - Fallback automatique si pdfplumber ne trouve pas de texte
  - Extraction depuis PDF scannés (images)
  - Support multi-langues (fra+eng)
- **Dépendance externe** : Tesseract OCR (binaire système)
- **Installation** :
  - Windows : https://github.com/UB-Mannheim/tesseract/wiki
  - Linux : `sudo apt install tesseract-ocr tesseract-ocr-fra`
  - Mac : `brew install tesseract tesseract-lang`
- **Exemple** :
```python
import pytesseract
from pdf2image import convert_from_path

# Convertir PDF en images
images = convert_from_path('cv_scanne.pdf')

# OCR sur chaque page
for image in images:
    text = pytesseract.image_to_string(image, lang='fra+eng')
    print(text)
```

#### **pdf2image==1.16.3+**
- **Utilité** : Conversion PDF → Images pour OCR
- **Pourquoi** :
  - Nécessaire pour pytesseract (OCR sur images)
  - Utilisé quand pdfplumber ne trouve pas de texte (PDF scanné)
- **Dépendance externe** : Poppler (binaire système)
- **Installation** :
  - Windows : https://github.com/oschwartz10612/poppler-windows/releases/
  - Linux : `sudo apt install poppler-utils`
  - Mac : `brew install poppler`
- **Exemple** :
```python
from pdf2image import convert_from_path

# Convertir PDF en images (une par page)
images = convert_from_path('document.pdf', dpi=300)

for i, image in enumerate(images):
    image.save(f'page_{i}.png', 'PNG')
```

#### **Pillow (PIL)==10.0.0+**
- **Utilité** : Traitement d'images
- **Pourquoi** :
  - Nécessaire pour pytesseract (OCR)
  - Manipulation d'images extraites des PDF
  - Redimensionnement, rotation, filtres
- **Exemple** :
```python
from PIL import Image
import pytesseract

image = Image.open('cv_scan.jpg')
text = pytesseract.image_to_string(image, lang='fra')
```

#### **rapidfuzz==3.5.0+**
- **Utilité** : Fuzzy string matching (similarité de chaînes)
- **Pourquoi** :
  - Détection de sections CV avec typos ("Compétance" → "Compétences")
  - Gestion des variations ("Skills" / "Compétences" / "Expertise")
  - Matching de compétences avec variations orthographiques
  - Beaucoup plus rapide que fuzzywuzzy
- **Algorithmes** : Levenshtein distance, ratio, partial_ratio
- **Exemple** :
```python
from rapidfuzz import fuzz

# Matching de sections
section_keywords = ['compétences', 'skills', 'expertise']
line_clean = 'Compétance'  # Typo

for keyword in section_keywords:
    score = fuzz.partial_ratio(keyword, line_clean)
    print(f"{keyword}: {score}%")
    # "compétences": 91% → MATCH !
```

#### **python-docx==1.1.0**
- **Utilité** : Lecture/écriture de fichiers Word (.docx)
- **Pourquoi** :
  - Extraction de texte depuis DOCX
  - Support des styles et formatage
- **Exemple** :
```python
from docx import Document

doc = Document('cv.docx')
text = "\n".join([para.text for para in doc.paragraphs])
```

#### **python-multipart==0.0.6**
- **Utilité** : Parsing de requêtes multipart/form-data
- **Pourquoi** :
  - Nécessaire pour upload de fichiers dans FastAPI
  - Gère les fichiers binaires + données texte
- **Exemple** :
```python
@router.post("/upload")
async def upload_cv(file: UploadFile = File(...)):
    # python-multipart parse automatiquement
    content = await file.read()
```

---

### Web Scraping

#### **beautifulsoup4==4.12.2**
- **Utilité** : Parsing et navigation dans HTML/XML
- **Pourquoi** :
  - API intuitive
  - Sélecteurs CSS et XPath
  - Gestion robuste de HTML mal formé
  - Extraction facile de données
- **Exemple** :
```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(html_content, 'lxml')

# Sélecteurs CSS
jobs = soup.select('div.job-listing')

# Navigation
for job in jobs:
    title = job.select_one('h3.title').text
    company = job.select_one('span.company').text
```

#### **lxml==4.9.3**
- **Utilité** : Parser XML/HTML ultra-rapide
- **Pourquoi** :
  - Beaucoup plus rapide que html.parser
  - Supporte XPath
  - Utilisé comme backend par BeautifulSoup
- **Note** : BeautifulSoup(html, 'lxml') utilise lxml automatiquement

#### **requests==2.31.0**
- **Utilité** : Requêtes HTTP simplifiées
- **Pourquoi** :
  - API simple et élégante
  - Gestion automatique des cookies/sessions
  - Support de tous les verbes HTTP
  - Timeouts et retries
- **Exemple** :
```python
import requests

headers = {'User-Agent': 'Mozilla/5.0...'}
response = requests.get(url, headers=headers, timeout=10)

if response.status_code == 200:
    data = response.json()  # ou .text pour HTML
```

#### **selenium==4.15.2**
- **Utilité** : Automatisation de navigateur
- **Pourquoi** :
  - Scraping de sites avec JavaScript
  - Interaction avec éléments dynamiques
  - Gestion de SPA (Single Page Applications)
- **Note** : Pas utilisé actuellement, mais disponible pour sites complexes
- **Alternative** : Playwright (plus moderne)

---

### Jobs Planifiés

#### **apscheduler==3.10.4**
- **Utilité** : Planification de tâches récurrentes
- **Pourquoi** :
  - Scraping automatique toutes les 6h
  - Jobs en arrière-plan
  - Plusieurs types de déclencheurs (interval, cron, date)
  - Persistance des jobs
- **Exemple** :
```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(
    func=scrape_jobs,
    trigger="interval",
    hours=6,
    id="auto_scrape"
)
scheduler.start()
```

#### **celery==5.3.4** (Optionnel)
- **Utilité** : Queue de tâches asynchrones distribuées
- **Pourquoi** :
  - Tasks lourds en background
  - Distribution sur plusieurs workers
  - Retry automatique
- **Note** : Pas encore implémenté, mais prévu pour scalabilité
- **Alternative** : RQ (Redis Queue, plus simple)

---

### Sécurité

#### **python-jose[cryptography]==3.3.0**
- **Utilité** : Création et validation de JWT (JSON Web Tokens)
- **Pourquoi** :
  - Authentication stateless
  - Tokens sécurisés
  - Expiration automatique
  - Standard industriel
- **Exemple** :
```python
from jose import jwt

# Créer un token
token = jwt.encode(
    {"sub": user.email, "exp": expiration},
    SECRET_KEY,
    algorithm="HS256"
)

# Vérifier un token
payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
```

#### **passlib[bcrypt]==1.7.4**
- **Utilité** : Hashing de mots de passe
- **Pourquoi** :
  - Bcrypt est lent par design (résiste aux brute force)
  - Salt automatique
  - Ajustable (cost factor)
  - Reconnu comme très sécurisé
- **Exemple** :
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hasher
hashed = pwd_context.hash("password123")

# Vérifier
is_valid = pwd_context.verify("password123", hashed)
```

#### **python-dotenv==1.0.0**
- **Utilité** : Chargement de variables d'environnement depuis .env
- **Pourquoi** :
  - Sécurité : secrets hors du code
  - Configuration par environnement (dev/prod)
  - Standard 12-factor app
- **Exemple** :
```python
# .env
DATABASE_URL=postgresql://user:pass@localhost/db
SECRET_KEY=supersecretkey

# Python
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
```

---

### Utilitaires

#### **python-magic==0.4.27** (Optionnel)
- **Utilité** : Détection de type MIME
- **Pourquoi** : Vérifier réellement le type de fichier uploadé
- **Alternative** : Vérifier juste l'extension (moins sûr)

#### **Pillow==10.1.0** (Futur)
- **Utilité** : Traitement d'images
- **Pourquoi** : OCR sur images de CV, redimensionnement photos

---

## ⚛️ Frontend (TypeScript/Next.js)

### Framework Core

#### **next==16.0.0**
- **Utilité** : Framework React avec SSR/SSG
- **Pourquoi** :
  - App Router (routing file-based)
  - Server Components
  - API Routes
  - Optimisations automatiques (images, fonts)
  - SEO-friendly
- **Alternative** : Create React App (obsolète), Vite (pas de SSR natif)

#### **react==18.3.0**
- **Utilité** : Bibliothèque UI
- **Pourquoi** :
  - Component-based
  - Virtual DOM pour performance
  - Hooks pour state management
  - Écosystème riche
- **Alternative** : Vue, Angular (plus opiniated)

#### **typescript==5.3.0**
- **Utilité** : Superset de JavaScript avec types statiques
- **Pourquoi** :
  - Catch erreurs à la compilation
  - Autocomplétion IDE
  - Code plus maintenable
  - Refactoring sûr
- **Exemple** :
```typescript
interface User {
  id: number
  email: string
  role: 'admin' | 'candidat'
}

function getUser(): User {
  // TypeScript vérifie le type de retour
}
```

---

### UI & Styling

#### **tailwindcss==3.4.1**
- **Utilité** : Framework CSS utility-first
- **Pourquoi** :
  - Rapide à développer
  - Responsive built-in
  - Taille finale optimisée (purge)
  - Customizable
- **Exemple** :
```tsx
<div className="flex items-center justify-between p-4 bg-blue-500 hover:bg-blue-600 rounded-lg">
  {/* Au lieu de créer une classe CSS custom */}
</div>
```

#### **@radix-ui/react-*** 
- **Utilité** : Composants UI accessibles headless
- **Pourquoi** :
  - Accessibilité WAI-ARIA
  - Unstyled (on style avec Tailwind)
  - Composable
  - Keyboard navigation
- **Composants** : Dialog, Dropdown, Select, Tabs, etc.

#### **lucide-react==0.263.1**
- **Utilité** : Bibliothèque d'icônes
- **Pourquoi** :
  - Icons SVG React components
  - Tree-shakeable (seulement les icons utilisées)
  - Cohérence visuelle
  - Facile à customiser
- **Exemple** :
```tsx
import { User, Mail, Settings } from 'lucide-react'

<User className="h-5 w-5 text-blue-600" />
```

#### **class-variance-authority==0.7.0**
- **Utilité** : Gestion de variants de composants
- **Pourquoi** :
  - Composants avec plusieurs states
  - Type-safe variants
  - Utilisé par shadcn/ui

#### **clsx==2.1.0** & **tailwind-merge==2.2.0**
- **Utilité** : Fusion de classes CSS conditionnelles
- **Pourquoi** :
  - Gestion propre de classes dynamiques
  - Résolution de conflits Tailwind
- **Exemple** :
```tsx
import { cn } from '@/lib/utils'

<div className={cn(
  "base-class",
  isActive && "active-class",
  variant === "primary" ? "bg-blue-500" : "bg-gray-500"
)} />
```

---

### Charts & Data Visualization

#### **recharts==2.10.3**
- **Utilité** : Bibliothèque de graphiques React
- **Pourquoi** :
  - Composants React natifs
  - Responsive
  - Animations
  - Customizable
- **Types de graphiques** :
  - BarChart (statistiques admin)
  - PieChart (distribution)
  - LineChart (évolution)
  - AreaChart (tendances)
- **Alternative** : Chart.js (plus bas niveau), Victory (plus verbeux)

---

### Forms & Validation

#### **react-hook-form==7.49.0**
- **Utilité** : Gestion de formulaires performante
- **Pourquoi** :
  - Peu de re-renders
  - API simple
  - Validation intégrée
  - Support TypeScript
- **Exemple** :
```tsx
const { register, handleSubmit } = useForm<FormData>()

<form onSubmit={handleSubmit(onSubmit)}>
  <input {...register('email', { required: true })} />
</form>
```

#### **zod==3.22.4**
- **Utilité** : Schema validation TypeScript-first
- **Pourquoi** :
  - Validation côté client
  - Inférence de types automatique
  - Messages d'erreur personnalisables
  - Intégration avec react-hook-form
- **Exemple** :
```typescript
const userSchema = z.object({
  email: z.string().email(),
  age: z.number().min(18)
})

type User = z.infer<typeof userSchema>  // Type automatique
```

---

### HTTP & State

#### **axios==1.6.2** (Optionnel)
- **Utilité** : Client HTTP
- **Pourquoi** :
  - Interceptors pour tokens
  - Auto JSON parsing
  - Request/response transformation
- **Note** : Dans le projet, on utilise fetch() natif

---

### UI Components (Shadcn/UI)

#### **sonner==1.3.1**
- **Utilité** : Notifications toast
- **Pourquoi** :
  - Animations fluides
  - API simple
  - Themable
- **Exemple** :
```tsx
import { toast } from 'sonner'

toast.success('CV uploadé avec succès!')
toast.error('Erreur lors de l\'upload')
```

#### **@hookform/resolvers==3.3.3**
- **Utilité** : Intégration validation schemas avec react-hook-form
- **Pourquoi** : Connecte Zod avec react-hook-form

---

### Dev Tools

#### **eslint==8.56.0**
- **Utilité** : Linter JavaScript/TypeScript
- **Pourquoi** :
  - Détecte erreurs code
  - Enforce standards
  - Auto-fix

#### **prettier==3.1.1**
- **Utilité** : Code formatter
- **Pourquoi** :
  - Consistance du code
  - Pas de débats sur le style

---

## 🗄️ Base de Données

### **PostgreSQL 14+**
- **Utilité** : Base de données relationnelle
- **Pourquoi** :
  - Robuste et mature
  - Support JSONB (données semi-structurées)
  - Performance excellente
  - Transactions ACID
  - Index puissants
  - Full-text search
  - Extensions (pg_trgm pour fuzzy search)
- **Alternative** : MySQL (moins de features), MongoDB (NoSQL)

---

## 🤖 Services Externes

### **Ollama (Llama 2)**
- **Utilité** : Large Language Model en local
- **Pourquoi** :
  - Gratuit et open-source
  - Privé (données ne quittent pas le serveur)
  - Pas de limites d'API
  - Performances correctes
- **Modèles disponibles** :
  - llama2 (général, multilingue)
  - mistral (français optimisé)
  - codellama (code)
- **Installation** :
```bash
# Linux/Mac
curl https://ollama.ai/install.sh | sh
ollama pull llama2

# Windows
# Télécharger depuis ollama.ai
```

### **Web Speech API**
- **Utilité** : Reconnaissance vocale dans le navigateur
- **Pourquoi** :
  - Natif au navigateur (pas de dépendances)
  - Gratuit
  - Temps réel
  - Support français
- **Limitation** : Nécessite Chrome/Edge (pas Firefox)
- **Alternative** : Google Speech-to-Text API (payant), Whisper (local)

---

## 📊 Comparaison des Alternatives

### Pour l'IA/NLP

| Besoin | Solution Choisie | Alternative 1 | Alternative 2 |
|--------|------------------|---------------|---------------|
| LLM | Ollama (local) | OpenAI API | Hugging Face |
| NLP | spaCy | NLTK | Stanza |
| Embeddings | spaCy | sentence-transformers | OpenAI |

### Pour le Backend

| Besoin | Solution Choisie | Alternative 1 | Alternative 2 |
|--------|------------------|---------------|---------------|
| Framework | FastAPI | Django REST | Flask |
| ORM | SQLAlchemy | Django ORM | Tortoise |
| Validation | Pydantic | Marshmallow | Cerberus |

### Pour le Frontend

| Besoin | Solution Choisie | Alternative 1 | Alternative 2 |
|--------|------------------|---------------|---------------|
| Framework | Next.js | Vite + React | Remix |
| Styling | Tailwind | CSS Modules | styled-components |
| Components | Radix UI | MUI | Chakra UI |

---

## 💡 Pourquoi Ces Choix ?

### 1. **Performance**
- FastAPI : Async natif, très rapide
- Next.js : SSR, optimisations automatiques
- PostgreSQL : Queries optimisées, index

### 2. **Developer Experience**
- TypeScript : Types pour sécurité
- Pydantic : Validation automatique
- Tailwind : Développement rapide

### 3. **Coût**
- Ollama : Gratuit vs OpenAI (payant)
- PostgreSQL : Open-source
- Tout l'écosystème : Open-source

### 4. **Scalabilité**
- Modèles séparables en microservices
- Database normalisée
- API stateless (JWT)

### 5. **Maintenabilité**
- Type hints partout
- Design patterns clairs
- Documentation auto (FastAPI)

---

## 🔧 Installation des Dépendances

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download fr_core_news_sm
```

### Frontend
```bash
npm install
# ou
yarn install
```

### Ollama
```bash
# Télécharger depuis ollama.ai
ollama pull llama2
ollama serve  # Démarre le serveur
```

### PostgreSQL
```bash
# Windows: Télécharger depuis postgresql.org
# Linux:
sudo apt install postgresql postgresql-contrib
sudo -u postgres createdb smarthire_db
```

---

Cette architecture combine le meilleur de chaque technologie pour créer une application moderne, performante et maintenable !

