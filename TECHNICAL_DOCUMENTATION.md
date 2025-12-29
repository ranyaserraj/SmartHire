# 📚 Documentation Technique Complète - SmartHire

## 🎯 Vue d'Ensemble du Projet

**SmartHire** est une plateforme intelligente de recrutement qui utilise l'Intelligence Artificielle pour :
- Analyser automatiquement les CVs
- Matcher les candidats avec des offres d'emploi
- Simuler des entretiens d'embauche avec feedback IA
- Générer des lettres de motivation personnalisées
- Scraper automatiquement des offres d'emploi
- Gérer les utilisateurs (candidats et administrateurs)

---

## 🏗️ Architecture Globale

### Architecture en Couches

```
┌─────────────────────────────────────────────┐
│         FRONTEND (Next.js 16)              │
│  - App Router                              │
│  - React Components                        │
│  - Tailwind CSS + Shadcn/UI               │
│  - TypeScript                              │
└───────────────┬─────────────────────────────┘
                │ HTTP/REST API
                │ JSON
┌───────────────▼─────────────────────────────┐
│         BACKEND (FastAPI)                  │
│  - API Endpoints (RESTful)                 │
│  - Business Logic Services                 │
│  - Authentication (JWT)                    │
│  - IA Integration (Ollama)                 │
└───────────────┬─────────────────────────────┘
                │ SQLAlchemy ORM
                │ SQL Queries
┌───────────────▼─────────────────────────────┐
│      BASE DE DONNÉES (PostgreSQL)          │
│  - Tables relationnelles                   │
│  - Contraintes d'intégrité                 │
│  - Index pour performance                  │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│      SERVICES EXTERNES                     │
│  - Ollama (IA locale)                      │
│  - Web Speech API                          │
│  - Sites d'emploi (scraping)              │
└─────────────────────────────────────────────┘
```

---

## 🧠 Intelligence Artificielle et NLP

### 1. **Analyse de CV (Base de Données JSON + Parsing Intelligent)**

#### Technologies Utilisées
- **pdfplumber** : Extraction de texte depuis PDF avec coordonnées spatiales
- **Tesseract OCR** : Extraction depuis PDF scannés (images)
- **Base de Données JSON** : 2690+ compétences référencées (resume_skills_complete_fr.json)
- **rapidfuzz** : Fuzzy matching pour variations et typos
- **Ollama** : Modèle IA local pour analyse sémantique (optionnel)

#### Implémentation

**Fichiers principaux** :
- `backend/app/services/cv_extractor_v3.py` - Extracteur principal
- `backend/app/services/skills_loader.py` - Loader de compétences JSON
- `backend/data/resume_skills_complete_fr.json` - Base de 2690+ compétences

