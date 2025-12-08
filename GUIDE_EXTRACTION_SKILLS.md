# 🎯 Guide d'Utilisation - Extraction de Compétences

## ✅ Ce qui a été fait

Le système d'extraction de compétences a été amélioré pour utiliser deux fichiers de données contenant **2690+ compétences** issues de **9544 CV réels** :

### Fichiers de Données

1. **`backend/data/resume_skills_complete_fr.json`** (Priorité)
   - 2317 compétences techniques
   - 373 soft skills  
   - En français

2. **`backend/data/resume_skills_complete.json`** (Fallback)
   - 2795 compétences
   - En anglais

### Corrections Apportées

✅ **Bug corrigé** : `self.esco` → `self.skills_loader` dans `cv_extractor_v3.py`  
✅ **Amélioration** : Fuzzy matching amélioré avec recherche partielle  
✅ **Amélioration** : Double extraction (section + CV complet)  
✅ **Amélioration** : Meilleure détection des compétences composées  
✅ **Documentation** : Guide complet créé  
✅ **Tests** : Script de test automatisé ajouté  

## 🚀 Comment Tester

### Option 1 : Via le fichier batch (Windows)

```bash
# Double-cliquez sur le fichier ou exécutez :
backend\TEST_SKILLS.bat
```

### Option 2 : Via Python directement

```bash
cd backend
python test_skills_extraction.py
```

### Option 3 : Via l'API

```bash
# 1. Démarrer le serveur
cd backend
python -m uvicorn app.main:app --reload

# 2. Uploader un CV via l'interface ou l'API
# Les compétences seront automatiquement extraites
```

## 📊 Résultats Attendus

### Test 1 : Chargement du Dataset
```
✅ 2690 compétences chargées
   - Techniques: 2317
   - Soft skills: 373
```

### Test 2 : Détection dans un Texte
```
🔍 Compétences techniques trouvées (15+):
   1. Python
   2. JavaScript
   3. Machine Learning
   4. Deep Learning
   ...
```

### Test 3 : Fuzzy Matching
```
Test: "Je maîtrise pythone et javascrip"
→ Détecte: Python, JavaScript  ✅ (malgré les typos)
```

### Test 4 : Extraction CV Complète
```
📄 Informations extraites:
   Nom: JEAN DUPONT
   Email: jean.dupont@email.com
   Compétences: 20+ détectées
```

## 🎯 Comment ça Marche

### 1. Chargement Automatique

Au démarrage du serveur, le système charge automatiquement le dataset :

```python
🚀 Initialisation CV Extractor V3...
🎯 Chargement du dataset Multi-domaines FRANÇAIS...
   Source: 9544 CV réels, tous secteurs
✅ 2690 compétences chargées
   - Techniques: 2317
   - Soft skills: 373
```

### 2. Stratégie d'Extraction

Pour chaque CV uploadé :

1. **Analyse de la section "Compétences"** (threshold: 80%)
   - Recherche exacte des compétences
   - Fuzzy matching pour variations

2. **Scan du CV complet** (threshold: 75%)
   - Rattrape les compétences mentionnées ailleurs
   - Détecte les compétences implicites

3. **Fusion et Filtrage**
   - Dédupliquer les résultats
   - Filtrer les faux positifs
   - Trier par ordre alphabétique

### 3. Types de Détection

#### Recherche Exacte
```
"Python" dans "Je maîtrise Python"  ✅
```

#### Recherche Partielle (compétences composées)
```
"Machine Learning" dans "Expert en Machine Learning"  ✅
```

#### Fuzzy Matching (typos et variations)
```
"pythone"     → Python      ✅ (86% de similarité)
"react.js"    → React       ✅ (88% de similarité)
"javascrip"   → JavaScript  ✅ (90% de similarité)
```

## 📈 Exemples d'Utilisation

### Exemple 1 : CV Développeur Full Stack

**Entrée** :
```
COMPÉTENCES
- Frontend: React, Angular, Vue.js
- Backend: Python, Django, Node.js
- Database: PostgreSQL, MongoDB
- DevOps: Docker, Kubernetes, AWS
```

**Sortie** :
```json
{
  "competences_extraites": [
    "Angular",
    "AWS",
    "Django",
    "Docker",
    "Kubernetes",
    "MongoDB",
    "Node.js",
    "PostgreSQL",
    "Python",
    "React",
    "Vue.js"
  ]
}
```

### Exemple 2 : CV Data Scientist

**Entrée** :
```
Compétences techniques:
• Python (Pandas, NumPy, Scikit-learn)
• Machine Learning & Deep Learning
• TensorFlow, PyTorch, Keras
• SQL, NoSQL
• Visualisation: Tableau, PowerBI
```

