# 🚀 Guide de Démarrage d'Ollama

## Problème : "Erreur réseau vers Ollama: All connection attempts failed"

Cette erreur signifie que le service Ollama n'est pas démarré ou n'est pas accessible.

---

## ✅ Solution Rapide

### 1. Démarrer Ollama avec Docker

```bash
docker run -d -p 11434:11434 --name ollama ollama/ollama
```

### 2. Télécharger le modèle llama3.1

```bash
docker exec -it ollama ollama pull llama3.1
```

### 3. Vérifier que c'est démarré

```bash
docker ps | grep ollama
```

Vous devriez voir le conteneur `ollama` en cours d'exécution.

---

## 🔍 Vérification

### Tester la connexion Ollama

```bash
curl http://localhost:11434/api/tags
```

Si Ollama fonctionne, vous devriez recevoir une réponse JSON avec la liste des modèles.

### Vérifier que le modèle est installé

```bash
docker exec -it ollama ollama list
```

Vous devriez voir `llama3.1` dans la liste.

---

## 🐛 Dépannage

### Le conteneur ne démarre pas

```bash
# Vérifier les logs
docker logs ollama

# Redémarrer si nécessaire
docker restart ollama
```

### Le port 11434 est déjà utilisé

```bash
# Trouver quel processus utilise le port
netstat -ano | findstr :11434

# Ou changer le port dans .env
OLLAMA_HOST=http://localhost:11435
```

Puis redémarrer Ollama avec un autre port :
```bash
docker run -d -p 11435:11434 --name ollama ollama/ollama
```

### Le modèle n'est pas trouvé

Assurez-vous d'avoir téléchargé le modèle :
```bash
docker exec -it ollama ollama pull llama3.1
```

---

## 📝 Configuration

Vérifiez que votre fichier `.env` contient :

```env
OLLAMA_HOST=http://localhost:11434
LOCAL_AI_MODEL=llama3.1
```

---

## ⚡ Démarrage Automatique (Optionnel)

Pour démarrer Ollama automatiquement au démarrage de Windows :

1. Créer un fichier `start_ollama.bat` :
```batch
@echo off
docker start ollama
```

2. Ajouter ce fichier au démarrage de Windows (Win+R → `shell:startup`)

---

## ✅ Une fois Ollama démarré

1. Redémarrez le backend FastAPI si nécessaire
2. Retournez sur la page de préparation d'entretien
3. Cliquez sur "Générer les questions"

Le système devrait maintenant fonctionner ! 🎉