```python
# 1. EXTRACTION DE TEXTE AVEC COORDONNÉES SPATIALES
import pdfplumber
import pytesseract
from pdf2image import convert_from_path

def extract_from_pdf(file_path: str) -> Dict:
    """
    Utilise pdfplumber pour extraction avec coordonnées spatiales
    - Extrait les mots avec positions (x, y)
    - Tri spatial : haut→bas, gauche→droite
    - Gère les CV en colonnes et tableaux
    - Fallback OCR si PDF scanné
    """
    text_blocks = []
    
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            # Extraction spatiale
            words = page.extract_words(x_tolerance=3, y_tolerance=3)
            
            # Regrouper par lignes (même y) et trier (x)
            lines_dict = defaultdict(list)
            for word in words:
                y_coord = round(word['top'])
                lines_dict[y_coord].append((word['x0'], word['text']))
            
            # Trier et assembler
            for y in sorted(lines_dict.keys()):
                line_words = sorted(lines_dict[y], key=lambda x: x[0])
                line_text = ' '.join([w[1] for w in line_words])
                text_blocks.append(line_text)
    
    full_text = '\n'.join(text_blocks)
    
    # Si texte vide → PDF scanné → OCR
    if len(full_text.strip()) < 50:
        images = convert_from_path(file_path)
        all_text = []
        for image in images:
            page_text = pytesseract.image_to_string(image, lang='fra+eng')
            all_text.append(page_text)
        full_text = '\n'.join(all_text)
    
    return parse_cv_text(full_text, text_blocks)

# 2. EXTRACTION DE COMPÉTENCES AVEC BASE DE DONNÉES JSON
def extract_skills_from_dataset(text: str, section_lines: List[str]) -> Dict:
    """
    Utilise une base de données JSON de 2690+ compétences
    
    Base de données : resume_skills_complete_fr.json
    - 2317 compétences techniques (Python, React, Docker, etc.)
    - 373 soft skills (Leadership, Communication, etc.)
    - Source : 9544 CV réels analysés
    
    Stratégie en 5 étapes :
    1. Split texte par séparateurs (, ; / • |)
    2. Matching exact avec base JSON (word boundary)
    3. Recherche compétences composées (mots à proximité < 30 car)
    4. Fuzzy matching avec rapidfuzz (variations, typos)
    5. Filtrage stopwords et faux positifs
    """
    # Charger la base JSON (singleton)
    skills_loader = get_skills_loader()
    all_technical = skills_loader.technical_skills  # 2317 skills
    all_soft = skills_loader.soft_skills  # 373 skills
    
    found_technical = set()
    found_soft = set()
    
    # Matching exact avec word boundary
    for skill in all_technical:
        if re.search(r'\b' + re.escape(skill.lower()) + r'\b', text.lower()):
            found_technical.add(skill)
    
    # Compétences composées (ex: "Machine Learning")
    for skill in all_technical:
        if ' ' in skill:  # Compétence multi-mots
            skill_words = skill.lower().split()
            
            # Vérifier que tous les mots sont présents
            all_words_found = all(
                re.search(r'\b' + re.escape(w) + r'\b', text.lower())
                for w in skill_words
            )
            
            if all_words_found:
                # Vérifier proximité des mots (< 30 caractères)
                positions = []
                for word in skill_words:
                    matches = re.finditer(r'\b' + re.escape(word) + r'\b', text.lower())
                    positions.extend([m.start() for m in matches])
                
                if positions:
                    positions.sort()
                    if max(positions) - min(positions) <= 30:
                        found_technical.add(skill)
    
    # Fuzzy matching avec rapidfuzz (variations, typos)
    from rapidfuzz import fuzz
    text_segments = re.split(r'[,;•|\n]', text)
    
    for skill in all_technical:
        if skill not in found_technical:
            for segment in text_segments:
                score = fuzz.ratio(skill.lower(), segment.lower().strip())
                if score >= 90:  # Seuil strict
                    found_technical.add(skill)
                    break
    
    # Filtrage stopwords
    excluded_words = {'avec', 'sans', 'pour', 'manager', 'director', ...}
    verified_technical = [
        s for s in found_technical
        if s.lower() not in excluded_words and 2 < len(s) < 50
    ]
    
    return {
        'technical': sorted(verified_technical),
        'soft': sorted(list(found_soft))
    }

# 3. DÉTECTION DE SECTIONS (Fuzzy Matching)
def detect_sections_fuzzy(lines: List[str]) -> Dict:
    """
    Détection de sections avec fuzzy matching (rapidfuzz)
    
    Gère :
    - Typos : "Compétance" → "Compétences"
    - Variations : "Skills" / "Compétences" / "Expertise"
    - Symboles : "📌 Compétences" / "● Skills"
    - Accents : "Experience" / "Expérience"
    
    Seuil : 85% de similarité
    """
    from rapidfuzz import fuzz
    
    section_patterns = {
        'competences': ['compétences', 'skills', 'expertise', 'maîtrise'],
        'experience': ['expérience', 'work experience', 'parcours'],
        'formation': ['formation', 'education', 'études', 'diplômes'],
        'langues': ['langues', 'languages', 'idiomas']
    }
    
    sections = {}
    current_section = None
    
    for line in lines:
        line_clean = re.sub(r'[^\w\s]', '', line.lower())
        
        # Fuzzy match avec chaque pattern
        best_section = None
        best_score = 0
        
        for section_name, keywords in section_patterns.items():
            for keyword in keywords:
                score = fuzz.partial_ratio(keyword, line_clean)
                if score > 85 and score > best_score:
                    best_section = section_name
                    best_score = score
        
        if best_section:
            current_section = best_section
            sections[current_section] = []
        elif current_section:
            sections[current_section].append(line)
    
    return sections

# 4. EXTRACTION INFORMATIONS CONTACT (Scoring Intelligent)
def extract_name_intelligent(lines: List[str]) -> str:
    """
    Détection intelligente du nom (20 premières lignes)
    
    Scoring multi-critères :
    - Position haute (+5 points)
    - MAJUSCULES (+4 points)
    - 2-4 mots (+5 points - optimal pour prénom+nom)
    - Que des lettres (+3 points)
    - Longueur 5-40 car (+2 points)
    - Pas de chiffres (-5 points)
    - Pas de keywords CV (-∞)
    """
    candidates = []
    
    for i, line in enumerate(lines[:20]):
        score = 0
        words = line.split()
        
        if line.isupper() and len(words) <= 4:
            score += 4
        if 2 <= len(words) <= 4:
            score += 5  # Optimal
        if all(re.match(r'^[A-ZÀ-ÿa-z\'-]+$', word) for word in words):
            score += 3
        
        position_bonus = (20 - i) / 4
        score += position_bonus
        
        if 5 <= len(line) <= 40:
            score += 2
        
        candidates.append((line, score))
    
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0] if candidates[0][1] > 0 else ""
```

**Logique** :
1. **Text Extraction** : pdfplumber avec coordonnées spatiales (x, y)
2. **OCR Fallback** : Tesseract pour PDF scannés
3. **Skills Extraction** : Base de données JSON (2690+ compétences)
4. **Fuzzy Matching** : rapidfuzz pour variations et typos
5. **Intelligent Parsing** : Détection de sections, scoring multi-critères
6. **Structured Output** : JSON avec toutes les informations extraites

**📊 Voir fichier `CV_EXTRACTION_REAL_IMPLEMENTATION.md` pour détails complets**

---

### 2. **Matching CV-Offre (Similarity Matching + NLP)**

#### Technologies Utilisées
- **spaCy** : Word embeddings et similarity
- **scikit-learn** : TF-IDF, cosine similarity
- **Ollama** : Analyse sémantique approfondie

#### Implémentation

