# 🎯 Extraction de Compétences avec Dataset Multi-Domaines

## 📊 Données Utilisées

Le système d'extraction utilise deux fichiers JSON contenant un dataset complet de compétences :

### 1. **resume_skills_complete_fr.json** (PRIORITÉ)
- **2690 compétences** en français
- **2317 compétences techniques** (Python, Java, Machine Learning, etc.)
- **373 soft skills** (Leadership, Communication, Gestion de projet, etc.)
- **Source**: 9544 CV réels analysés (tous secteurs)
- **Traduction**: Google Translate en mode batch
- **Langue**: Français

### 2. **resume_skills_complete.json** (FALLBACK)
- **2795 compétences** en anglais
- Version originale du dataset
- Utilisé si la version française n'est pas disponible

## 🔄 Fonctionnement du Système

### Chargement Automatique

Le système charge automatiquement le dataset au démarrage :

```python
# Ordre de priorité :
1. backend/data/resume_skills_complete_fr.json  ✅ PRIORITÉ
2. backend/data/resume_skills_complete.json     ⬇️ FALLBACK
3. Liste par défaut (20 compétences basiques)   ⚠️ SI AUCUN FICHIER
```

### Méthodes d'Extraction

#### 1. **Recherche Exacte** (Rapide et Précise)
```python
# Recherche avec frontières de mots
"Python" in "Je maîtrise Python et Java"  ✅
"Python" in "Pythonista"                   ❌
```

#### 2. **Recherche Partielle** (Compétences Composées)
```python
# Pour les compétences avec espaces
"Machine Learning" in "Expérience en Machine Learning"  ✅
"Deep Learning" in "Deep Learning avec TensorFlow"      ✅
```

#### 3. **Fuzzy Matching** (Variations et Typos)
```python
# Tolère les variations et les fautes
"javascript"  → "JavaScript"   ✅ (score: 100%)
"pythone"     → "Python"       ✅ (score: 86%)
"react.js"    → "React"        ✅ (score: 88%)
```

## 🎯 Stratégie d'Extraction

### Étape 1 : Analyse de la Section "Compétences"
- **Threshold**: 80% (précision élevée)
- **Focus**: Section dédiée aux compétences
- **Séparateurs**: Détecte `,`, `;`, `•`, `|`, retours à la ligne

```
Compétences techniques:
Python • Java • JavaScript
React, Angular, Vue.js
SQL | PostgreSQL | MongoDB
```

### Étape 2 : Scan du CV Complet
- **Threshold**: 75% (rattrapage)
- **But**: Compétences mentionnées dans expériences, formations
- **Avantage**: Détecte les compétences oubliées dans la section dédiée

### Étape 3 : Fusion et Filtrage
- **Dédupliquer** les résultats
- **Filtrer** les stopwords (profile, summary, manager, etc.)
- **Éliminer** les faux positifs (mots < 3 lettres)
- **Trier** par ordre alphabétique

## 📈 Performances

### Couverture du Dataset

| Domaine | Compétences Disponibles |
|---------|------------------------|
| Développement | Python, Java, JavaScript, C++, React, Angular, Django, etc. |
| Data Science | Machine Learning, Deep Learning, NLP, TensorFlow, PyTorch |
| DevOps | Docker, Kubernetes, AWS, Azure, CI/CD, Git |
| Bases de données | SQL, PostgreSQL, MongoDB, Redis, Oracle |
| Soft Skills | Leadership, Communication, Gestion de projet, Résolution de problèmes |
| Métiers | Comptabilité, Finance, Marketing, Gestion, Ingénierie |
| Outils | Excel, Office, Tableau, PowerBI, Jira, Scrum |

### Taux de Détection

- **CV IT complet**: 15-30 compétences extraites
- **CV Data Science**: 20-40 compétences extraites
- **CV métiers variés**: 10-25 compétences extraites

## 🧪 Tests et Validation

### Exécuter les Tests

```bash
cd backend
python test_skills_extraction.py
```

### Tests Inclus

1. ✅ **Chargement du dataset** - Vérifie que les 2690+ compétences sont chargées
2. ✅ **Détection basique** - Test sur texte avec compétences connues
3. ✅ **Fuzzy matching** - Teste les variations et typos
4. ✅ **Extraction CV complète** - Simule un CV réel
5. ✅ **Compétences françaises** - Vérifie la détection en français

## 🔧 Configuration

### Ajuster le Threshold

```python
# Dans cv_extractor_v3.py

# Section Compétences (précis)
section_skills = self.skills_loader.search_skills(
    section_text, 
    threshold=80  # ← Augmenter pour plus de précision
)

# CV complet (permissif)
full_text_skills = self.skills_loader.search_skills(
    text, 
    threshold=75  # ← Diminuer pour plus de rappel
)
```