**Sortie** :
```json
{
  "competences_extraites": [
    "Apprentissage automatique",
    "Deep Learning",
    "Keras",
    "Machine Learning",
    "NumPy",
    "Pandas",
    "PowerBI",
    "Python",
    "PyTorch",
    "Scikit-learn",
    "SQL",
    "Tableau",
    "TensorFlow"
  ]
}
```

### Exemple 3 : CV avec Soft Skills

**Entrée** :
```
COMPÉTENCES PROFESSIONNELLES
- Leadership et management d'équipe
- Communication interpersonnelle
- Gestion de projet (Agile/Scrum)
- Résolution de problèmes complexes
- Pensée analytique
```

**Sortie** :
```json
{
  "competences_extraites": [
    "Agile",
    "Communication",
    "Communication interpersonnelle",
    "Gestion de projet",
    "Leadership",
    "Management",
    "Pensée analytique",
    "Résolution de problèmes",
    "Scrum"
  ]
}
```

## ⚙️ Configuration

### Ajuster la Sensibilité

Dans `backend/app/services/cv_extractor_v3.py` :

```python
# Ligne 523 - Section compétences (précis)
section_skills = self.skills_loader.search_skills(
    section_text, 
    threshold=80  # ← Plus haut = plus précis
)

# Ligne 526 - CV complet (permissif)  
full_text_skills = self.skills_loader.search_skills(
    text, 
    threshold=75  # ← Plus bas = plus de détections
)
```

### Ajouter des Compétences Personnalisées

1. Ouvrir `backend/data/resume_skills_complete_fr.json`

2. Ajouter vos compétences :
```json
{
  "technical_skills": [
    "Ma Compétence Technique",
    "Autre Outil"
  ],
  "soft_skills": [
    "Ma Soft Skill"
  ]
}
```

3. Redémarrer le serveur

## 🐛 Dépannage

### Problème : "Dataset minimal chargé (20 compétences)"

**Cause** : Les fichiers JSON ne sont pas trouvés

**Solution** :
```bash
# Vérifier que les fichiers existent
ls backend/data/resume_skills_complete_fr.json
ls backend/data/resume_skills_complete.json

# Si manquants, ils devraient être déjà présents dans le projet
```

### Problème : "Peu de compétences détectées"

**Cause** : Threshold trop élevé ou CV mal formaté

**Solution** :
1. Baisser le threshold à 70-75
2. Vérifier que le CV contient bien du texte extractible
3. Tester avec le script de test

### Problème : "Import errors"

**Cause** : Dépendances manquantes

**Solution** :
```bash
cd backend
pip install -r requirements.txt
```

## 📚 Documentation Complète

Pour plus de détails techniques, consultez :

- **`EXTRACTION_SKILLS_DATASET.md`** : Documentation technique complète
- **`SMARTHIRE_DATASET_FINAL.md`** : Informations sur le dataset source
- **`CV_EXTRACTOR_V3_ROADMAP.md`** : Roadmap et historique

## 🎓 Ressources d'Apprentissage

### Comprendre le Fuzzy Matching

```python
from rapidfuzz import fuzz

# Exemples de scores
fuzz.ratio("Python", "Python")      # → 100%
fuzz.ratio("Python", "python")      # → 100% (case-insensitive)
fuzz.ratio("Python", "Pythone")     # → 86%
fuzz.ratio("Python", "Pyton")       # → 83%
fuzz.ratio("Python", "Java")        # → 0%
```

### Tester une Compétence Spécifique

```python
from app.services.skills_loader import get_skills_loader

loader = get_skills_loader()

# Test simple
text = "Je connais Python"
results = loader.search_skills(text)
print(results)
# → {'technical': ['Python'], 'soft': []}

# Test avec typo
text = "Je connais Pythone"
results = loader.search_skills(text, threshold=75)
print(results)
# → {'technical': ['Python'], 'soft': []}  ✅ Détecté !
```

## ✨ Prochaines Étapes

1. **Tester le système** : `backend\TEST_SKILLS.bat`
2. **Uploader des CV** : Via l'interface web
3. **Vérifier les résultats** : Tableau de bord
4. **Ajuster si nécessaire** : Modifier les thresholds
5. **Enrichir le dataset** : Ajouter vos compétences spécifiques

## 💡 Conseils

- Pour un CV **informatique** : threshold 75-80 (beaucoup de variantes)
- Pour un CV **comptable/finance** : threshold 80-85 (termes précis)
- Pour un CV **multilingue** : threshold 70-75 (variations linguistiques)

---

**Besoin d'aide ?** Consultez les logs du serveur ou exécutez les tests pour diagnostiquer.

**Dernière mise à jour** : Décembre 2025  
**Version** : 3.0  
**Dataset** : 9544 CV réels