**Fichier** : `backend/app/services/matching_service.py`

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class MatchingService:
    
    # 1. EXTRACTION DE COMPÉTENCES (NLP)
    def extract_skills(self, text: str) -> List[str]:
        """
        Utilise spaCy pour identifier les compétences techniques
        - Charge un dictionnaire de compétences IT
        - Utilise NER pour identifier les technologies
        - Applique des patterns linguistiques
        """
        nlp = spacy.load("fr_core_news_sm")
        doc = nlp(text.lower())
        
        # Liste de compétences connues
        known_skills = ["python", "javascript", "react", "sql", "docker", ...]
        
        # Matching fuzzy pour variations
        skills_found = []
        for token in doc:
            if token.text in known_skills:
                skills_found.append(token.text)
        
        return skills_found
    
    # 2. CALCUL DE SIMILARITÉ (TF-IDF + Cosine Similarity)
    def calculate_similarity(self, cv_text: str, offer_text: str) -> float:
        """
        TF-IDF (Term Frequency - Inverse Document Frequency)
        - Vectorise les documents en matrices numériques
        - Pondère l'importance des mots
        - Calcule la similarité cosinus entre vecteurs
        """
        vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),  # Unigrams et bigrams
            stop_words='french'
        )
        
        # Créer les vecteurs TF-IDF
        vectors = vectorizer.fit_transform([cv_text, offer_text])
        
        # Calculer la similarité cosinus
        similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
        
        return similarity * 100  # Convertir en pourcentage
    
    # 3. MATCHING SÉMANTIQUE (IA)
    def semantic_matching(self, cv_data: dict, offer_data: dict) -> dict:
        """
        Utilise Ollama pour analyse contextuelle :
        - Comprend le contexte au-delà des mots-clés
        - Évalue la pertinence globale
        - Identifie les compétences transférables
        """
        prompt = f"""
        Compare ce CV avec cette offre d'emploi et donne :
        1. Score de compatibilité (0-100)
        2. Compétences matchées
        3. Compétences manquantes
        4. Recommandations
        
        CV: {cv_data}
        Offre: {offer_data}
        """
        
        response = ollama.chat(model="llama2", messages=[{"role": "user", "content": prompt}])
        return parse_matching_result(response)
    
    # 4. SCORING FINAL (Algorithme personnalisé)
    def calculate_final_score(self, cv: CV, offer: Offer) -> dict:
        """
        Combine plusieurs métriques :
        - Similarité textuelle (30%)
        - Matching de compétences (40%)
        - Expérience requise vs actuelle (20%)
        - Localisation (10%)
        """
        text_similarity = self.calculate_similarity(cv.text, offer.description)
        
        cv_skills = set(self.extract_skills(cv.text))
        offer_skills = set(self.extract_skills(offer.requirements))
        
        # Compétences matchées
        matched_skills = cv_skills.intersection(offer_skills)
        skills_score = (len(matched_skills) / len(offer_skills)) * 100 if offer_skills else 0
        
        # Score d'expérience
        experience_score = self.calculate_experience_match(cv, offer)
        
        # Score de localisation
        location_score = 100 if cv.city == offer.city else 50
        
        # Score final pondéré
        final_score = (
            text_similarity * 0.3 +
            skills_score * 0.4 +
            experience_score * 0.2 +
            location_score * 0.1
        )
        
        return {
            "overall_score": final_score,
            "text_similarity": text_similarity,
            "skills_score": skills_score,
            "matched_skills": list(matched_skills),
            "missing_skills": list(offer_skills - cv_skills)
        }
