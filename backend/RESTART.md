# 🔄 GUIDE : Redémarrage Complet du Backend

## Problème Actuel

Le backend utilise potentiellement encore l'ancien code en cache. Un redémarrage complet est nécessaire.

## Solution Rapide

### Option 1 : Script Automatique (Windows)

Double-cliquez sur `RESTART.bat` ou exécutez :
```bash
.\RESTART.bat
```

### Option 2 : Manuel

1. **Arrêter tous les processus Python**
   ```powershell
   taskkill /F /IM python.exe
   ```

2. **Attendre 2 secondes**

3. **Redémarrer le backend**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --timeout-keep-alive 300
   ```

## Vérifications

### 1. Backend démarré ?
```bash
curl http://localhost:8000/docs
```
✅ Si vous voyez du HTML, le backend fonctionne

### 2. Ollama accessible ?
```bash
docker ps | grep ollama
```
✅ Le conteneur `ollama` doit être "Up"

### 3. Modèle installé ?
```bash
docker exec -it ollama ollama list
```
✅ Vous devez voir `llama3.1:latest`

## Test Complet

Une fois le backend redémarré :

1. Retournez sur la page : `http://localhost:3000/dashboard/interview-prep?cv_id=37`
2. Cliquez sur "Générer les questions"
3. **Attendez 1-2 minutes** (la génération IA prend du temps)
4. Les questions personnalisées apparaîtront

## Si ça ne fonctionne toujours pas

Vérifiez les logs du backend dans le terminal où il tourne. Cherchez :
- `❌` : Erreurs
- `🧠 Appel Ollama` : Confirmation de l'appel à Ollama
- `✅` : Succès

## Configuration Actuelle

- **Backend** : http://localhost:8000
- **Frontend** : http://localhost:3000
- **Ollama** : http://localhost:11434
- **Timeout** : 180 secondes (3 minutes)
- **Modèle** : llama3.1:latest

Tout devrait fonctionner après le redémarrage complet ! 🚀

