# 🔄 Redémarrer le Backend

Les modifications apportées nécessitent un redémarrage du serveur backend.

## Arrêter le serveur actuel

1. Allez dans le terminal où le backend tourne
2. Appuyez sur `Ctrl+C` pour arrêter le serveur

## Redémarrer le serveur

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --timeout-keep-alive 300
```

**Note:** Le timeout est augmenté à 300 secondes (5 minutes) pour permettre la génération des questions d'entretien.

## Vérification

Une fois le serveur redémarré:
1. Retournez sur la page de préparation d'entretien
2. Cliquez sur "Générer les questions"
3. **Patience:** La génération peut prendre 1-2 minutes (normal pour l'IA locale)

## Ce qui a été modifié

- ✅ Timeout Ollama : 60s → 180s (3 minutes)
- ✅ Message d'avertissement ajouté dans l'interface
- ✅ Détection améliorée du modèle `llama3.1:latest`
- ✅ État de chargement plus informatif

Le système est prêt à générer vos questions d'entretien !