```

**Logique** :
1. **Feature Extraction** : NLP pour extraire compétences et entités
2. **Vectorization** : TF-IDF pour représentation numérique
3. **Similarity Calculation** : Cosine similarity pour mesure de proximité
4. **Semantic Understanding** : IA pour analyse contextuelle
5. **Multi-criteria Scoring** : Algorithme pondéré pour score final

---

### 3. **Simulation d'Entretien (Conversational AI + Speech-to-Text)**

#### Technologies Utilisées
- **Ollama** : Génération de questions et évaluation
- **Web Speech API** : Reconnaissance vocale (STT)
- **spaCy** : Analyse des réponses

#### Implémentation

**Fichier** : `backend/app/services/interview_evaluator.py`

```python
class InterviewEvaluator:
    
    # 1. GÉNÉRATION DE QUESTIONS (IA Générative)
    def generate_questions(self, cv_text: str, offer_description: str) -> List[dict]:
        """
        Utilise Ollama pour générer 5 questions personnalisées :
        - Analyse le profil du candidat
        - Comprend les exigences du poste
        - Génère des questions pertinentes et progressives
        """
        prompt = f"""
        Tu es un recruteur expérimenté. Génère 5 questions d'entretien pour :
        
        PROFIL DU CANDIDAT:
        {cv_text}
        
        POSTE VISÉ:
        {offer_description}
        
        Les questions doivent :
        - Être progressives (facile → difficile)
        - Tester les compétences techniques
        - Évaluer le comportement
        - Être adaptées au niveau du candidat
        
        Format JSON:
        [
          {{"question": "...", "type": "technique", "difficulty": "facile"}},
          ...
        ]
        """
        
        response = ollama.chat(model="llama2", messages=[{"role": "user", "content": prompt}])
        return json.loads(response['message']['content'])
    
    # 2. ÉVALUATION DES RÉPONSES (NLP + IA)
    def evaluate_answer(self, question: str, answer: str, context: dict) -> dict:
        """
        Analyse multi-critères de la réponse :
        - Pertinence (IA)
        - Complétude (NLP - analyse de structure)
        - Mots-clés attendus (matching)
        - Clarté et articulation (IA)
        """
        
        # Analyse NLP de base
        nlp = spacy.load("fr_core_news_sm")
        doc = nlp(answer)
        
        # Métriques quantitatives
        word_count = len([token for token in doc if not token.is_punct])
        sentence_count = len(list(doc.sents))
        avg_word_per_sentence = word_count / sentence_count if sentence_count > 0 else 0
        
        # Analyse sémantique par IA
        evaluation_prompt = f"""
        Évalue cette réponse d'entretien :
        
        QUESTION: {question}
        RÉPONSE: {answer}
        
        Critères :
        1. Pertinence par rapport à la question (0-100)
        2. Qualité des arguments
        3. Points clés couverts
        4. Points d'amélioration
        5. Feedback constructif
        
        Sois strict et objectif. Une réponse vague comme "bla bla" doit avoir 0%.
        """
        
        ai_evaluation = ollama.chat(model="llama2", messages=[
            {"role": "user", "content": evaluation_prompt}
        ])
        
        # Parser la réponse de l'IA
        score = extract_score_from_ai_response(ai_evaluation)
        feedback = extract_feedback_from_ai_response(ai_evaluation)
        
        return {
            "score": score,
            "feedback": feedback,
            "metrics": {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "avg_words": avg_word_per_sentence
            }
        }
    
    # 3. FEEDBACK GLOBAL (Synthèse IA)
    def generate_global_feedback(self, all_answers: List[dict]) -> dict:
        """
        Synthèse de l'entretien complet :
        - Score global
        - Points forts identifiés
        - Axes d'amélioration
        - Recommandations personnalisées
        """
        scores = [answer['score'] for answer in all_answers]
        overall_score = sum(scores) / len(scores)
        
        # Demander à l'IA une synthèse
        synthesis_prompt = f"""
        Voici les résultats d'un entretien :
        
        {json.dumps(all_answers, indent=2)}
        
        Fournis :
        1. 3 points forts du candidat
        2. 3 axes d'amélioration
        3. Des recommandations concrètes
        4. Une conclusion
        """
        
        synthesis = ollama.chat(model="llama2", messages=[
            {"role": "user", "content": synthesis_prompt}
        ])
        
        return {
            "overall_score": overall_score,
            "strengths": extract_strengths(synthesis),
            "improvements": extract_improvements(synthesis),
            "recommendations": extract_recommendations(synthesis)
        }
```

**Logique** :
1. **Question Generation** : IA analyse le contexte et génère des questions adaptées
2. **Speech Recognition** : Web Speech API convertit la voix en texte
3. **Answer Analysis** : NLP pour métriques quantitatives + IA pour évaluation qualitative
4. **Scoring** : Algorithme multi-critères avec seuils stricts
5. **Feedback** : Synthèse IA avec fallback intelligent

---

### 4. **Génération de Lettres de Motivation (NLG - Natural Language Generation)**

#### Technologies Utilisées
- **Ollama** : Génération de texte (NLG)
- **Template Engine** : Structuration du contenu

#### Implémentation

**Fichier** : `backend/app/services/cover_letter_generator.py`

```python
class CoverLetterGeneratorService:
    
    def generate_cover_letter(self, user_data: dict, cv_data: dict, offer_data: dict) -> dict:
        """
        Génération de 3 versions de lettres de motivation :
        1. Formelle
        2. Dynamique
        3. Créative
        
        Utilise Ollama pour Natural Language Generation
        """
        
        # Construire le contexte pour l'IA
        context = f"""
        CANDIDAT:
        - Nom: {user_data['name']}
        - Compétences: {cv_data['skills']}
        - Expériences: {cv_data['experiences']}
        - Formation: {cv_data['education']}
        
        OFFRE:
        - Poste: {offer_data['title']}
        - Entreprise: {offer_data['company']}
        - Description: {offer_data['description']}
        - Exigences: {offer_data['requirements']}
        """
        
        # 1. Version Formelle
        formal_prompt = f"""
        Rédige une lettre de motivation FORMELLE et PROFESSIONNELLE.
        
        {context}
        
        Structure :
        - Objet et coordonnées
        - Introduction : motivation pour le poste
        - Compétences et expériences pertinentes
        - Adéquation avec l'entreprise
        - Formule de politesse
        
        Ton : Formel, respectueux, professionnel
        """
        
        formal_letter = ollama.chat(model="llama2", messages=[
            {"role": "user", "content": formal_prompt}
        ])
        
        # 2. Version Dynamique
        dynamic_prompt = f"""
        Rédige une lettre de motivation DYNAMIQUE et ENGAGÉE.
        
        {context}
        
        Caractéristiques :
        - Ton énergique et passionné
        - Mise en avant des réalisations concrètes
        - Appel à l'action clair
        - Personnalité transparente
        """
        
        dynamic_letter = ollama.chat(model="llama2", messages=[
            {"role": "user", "content": dynamic_prompt}
        ])
        
        # 3. Version Créative
        creative_prompt = f"""
        Rédige une lettre de motivation CRÉATIVE et ORIGINALE.
        
        {context}
        
        Approche :
        - Accroche captivante
        - Storytelling
        - Métaphores et comparaisons
        - Format innovant
        """
        
        creative_letter = ollama.chat(model="llama2", messages=[
            {"role": "user", "content": creative_prompt}
        ])
        
        # 4. Email d'accompagnement
        email_template = self.generate_email_template(user_data, offer_data)
        
        # 5. Questions préparation entretien
        interview_questions = self.generate_interview_prep(context)
        
        return {
            "formal": format_letter(formal_letter),
            "dynamic": format_letter(dynamic_letter),
            "creative": format_letter(creative_letter),
            "email": email_template,
            "interview_prep": interview_questions
        }
