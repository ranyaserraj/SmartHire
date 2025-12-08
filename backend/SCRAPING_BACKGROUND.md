# Scraping en Arrière-Plan

## 🎯 Fonctionnalités

Le système de scraping en arrière-plan permet d'exécuter automatiquement le scraping d'offres d'emploi sans bloquer l'application.

### ✅ Avantages

- **Application démarre immédiatement** : Le scraping ne bloque pas le démarrage de l'API
- **Exécution en parallèle** : Utilise des threads pour ne pas impacter les performances
- **Meilleure expérience utilisateur** : L'API reste disponible pendant le scraping
- **Scraping automatique** : S'exécute périodiquement selon un intervalle configuré

## ⚙️ Configuration

### Variables d'environnement

Ajoutez ces variables dans votre fichier `.env` :

```env
# Activer/désactiver le scraping automatique
AUTO_SCRAPING_ENABLED=true

# Intervalle entre chaque scraping (en heures)
SCRAPING_INTERVAL_HOURS=6

# Nombre maximum d'offres par scraping
SCRAPING_MAX_OFFERS=50
```

### Paramètres par défaut

- `AUTO_SCRAPING_ENABLED`: `true` (activé par défaut)
- `SCRAPING_INTERVAL_HOURS`: `6` (toutes les 6 heures)
- `SCRAPING_MAX_OFFERS`: `50` (50 offres par source)

## 🚀 Fonctionnement

### Au démarrage de l'application

1. L'application démarre normalement
2. Le service de scraping en arrière-plan démarre automatiquement
3. Un premier scraping est lancé immédiatement (en arrière-plan)
4. Les scrapings suivants s'exécutent selon l'intervalle configuré

### Cycle de scraping

1. Le service attend l'intervalle configuré (par défaut 6 heures)
2. Lance le scraping de toutes les sources configurées (actuellement Rekrute)
3. Sauvegarde les offres dans la base de données
4. Attend à nouveau l'intervalle configuré
5. Répète le cycle

## 📡 API Endpoints

### Vérifier le statut

```http
GET /api/v1/scrapers/background/status
```

**Réponse :**
```json
{
  "enabled": true,
  "running": true,
  "scraping_in_progress": false,
  "last_scraping_time": "2025-12-08T10:30:00",
  "interval_hours": 6,
  "next_scraping_time": "2025-12-08T16:30:00"
}
```

### Déclencher un scraping manuel

```http
POST /api/v1/scrapers/background/trigger
Authorization: Bearer {token}
```

**Réponse :**
```json
{
  "success": true,
  "message": "Scraping manuel déclenché en arrière-plan"
}
```

## 🔍 Logs

Le service de scraping en arrière-plan génère des logs :

- `🚀 Service de scraping en arrière-plan démarré` : Service démarré
- `🔄 Démarrage du scraping automatique...` : Début d'un scraping
- `✅ Scraping terminé: X offres scrapées, Y sauvegardées` : Scraping réussi
- `❌ Erreur lors du scraping automatique: ...` : Erreur lors du scraping
- `🛑 Service de scraping arrêté` : Service arrêté

## 🛠️ Désactiver le scraping automatique

Pour désactiver le scraping automatique, ajoutez dans votre `.env` :

```env
AUTO_SCRAPING_ENABLED=false
```

Ou modifiez directement dans `backend/app/core/config.py` :

```python
AUTO_SCRAPING_ENABLED: bool = False
```

## 📝 Notes importantes

- Le scraping s'exécute dans un thread séparé (daemon thread)
- Si une erreur survient, le service attend 1 heure avant de réessayer
- Le scraping ne bloque jamais le démarrage de l'application
- Les scrapings manuels via l'API s'exécutent aussi en arrière-plan

## 🔧 Dépannage

### Le scraping ne démarre pas

1. Vérifiez que `AUTO_SCRAPING_ENABLED=true` dans votre `.env`
2. Vérifiez les logs au démarrage de l'application
3. Vérifiez le statut via l'endpoint `/api/v1/scrapers/background/status`

### Le scraping échoue

1. Vérifiez les logs pour voir l'erreur exacte
2. Vérifiez que la base de données est accessible
3. Vérifiez que les scrapers sont correctement configurés

### Modifier l'intervalle

Modifiez `SCRAPING_INTERVAL_HOURS` dans votre `.env` :

```env
# Scraper toutes les 2 heures
SCRAPING_INTERVAL_HOURS=2

# Scraper toutes les 12 heures
SCRAPING_INTERVAL_HOURS=12
```

