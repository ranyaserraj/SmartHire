# 🚀 Configuration Llama 3.2 (3B)

## Progression

Le modèle Llama 3.2 (3B) est en cours de téléchargement (2.0 GB).
- Plus léger que llama3.1 (4.9 GB)
- 2-3x plus rapide
- Qualité excellente pour la génération de questions

## Vérifier le téléchargement

```bash
docker exec -it ollama ollama list
```

Vous devriez voir `llama3.2:3b` dans la liste une fois terminé.

## Changements effectués

✅ `backend/app/core/config.py` : Modèle changé en `llama3.2:3b`

## Une fois le téléchargement terminé

### 1. Vérifier que le modèle est installé

```bash
docker exec -it ollama ollama list
```

Vous devez voir :
```
NAME            ID        SIZE      MODIFIED
llama3.2:3b     ...       2.0 GB    just now
llama3.1:latest ...       4.9 GB    2 hours ago
```

### 2. Tester le modèle

```bash
cd backend
python test_simple_ollama.py
```

### 3. Tester la vitesse de génération

```bash
python test_generation_simple.py
```

**Attendu** : 30-60 secondes (au lieu de 300+ secondes)

### 4. Redémarrer le backend

**Dans le terminal où tourne le backend :**
1. Appuyez sur `Ctrl+C` pour arrêter
2. Relancez :
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

### 5. Tester l'endpoint

Retournez sur la page de préparation d'entretien :
```
http://localhost:3000/dashboard/interview-prep?cv_id=37
```

Cliquez sur "Générer les questions" et **attendez 1-2 minutes** maximum.

## Avantages de Llama 3.2 (3B)

- ✅ **3x plus rapide** que llama3.1
- ✅ **Moins de RAM** : 4-6 GB au lieu de 8-10 GB
- ✅ **Qualité** : Toujours excellent pour des tâches ciblées
- ✅ **CPU-friendly** : Fonctionne bien sans GPU

## Si ça marche bien

Vous pouvez supprimer l'ancien modèle pour gagner de l'espace :

```bash
docker exec -it ollama ollama rm llama3.1
```

## Temps de génération attendus

- **Prompt simple** (test) : 10-30 secondes
- **Questions d'entretien** (8 questions) : 30-90 secondes
- **Maximum** : 2 minutes

Bien mieux que les 5+ minutes actuelles ! 🎉