```

**Logique** :
1. **Context Building** : Agrégation des données candidat + offre
2. **Prompt Engineering** : Prompts spécifiques pour chaque style
3. **NLG (Ollama)** : Génération de texte naturel et contextuel
4. **Post-processing** : Formatage et structuration
5. **Fallback System** : Templates prédéfinis si IA indisponible

---

## 🕷️ Web Scraping et Data Mining

### 1. **Scraping d'Offres d'Emploi**

#### Technologies Utilisées
- **requests** : Requêtes HTTP
- **BeautifulSoup4** : Parsing HTML
- **lxml** : Parser rapide
- **selenium** : Sites avec JavaScript
- **APScheduler** : Scraping automatique en arrière-plan

#### Implémentation

**Fichier** : `backend/app/services/scrapers/rekrute_scraper.py`

```python
from bs4 import BeautifulSoup
import requests

class RekruteScraper:
    """
    Scraper pour Rekrute.com (site marocain d'emploi)
    
    Techniques :
    - HTTP GET avec User-Agent pour éviter le blocage
    - Parsing HTML avec BeautifulSoup
    - Extraction structurée avec sélecteurs CSS
    - Pagination automatique
    - Rate limiting pour éviter la surcharge
    """
    
    def scrape_jobs(self, keyword: str, location: str = "", limit: int = 50) -> List[dict]:
        """
        Scrape les offres d'emploi depuis Rekrute
        """
        jobs = []
        page = 1
        
        while len(jobs) < limit:
            # 1. Construction de l'URL avec paramètres de recherche
            url = f"https://www.rekrute.com/offres.html"
            params = {
                "p": page,
                "s": keyword,
                "l": location
            }
            
            # 2. Requête HTTP avec headers pour éviter blocage
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...',
                'Accept': 'text/html,application/xhtml+xml,...'
            }
            
            response = requests.get(url, params=params, headers=headers)
            
            if response.status_code != 200:
                break
            
            # 3. Parsing HTML avec BeautifulSoup
            soup = BeautifulSoup(response.content, 'lxml')
            
            # 4. Extraction des offres avec sélecteurs CSS
            job_listings = soup.select('div.job-listing')
            
            if not job_listings:
                break
            
            for job_elem in job_listings:
                try:
                    # Extraction structurée des données
                    job_data = {
                        "title": job_elem.select_one('h3.job-title').text.strip(),
                        "company": job_elem.select_one('div.company-name').text.strip(),
                        "location": job_elem.select_one('span.location').text.strip(),
                        "description": job_elem.select_one('div.description').text.strip(),
                        "url": job_elem.select_one('a')['href'],
                        "posted_date": self.parse_date(job_elem.select_one('span.date').text),
                        "contract_type": job_elem.select_one('span.contract').text.strip(),
                        "source": "Rekrute"
                    }
                    
                    # 5. Scraping de la page détaillée
                    detailed_data = self.scrape_job_details(job_data['url'])
                    job_data.update(detailed_data)
                    
                    jobs.append(job_data)
                    
                except Exception as e:
                    logger.error(f"Error scraping job: {e}")
                    continue
            
            page += 1
            time.sleep(2)  # Rate limiting
        
        return jobs
    
    def scrape_job_details(self, job_url: str) -> dict:
        """
        Scrape les détails complets d'une offre
        """
        response = requests.get(job_url, headers=self.headers)
        soup = BeautifulSoup(response.content, 'lxml')
        
        return {
            "full_description": soup.select_one('div.full-description').text.strip(),
            "requirements": soup.select_one('div.requirements').text.strip(),
            "benefits": soup.select_one('div.benefits').text.strip(),
            "salary": self.extract_salary(soup),
            "experience_required": soup.select_one('span.experience').text.strip()
        }
```

**Scraping Automatique en Arrière-Plan**

**Fichier** : `backend/app/services/background_scraper.py`

```python
from apscheduler.schedulers.background import BackgroundScheduler

class BackgroundScraperService:
    """
    Service de scraping automatique en arrière-plan
    
    Utilise APScheduler pour :
    - Lancer le scraping périodiquement
    - Éviter les doublons
    - Mettre à jour la base de données
    """
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scrapers = [
            RekruteScraper(),
            EmploiMaScraper(),
            MarocAnnoncesScraper()
        ]
    
    def start(self):
        """
        Démarre le scraping automatique toutes les 6 heures
        """
        self.scheduler.add_job(
            func=self.run_scraping,
            trigger="interval",
            hours=6,
            id="auto_scrape_jobs",
            replace_existing=True
        )
        self.scheduler.start()
    
    def run_scraping(self):
        """
        Exécute le scraping de tous les sites
        """
        keywords = ["développeur", "data scientist", "ingénieur", "marketing"]
        
        for scraper in self.scrapers:
            for keyword in keywords:
                try:
                    jobs = scraper.scrape_jobs(keyword, limit=50)
                    self.save_to_database(jobs)
                except Exception as e:
                    logger.error(f"Scraping error: {e}")