### Ajouter des Compétences Personnalisées

1. **Modifier le fichier JSON** :
```json
{
  "technical_skills": [
    "Nouvelle Compétence",
    "Autre Compétence"
  ],
  "soft_skills": [
    "Nouvelle Soft Skill"
  ]
}
```

2. **Redémarrer le serveur** pour recharger le dataset

## 📝 Exemples d'Utilisation

### Exemple 1 : Extraction Simple

```python
from app.services.skills_loader import get_skills_loader

loader = get_skills_loader()

text = "Je maîtrise Python, JavaScript et Machine Learning"
results = loader.search_skills(text, threshold=80)

print(results['technical'])
# → ['Python', 'JavaScript', 'Machine Learning']
```

### Exemple 2 : Extraction CV Complet

```python
from app.services.cv_extractor_v3 import extractor_v3

result = extractor_v3.extract_from_file("cv.pdf")

print(f"Nom: {result['nom']}")
print(f"Compétences: {len(result['competences_extraites'])}")
print(result['competences_extraites'])
```

### Exemple 3 : Recherche Fuzzy

```python
loader = get_skills_loader()

# Avec typo
text = "Je connais pythone et javascrip"
results = loader.search_skills(text, threshold=75)

# Détecte quand même Python et JavaScript !
print(results['technical'])
# → ['Python', 'JavaScript']
```

## 🌍 Support Multilingue

### Langues Supportées

- ✅ **Français** (priorité) : via `resume_skills_complete_fr.json`
- ✅ **Anglais** (fallback) : via `resume_skills_complete.json`
- ⚠️ **Autres langues** : Détection partielle si similitude avec FR/EN

### Détection Bilingue

Le système détecte automatiquement les compétences dans les deux langues :

```python
text = """
Compétences: 
- Apprentissage automatique (Machine Learning)
- Traitement du langage naturel (NLP)
"""

# Détecte les deux versions !
results = loader.search_skills(text)
# → ['Apprentissage automatique', 'Machine Learning', 'NLP', ...]
```

## 🚀 Améliorations Futures

### Prévues

- [ ] **Synonymes automatiques** : Mapper Python → Python3, JS → JavaScript
- [ ] **Niveaux de compétences** : Débutant, Intermédiaire, Expert
- [ ] **Catégorisation avancée** : Frontend, Backend, Mobile, etc.
- [ ] **Scoring par fréquence** : Pondérer par nombre d'occurrences
- [ ] **Context-aware extraction** : Comprendre le contexte (utilisé vs maîtrisé)

### En Cours d'Étude

- [ ] **Apprentissage continu** : Enrichir le dataset avec chaque CV analysé
- [ ] **Embeddings sémantiques** : Utiliser des modèles de langage
- [ ] **Validation humaine** : Interface pour corriger les détections

## 📚 Ressources

### Fichiers Clés

```
backend/
├── data/
│   ├── resume_skills_complete_fr.json  ← Dataset français (2690 skills)
│   └── resume_skills_complete.json     ← Dataset anglais (2795 skills)
├── app/services/
│   ├── skills_loader.py                ← Chargement et recherche
│   └── cv_extractor_v3.py              ← Extraction complète
└── test_skills_extraction.py           ← Tests automatisés
```

### Documentation

- `SMARTHIRE_DATASET_FINAL.md` : Source du dataset
- `CV_EXTRACTOR_V3_ROADMAP.md` : Roadmap technique
- `EXTRACTION_IMPROVEMENTS.md` : Historique des améliorations

## ❓ FAQ

### Q: Pourquoi 2690 compétences au lieu de 2795 ?
**R**: La version française a dédupliqué certaines compétences similaires et nettoyé les doublons.

### Q: Comment ajouter mes propres compétences ?
**R**: Modifiez `resume_skills_complete_fr.json` et ajoutez-les dans `technical_skills` ou `soft_skills`.

### Q: Le fuzzy matching est-il trop permissif ?
**R**: Ajustez le `threshold` (75-90) selon vos besoins. 80 est un bon compromis.

### Q: Peut-on utiliser uniquement la version anglaise ?
**R**: Oui, supprimez `resume_skills_complete_fr.json` et le système utilisera automatiquement la version anglaise.

### Q: Comment améliorer la détection ?
**R**: 
1. Baissez le threshold (70-75) pour plus de rappel
2. Enrichissez le dataset avec vos compétences spécifiques
3. Désactivez les stopwords pour votre domaine

---

**Dernière mise à jour**: Décembre 2025  
**Version du système**: V3.0  
**Dataset**: Multi-domaines (9544 CV réels)

