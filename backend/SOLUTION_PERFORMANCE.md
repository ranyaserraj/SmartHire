# 🚀 Solution : Performance Ollama Lente

## Problème
`llama3.1` (4.9 GB) prend **5+ minutes** pour générer, même pour un prompt simple.

## Solution : Modèle Plus Léger

### Option 1 : Llama 3.2 (RECOMMANDÉ)
```bash
# Plus rapide, plus petit (2 GB)
docker exec -it ollama ollama pull llama3.2

# Vérifier
docker exec -it ollama ollama list
```

### Option 2 : Gemma 2B (Très rapide)
```bash
# Très léger (1.4 GB) - Idéal pour développement
docker exec -it ollama ollama pull gemma:2b
```

### Option 3 : Phi-3 Mini (Microsoft)
```bash
# Excellent en code, rapide (2.3 GB)
docker exec -it ollama ollama pull phi3:mini
```

## Test de Performance

```bash
# Tester la vitesse
time docker exec -it ollama ollama run llama3.2 "Réponds OK"
```

Devrait prendre **< 30 secondes** au lieu de 5 minutes.

## Mise à Jour de la Configuration

Changez dans `.env` :
```env
LOCAL_AI_MODEL=llama3.2
```

ou

```env
LOCAL_AI_MODEL=gemma:2b
```

## Redémarrer le Backend

```bash
taskkill /F /IM python.exe
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Comparaison des Modèles

| Modèle | Taille | Vitesse | Qualité | Recommandation |
|--------|--------|---------|---------|----------------|
| llama3.1 | 4.9 GB | ❌ Très lent (5+ min) | ⭐⭐⭐⭐⭐ | GPU seulement |
| llama3.2 | 2.0 GB | ✅ Rapide (20-30s) | ⭐⭐⭐⭐ | **RECOMMANDÉ** |
| gemma:2b | 1.4 GB | ✅ Très rapide (10-15s) | ⭐⭐⭐ | Dev/Test |
| phi3:mini | 2.3 GB | ✅ Rapide (15-25s) | ⭐⭐⭐⭐ | Bon en code |

## Test Après Changement

```bash
cd backend
python test_generation_simple.py
```

Devrait maintenant prendre **< 30 secondes**.