```

**Logique** :
1. **HTTP Requests** : Récupération des pages HTML
2. **HTML Parsing** : BeautifulSoup pour extraire les données
3. **Data Extraction** : Sélecteurs CSS pour cibler les éléments
4. **Pagination** : Itération automatique sur les pages
5. **Rate Limiting** : Délais entre requêtes pour éviter blocage
6. **Background Jobs** : APScheduler pour automatisation
7. **Deduplication** : Vérification des doublons avant insertion

---

## 🗄️ Architecture Backend (FastAPI)

### Design Patterns Utilisés

#### 1. **Repository Pattern**
Séparation de la logique d'accès aux données

```python
# backend/app/models/user.py - ORM Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    # ...

# backend/app/schemas/user.py - Pydantic Schemas (DTO)
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    class Config:
        from_attributes = True
```

#### 2. **Service Layer Pattern**
Logique métier isolée des endpoints

```python
# backend/app/services/cv_analyzer.py
class CVAnalyzerService:
    def analyze_cv(self, file_path: str) -> dict:
        # Logique métier complexe
        pass

# backend/app/api/v1/endpoints/cvs.py
@router.post("/upload")
def upload_cv(
    file: UploadFile,
    cv_service: CVAnalyzerService = Depends()
):
    # Controller - délègue au service
    result = cv_service.analyze_cv(file)
    return result
```

#### 3. **Dependency Injection**
FastAPI injecte automatiquement les dépendances

```python
# backend/app/database.py
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Utilisation
@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

#### 4. **Middleware Pattern**
CORS, Authentication, Logging

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

### Structure du Backend

```
backend/
├── app/
│   ├── main.py                 # Point d'entrée FastAPI
│   ├── database.py             # Configuration SQLAlchemy
│   ├── config.py               # Variables d'environnement
│   │
│   ├── models/                 # ORM Models (SQLAlchemy)
│   │   ├── user.py
│   │   ├── cv.py
│   │   ├── offer.py
│   │   ├── interview_history.py
│   │   └── matching_history.py
│   │
│   ├── schemas/                # Pydantic Schemas (DTOs)
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── cv.py
│   │   └── admin.py
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── router.py       # Agrégateur de routes
│   │       └── endpoints/      # Controllers
│   │           ├── auth.py
│   │           ├── cvs.py
│   │           ├── matching.py
│   │           ├── interview_simulation.py
│   │           └── admin.py
│   │
│   ├── services/              # Business Logic
│   │   ├── cv_analyzer.py
│   │   ├── matching_service.py
│   │   ├── interview_evaluator.py
│   │   ├── cover_letter_generator.py
│   │   └── scrapers/
│   │       ├── rekrute_scraper.py
│   │       └── background_scraper.py
│   │
│   └── core/                  # Utilitaires
│       ├── security.py        # JWT, hashing
│       └── deps.py            # Dependencies communes
│
└── migrations/                # Scripts SQL
```

### Communication Backend ↔ Frontend

#### 1. **RESTful API**

```
CLIENT (Next.js)     →   HTTP Request (JSON)   →   SERVER (FastAPI)
                     ←   HTTP Response (JSON)  ←
```

**Exemple de flux** :

```typescript
// Frontend (Next.js)
const uploadCV = async (file: File) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await fetch('http://localhost:8000/api/v1/cvs/upload', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`
    },
    body: formData
  })
  
  return await response.json()
}
```

```python
# Backend (FastAPI)
@router.post("/upload")
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Sauvegarder le fichier
    file_path = save_file(file)
    
    # 2. Analyser le CV
    analyzer = CVAnalyzerService()
    analysis = analyzer.analyze_cv(file_path)
    
    # 3. Enregistrer en BDD
    cv = CV(
        user_id=current_user.id,
        file_path=file_path,
        **analysis
    )
    db.add(cv)
    db.commit()
    
    # 4. Retourner la réponse
    return {"status": "success", "data": analysis}
```

#### 2. **Authentication Flow (JWT)**

```
1. Login
   Frontend → POST /auth/login {email, password}
   Backend  → Vérifie credentials
   Backend  → Génère JWT token
   Backend  ← {access_token: "eyJ...", user: {...}}
   Frontend ← Stocke token dans localStorage

2. Requêtes authentifiées
   Frontend → GET /cvs (Header: Authorization: Bearer eyJ...)
   Backend  → Décode JWT
   Backend  → Récupère user depuis DB
   Backend  → Exécute logique
   Backend  ← Retourne données
   Frontend ← Affiche données
```

#### 3. **Error Handling**

```python
# Backend
@router.post("/cvs/upload")
async def upload_cv(...):
    try:
        result = analyze_cv(file)
        return {"status": "success", "data": result}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

