# Guide de Scraping des Offres d'Emploi au Maroc

## 📋 Vue d'ensemble

Ce guide décrit la procédure pour scraper les offres d'emploi depuis les sites gratuits au Maroc.

## 🎯 Sites cibles (gratuits)

### 1. **Indeed.ma** ⭐ PRIORITÉ
- **URL**: https://ma.indeed.com
- **Avantages**: 
  - Métamoteur (agrège plusieurs sources)
  - Beaucoup d'offres
  - Structure HTML relativement stable
- **Difficulté**: Moyenne (protection anti-bot)
- **Format URL**: `https://ma.indeed.com/jobs?q={query}&l={location}&start={offset}`

### 2. **Rekrute.com** ✅ DÉJÀ IMPLÉMENTÉ
- **URL**: https://www.rekrute.com
- **Status**: Scraper existant
- **Note**: À améliorer selon la structure actuelle du site

### 3. **Emploi.ma**
- **URL**: https://www.emploi.ma
- **Avantages**: Site local marocain
- **Difficulté**: Moyenne
- **Format URL**: `https://www.emploi.ma/offres-emploi?keywords={query}&location={location}`

### 4. **MarocAnnonces.com**
- **URL**: https://www.marocannonces.com
- **Avantages**: Site généraliste avec section emploi
- **Difficulté**: Facile
- **Format URL**: `https://www.marocannonces.com/categorie/emploi`

### 5. **Bayt.com** (optionnel)
- **URL**: https://www.bayt.com
- **Avantages**: Très populaire au Maroc
- **Difficulté**: Élevée (protection anti-bot, authentification)
- **Note**: À implémenter en dernier

## 🔧 Outils et dépendances

### Dépendances Python (déjà installées)
- `beautifulsoup4==4.12.2` - Parsing HTML
- `requests==2.31.0` - Requêtes HTTP
- `fake-useragent==1.4.0` - Rotation User-Agent

### Dépendances optionnelles (à ajouter si nécessaire)
- `selenium` - Pour JavaScript rendering (si nécessaire)
- `scrapy` - Framework de scraping avancé (optionnel)

## 📐 Architecture

```
backend/app/scrapers/
├── __init__.py
├── base_scraper.py          # Classe abstraite de base
├── rekrute_scraper.py       # ✅ Déjà implémenté
├── indeed_scraper.py        # 🆕 À implémenter
├── emploi_ma_scraper.py     # 🆕 À implémenter
└── scraper_manager.py       # 🆕 Gestionnaire de scrapers
```

## 🔄 Procédure de scraping

### Étape 1: Analyse de la structure HTML
1. Visiter le site cible
2. Inspecter le HTML avec DevTools
3. Identifier les sélecteurs CSS/XPath pour :
   - Liste des offres
   - Titre
   - Entreprise
   - Localisation
   - Description
   - URL
   - Date de publication
   - Salaire (si disponible)
   - Type de contrat

### Étape 2: Implémentation du scraper
1. Créer une classe héritant de `BaseScraper`
2. Implémenter les méthodes :
   - `scrape()` - Scrape la liste des offres
   - `parse_offer()` - Parse une offre individuelle
   - `save_to_db()` - Sauvegarde en base de données

### Étape 3: Gestion des compétences
1. Extraire la description complète
2. Utiliser `cv_extractor_v3` ou `skills_loader` pour extraire les compétences
3. Stocker dans `competences_requises` et `competences_souhaitees`

### Étape 4: Gestion anti-bot
1. Rotation des User-Agents
2. Délais entre requêtes (rate limiting)
3. Gestion des erreurs et retry
4. Headers réalistes

### Étape 5: Pagination
1. Détecter la pagination
2. Scraper plusieurs pages
3. Limiter le nombre d'offres par session

## 📊 Structure de données

Chaque offre doit contenir :
```python
{
    "titre": str,                    # Titre du poste
    "entreprise": str,               # Nom de l'entreprise
    "description": str,              # Description complète
    "localisation": str,             # Localisation complète
    "ville": str,                    # Ville extraite
    "type_contrat": str,             # CDI, CDD, Stage, etc.
    "salaire": str,                  # Salaire (format libre)
    "url_source": str,               # URL unique de l'offre
    "source_site": str,              # "indeed", "rekrute", etc.
    "date_publication": date,        # Date de publication
    "competences_requises": List[str], # Compétences extraites
    "competences_souhaitees": List[str] # Compétences souhaitées
}
```

## 🚀 Endpoints API

### Scraping manuel
```
POST /api/v1/scrapers/run
{
    "source": "indeed",
    "query": "développeur",
    "location": "Casablanca",
    "max_offers": 50
}
```

### Scraping automatique (cron)
```
POST /api/v1/scrapers/schedule
{
    "sources": ["indeed", "rekrute"],
    "interval": "daily",
    "time": "02:00"
}
```

## ⚠️ Considérations légales et éthiques

1. **Respecter les robots.txt** de chaque site
2. **Rate limiting** : Ne pas surcharger les serveurs
3. **User-Agent** : Utiliser des User-Agents réalistes
4. **Délais** : Ajouter des délais entre requêtes (2-5 secondes)
5. **Conditions d'utilisation** : Vérifier les CGU de chaque site

## 📝 Notes importantes

- **Indeed** peut bloquer les requêtes trop fréquentes
- Utiliser des proxies si nécessaire (optionnel)
- Logger toutes les erreurs pour debugging
- Vérifier la structure HTML régulièrement (les sites changent)

## 🔍 Extraction des compétences

Utiliser le système existant :
```python
from app.services.skills_loader import get_skills_loader
from app.services.cv_extractor_v3 import extractor_v3

# Extraire les compétences de la description
skills_loader = get_skills_loader()
competences = skills_loader.search_skills(description, threshold=85)
```

## ✅ Checklist d'implémentation

- [ ] Analyser la structure HTML du site
- [ ] Créer le scraper (hérite de BaseScraper)
- [ ] Implémenter scrape()
- [ ] Implémenter parse_offer()
- [ ] Implémenter save_to_db()
- [ ] Ajouter extraction des compétences
- [ ] Tester avec quelques offres
- [ ] Ajouter gestion d'erreurs
- [ ] Ajouter rate limiting
- [ ] Créer endpoint API
- [ ] Documenter les sélecteurs CSS

