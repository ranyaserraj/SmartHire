# Debug du Scraping en Arrière-Plan

## 🔍 Problème identifié

Le scraping fonctionne mais ne trouve que des offres existantes qui sont mises à jour au lieu de nouvelles offres.

## ✅ Solutions implémentées

### 1. Pagination améliorée
- Le scraper parcourt maintenant jusqu'à 5 pages au lieu d'une seule
- Cela permet de trouver plus d'offres, y compris de nouvelles

### 2. Nombre d'offres augmenté
- Par défaut : 100 offres au lieu de 50
- Configurable via `SCRAPING_MAX_OFFERS` dans `.env`

### 3. Logs améliorés
- Tous les logs utilisent maintenant `print()` pour être visibles
- Logs détaillés à chaque étape du scraping

## 🧪 Pour tester

### Option 1: Vérifier le statut via l'API
```bash
curl http://localhost:8000/api/v1/scrapers/background/status
```

### Option 2: Déclencher un scraping manuel
```bash
curl -X POST http://localhost:8000/api/v1/scrapers/background/trigger \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Option 3: Tester directement
```bash
python test_background_scraper.py
```

## 📊 Comportement attendu

1. **Premier scraping** : Trouve de nouvelles offres et les ajoute
2. **Scrapings suivants** : Met à jour les offres existantes et ajoute les nouvelles
3. **Logs visibles** : Tous les messages s'affichent dans la console

## 🔧 Configuration

Dans votre `.env` :
```env
# Nombre d'offres à scraper (augmenter pour plus de nouvelles offres)
SCRAPING_MAX_OFFERS=100

# Intervalle entre chaque scraping (en heures)
SCRAPING_INTERVAL_HOURS=6

# Activer/désactiver le scraping automatique
AUTO_SCRAPING_ENABLED=true
```

## ⚠️ Notes importantes

- Si toutes les offres scrapées existent déjà, elles seront mises à jour (comportement normal)
- Pour avoir de nouvelles offres, il faut scraper plus de pages ou attendre que de nouvelles offres soient publiées
- Le scraper parcourt maintenant jusqu'à 5 pages, ce qui devrait donner environ 50 offres au total