```typescript
// Frontend
try {
  const response = await fetch(...)
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`)
  }
  const data = await response.json()
} catch (error) {
  toast.error("Erreur lors de l'upload")
}
```

---

## 📦 Technologies et Dépendances

### Backend (Python/FastAPI)

#### Core Framework
```python
fastapi==0.104.1           # Framework web moderne et rapide
uvicorn==0.24.0            # Serveur ASGI
pydantic==2.5.0            # Validation de données
```

#### Database & ORM
```python
sqlalchemy==2.0.23         # ORM pour PostgreSQL
psycopg2-binary==2.9.9     # Driver PostgreSQL
alembic==1.12.1            # Migrations de DB
```

#### AI & NLP
```python
ollama==0.1.0              # Interface avec Ollama (IA locale)
spacy==3.7.2               # NLP (Named Entity Recognition, POS tagging)
fr-core-news-sm            # Modèle français pour spaCy
scikit-learn==1.3.2        # ML (TF-IDF, cosine similarity)
```

#### PDF & Document Processing
```python
PyPDF2==3.0.1              # Extraction texte depuis PDF
python-docx==1.1.0         # Extraction texte depuis DOCX
python-multipart==0.0.6    # Upload de fichiers
```

#### Web Scraping
```python
beautifulsoup4==4.12.2     # Parsing HTML
lxml==4.9.3                # Parser XML/HTML rapide
requests==2.31.0           # Requêtes HTTP
selenium==4.15.2           # Automatisation navigateur (sites JS)
```

#### Background Tasks
```python
apscheduler==3.10.4        # Jobs planifiés (scraping auto)
celery==5.3.4              # (Optionnel) Tasks asynchrones distribuées
```

#### Security
```python
python-jose[cryptography]  # JWT tokens
passlib[bcrypt]            # Hashing de mots de passe
python-dotenv==1.0.0       # Variables d'environnement
```

### Frontend (TypeScript/Next.js)

#### Core Framework
```json
"next": "16.0.0"              // Framework React avec SSR
"react": "^18.0.0"             // Bibliothèque UI
"typescript": "^5.0.0"         // Typage statique
```

#### UI Components
```json
"@radix-ui/react-*"            // Composants accessibles
"tailwindcss": "^3.4.0"        // Utility-first CSS
"lucide-react": "^0.263.0"     // Icônes
"recharts": "^2.10.0"          // Graphiques
```

#### Forms & Validation
```json
"react-hook-form": "^7.48.0"   // Gestion de formulaires
"zod": "^3.22.0"               // Validation schemas
```

#### HTTP & State
```json
"axios": "^1.6.0"              // Client HTTP (optionnel)
"sonner": "^1.2.0"             // Notifications toast
```

---

## 🎯 Fonctionnalités Détaillées

### 1. **Gestion des CVs**
- **Upload** : PDF, DOCX, images (OCR futur)
- **Extraction** : PyPDF2 + python-docx
- **Analyse** : spaCy (NER) + Ollama (sémantique)
- **Stockage** : PostgreSQL + fichiers sur disque
- **Visualisation** : PDF Viewer intégré

### 2. **Matching CV-Offre**
- **Algorithme** : TF-IDF + Cosine Similarity
- **Scoring** : Multi-critères (texte, compétences, expérience, lieu)
- **Historique** : Sauvegarde de tous les matchings
- **Recommandations** : Top N offres pour chaque CV

### 3. **Simulation d'Entretien**
- **Questions** : Génération IA personnalisée
- **Reconnaissance vocale** : Web Speech API
- **Évaluation** : NLP + IA (Ollama)
- **Feedback** : Détaillé par question + global
- **Historique** : Toutes les sessions sauvegardées

### 4. **Lettres de Motivation**
- **Génération** : Ollama (NLG)
- **3 Styles** : Formelle, Dynamique, Créative
- **Email** : Template d'accompagnement
- **Préparation** : Questions probables d'entretien
- **Export** : Copie/téléchargement

### 5. **Système de Favoris**
- **Toggle** : Ajouter/retirer facilement
- **Compteur** : Popularité des offres
- **Page dédiée** : Vue centralisée
- **Persistance** : PostgreSQL

### 6. **Interface Admin**
- **Dashboard** : Stats + graphiques (Recharts)
- **Users CRUD** : Création, lecture, modification, suppression
- **Rôles** : Admin vs Candidat
- **Activation** : Comptes actifs/inactifs
- **Monitoring** : Journal d'activité temps réel
- **Auto-init** : Compte admin créé au démarrage

### 7. **Scraping Auto**
- **Sources** : Rekrute, Emploi.ma, MarocAnnonces
- **Périodicité** : Toutes les 6h (APScheduler)
- **Déduplication** : Vérification des doublons
- **Enrichissement** : Extraction détaillée

---

## 🔐 Sécurité

### 1. **Authentication**
- **JWT** : JSON Web Tokens (python-jose)
- **Bcrypt** : Hashing de mots de passe (passlib)
- **CORS** : Protection Cross-Origin
- **Headers** : Security headers

### 2. **Authorization**
- **Role-Based** : Admin vs Candidat
- **Middleware** : `get_current_admin_user`
- **Soft Delete** : Désactivation au lieu de suppression
- **Protection** : Admin ne peut pas se désactiver

### 3. **Validation**
- **Pydantic** : Validation automatique des inputs
- **SQL Injection** : ORM (SQLAlchemy) protège
- **File Upload** : Vérification type et taille
- **Rate Limiting** : (À implémenter) Protection DDoS

---

## 📊 Base de Données (PostgreSQL)

### Schema Relationnel

```sql
-- USERS (candidats et admins)
users
├── id (PK)
├── email (UNIQUE)
├── mot_de_passe (HASHED)
├── nom, prenom
├── role (candidat/admin)
├── is_active (BOOLEAN)
└── timestamps

-- CVs
cvs
├── id (PK)
├── user_id (FK → users)
├── nom_fichier
├── chemin_fichier
├── contenu_texte (TEXT)
├── competences (JSONB)
└── timestamps

-- OFFRES
scraped_offers
├── id (PK)
├── titre
├── entreprise
├── description (TEXT)
├── ville
├── source
├── favoris_count (INT)
└── timestamps

-- MATCHINGS
matching_history
├── id (PK)
├── user_id (FK)
├── cv_id (FK)
├── offer_id (FK)
├── overall_score (FLOAT)
├── matched_skills (JSONB)
└── timestamps

