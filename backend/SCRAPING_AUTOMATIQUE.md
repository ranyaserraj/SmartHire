# Guide du Scraping d'Offres d'Emploi

## 🔄 Modes de Scraping

### 1. **Scraping Manuel (Actuel)**

Le scraping doit être déclenché manuellement. Voici les différentes méthodes :

#### A. Via Script Python

```bash
# Scraper Rekrute pour Casablanca (50 offres par défaut)
python run_scraping.py rekrute Casablanca 50

# Scraper Rekrute pour Rabat (100 offres)
python run_scraping.py rekrute Rabat 100

# Scraper Indeed (si disponible)
python run_scraping.py indeed Casablanca 30
```

#### B. Via API REST

```bash
# Liste des sources disponibles
curl http://localhost:8000/api/v1/scrapers/sources

# Scraper une source spécifique
curl -X POST "http://localhost:8000/api/v1/scrapers/run/rekrute?location=Casablanca&max_offers=50" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Scraper plusieurs sources
curl -X POST "http://localhost:8000/api/v1/scrapers/run" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "sources": ["rekrute"],
    "location": "Casablanca",
    "max_offers": 50
  }'
```

#### C. Via Script de Test

```bash
# Test rapide (10 offres)
python test_rekrute.py
```

## 🤖 Scraping Automatique (À Implémenter)

Pour automatiser le scraping, vous pouvez :

### Option 1: Cron Job (Linux/Mac)

```bash
# Éditer le crontab
crontab -e

# Ajouter une ligne pour scraper tous les jours à 2h du matin
0 2 * * * cd /chemin/vers/backend && python run_scraping.py rekrute Casablanca 100
```

### Option 2: Task Scheduler (Windows)

1. Ouvrir le Planificateur de tâches
2. Créer une tâche de base
3. Déclencher : Quotidien, 2h00
4. Action : Exécuter un programme
   - Programme : `python`
   - Arguments : `run_scraping.py rekrute Casablanca 100`
   - Dossier de départ : `C:\Users\pc\Downloads\code\backend`

### Option 3: Service FastAPI avec Background Tasks

Créer un endpoint qui lance le scraping en arrière-plan :

```python
from fastapi import BackgroundTasks

@router.post("/scrapers/run-background")
async def run_scraping_background(
    background_tasks: BackgroundTasks,
    source: str = "rekrute",
    location: str = "Casablanca",
    max_offers: int = 50
):
    background_tasks.add_task(scrape_jobs, source, location, max_offers)
    return {"message": "Scraping démarré en arrière-plan"}
```

### Option 4: Celery (Pour production)

Utiliser Celery pour des tâches asynchrones planifiées :

```python
from celery import Celery

app = Celery('scraping')

@app.task
def scrape_rekrute(location="Casablanca", max_offers=50):
    # Code de scraping
    pass

# Planifier avec Celery Beat
app.conf.beat_schedule = {
    'scrape-daily': {
        'task': 'scrape_rekrute',
        'schedule': crontab(hour=2, minute=0),
    },
}
```

## 📋 Sources Disponibles

- **rekrute** : Rekrute.com (✅ Fonctionnel avec Selenium)
- **indeed** : Indeed.ma (⚠️ Bloqué par protection anti-bot)
- **emploi_ma** : Emploi.ma (⚠️ À tester)

## 🎯 Recommandations

1. **Pour le développement** : Utiliser `python run_scraping.py` manuellement
2. **Pour la production** : Implémenter un système de tâches planifiées (Cron/Celery)
3. **Fréquence recommandée** : 1-2 fois par jour pour éviter de surcharger les serveurs
4. **Rate limiting** : Respecter les délais entre requêtes (2-5 secondes)

## 🔧 Configuration

Les paramètres de scraping sont dans `backend/app/core/config.py` :

```python
SCRAPING_MAX_OFFERS: int = 100
SCRAPING_DELAY: float = 2.0  # Délai entre requêtes (secondes)
SCRAPING_TIMEOUT: int = 30   # Timeout des requêtes
```

## 📊 Monitoring

Pour vérifier les offres scrapées :

```python
from app.database import get_db
from app.models.offer import ScrapedOffer

db = next(get_db())
count = db.query(ScrapedOffer).count()
print(f"Total offres: {count}")
```