-- ENTRETIENS
interview_history
├── id (PK)
├── user_id (FK)
├── cv_id (FK)
├── offer_id (FK)
├── overall_score (FLOAT)
├── questions_reponses (JSONB)
└── timestamps

interview_answers
├── id (PK)
├── interview_history_id (FK)
├── question_text
├── answer_text
├── score
└── feedback (TEXT)

-- FAVORIS
favorites
├── id (PK)
├── user_id (FK)
├── job_offer_id (FK)
└── created_at
```

### Index pour Performance

```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_cvs_user_id ON cvs(user_id);
CREATE INDEX idx_offers_source ON scraped_offers(source);
CREATE INDEX idx_matching_user_cv ON matching_history(user_id, cv_id);
```

---

## 🚀 Flux de Données Complets

### Exemple : Upload et Matching de CV

```
1. UPLOAD CV
   User → Frontend → POST /api/v1/cvs/upload (multipart/form-data)
   Backend → Sauvegarde fichier → /uploads/cvs/
   Backend → PyPDF2.extract_text()
   Backend → spaCy.nlp(text) → NER
   Backend → Ollama.analyze(text) → AI analysis
   Backend → INSERT INTO cvs (...)
   Backend → Response: {cv_id, analysis}
   Frontend → Affiche résultat

2. MATCHING
   User → Clique "Matcher" → POST /api/v1/matching/match-cv-to-offer
   Backend → Récupère CV depuis DB
   Backend → Récupère toutes les offres
   Backend → Pour chaque offre:
      • TfidfVectorizer(cv_text, offer_text)
      • cosine_similarity(vectors)
      • extract_skills(cv) ∩ extract_skills(offer)
      • calculate_weighted_score()
   Backend → Trie par score DESC
   Backend → INSERT INTO matching_history (...)
   Backend → Response: [{offer, score, details}, ...]
   Frontend → Affiche top matches

3. SIMULATION ENTRETIEN
   User → POST /api/v1/interview-simulation/start
   Backend → Ollama.generate_questions(cv, offer)
   Backend → Session créée en mémoire
   Backend → Response: {session_id, questions}
   
   For each question:
     Frontend → Web Speech API → Transcrit voix
     Frontend → POST /submit-answer {session_id, answer}
     Backend → spaCy.analyze(answer)
     Backend → Ollama.evaluate(question, answer)
     Backend → Response: {score, feedback}
   
   User → POST /evaluate/{session_id}
   Backend → Calcule score global
   Backend → Ollama.generate_feedback(all_answers)
   Backend → INSERT INTO interview_history (...)
   Backend → Response: {overall_score, strengths, improvements}
   Frontend → Affiche résultats
```

---

## 📈 Optimisations et Best Practices

### 1. **Performance**
- **Pagination** : Limite les requêtes DB
- **Index** : Sur colonnes fréquemment requêtées
- **Async** : FastAPI supporte async/await
- **Caching** : (À implémenter) Redis pour résultats fréquents
- **Connection Pooling** : SQLAlchemy pool

### 2. **Code Quality**
- **Type Hints** : Python typing pour sécurité
- **Pydantic** : Validation automatique
- **Error Handling** : Try/except + HTTPException
- **Logging** : Traces pour debugging
- **Documentation** : Docstrings + Markdown

### 3. **Scalabilité**
- **Microservices** : Services isolés
- **Background Jobs** : APScheduler (ou Celery)
- **Load Balancing** : (Production) Nginx
- **Database Sharding** : (Futur) Partitionnement

---

## 🎓 Concepts Avancés Utilisés

### 1. **Natural Language Processing (NLP)**
- **Tokenization** : Découpage du texte
- **Lemmatization** : Forme canonique des mots
- **Named Entity Recognition (NER)** : Extraction d'entités
- **POS Tagging** : Identification des parties du discours
- **Dependency Parsing** : Relations syntaxiques

### 2. **Machine Learning**
- **TF-IDF** : Pondération terme-document
- **Cosine Similarity** : Mesure de similarité vectorielle
- **Feature Engineering** : Extraction de features pertinentes
- **Word Embeddings** : (Futur) Word2Vec, BERT

### 3. **Information Retrieval**
- **Document Similarity** : Matching CV-offre
- **Ranking** : Tri par pertinence
- **Query Expansion** : Synonymes et variantes

### 4. **Conversational AI**
- **Context Management** : Sessions d'entretien
- **Prompt Engineering** : Optimisation des prompts Ollama
- **Response Evaluation** : Scoring multi-critères

### 5. **Web Mining**
- **HTML Parsing** : BeautifulSoup
- **Data Extraction** : Sélecteurs CSS/XPath
- **Anti-bot Bypass** : User-Agent, delays
- **Data Cleaning** : Normalisation et déduplication

---

## 📝 Conclusion

SmartHire est une plateforme complète qui combine :
- **NLP** pour l'analyse de texte
- **Machine Learning** pour le matching
- **IA Conversationnelle** pour les entretiens
- **Web Scraping** pour l'agrégation de données
- **Architecture moderne** (FastAPI + Next.js)
- **Design Patterns** (Repository, Service Layer, DI)
- **Sécurité** (JWT, RBAC, hashing)

L'application démontre l'utilisation pratique de technologies avancées pour résoudre des problèmes réels dans le domaine du recrutement.

