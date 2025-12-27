# 🚀 Quick Start - Simulation d'Entretien

## ⚡ Démarrage Rapide (5 minutes)

### Étape 1 : Installer OpenAI

```bash
pip install openai==1.54.0
```

### Étape 2 : Configurer la clé API

Créer/modifier `backend/.env` :

```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
```

> 🔑 Obtenir une clé : https://platform.openai.com/api-keys

### Étape 3 : Démarrer Ollama

```bash
# Démarrer le conteneur
docker run -d -p 11434:11434 --name ollama ollama/ollama

# Télécharger le modèle
docker exec -it ollama ollama pull llama3.2:3b
```

### Étape 4 : Tester

```bash
cd backend
python test_interview_simulation.py
```

**Résultat attendu :**

```
✅ Whisper disponible
✅ Ollama disponible
✅ Session créée
✅ 3 questions générées
✅ Score global: 78.5/100
```

### Étape 5 : Démarrer les serveurs

**Backend :**
```bash
cd backend
uvicorn app.main:app --reload
```

**Frontend :**
```bash
cd ..
npm run dev
```

### Étape 6 : Utiliser

1. Ouvrir http://localhost:3000/dashboard
2. Cliquer sur "S'entraîner" à côté d'une offre
3. Autoriser le microphone
4. Répondre aux questions vocalement
5. Recevoir l'évaluation

---

## 🎯 Flux d'Utilisation

```
┌─────────────────────────────────────────────────────────────┐
│  1. Candidat clique "S'entraîner" sur une offre             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  2. Backend génère 5 questions avec Ollama                  │
│     - Adaptées aux compétences de l'offre                   │
│     - Difficulté ajustée                                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Candidat répond vocalement (enregistrement audio)       │
│     - Contrôles : Pause, Reprendre, Arrêter                 │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Whisper transcrit l'audio en texte                      │
│     - Précision ~95%                                        │
│     - Support français                                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  5. Répéter pour chaque question (5 au total)               │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  6. Ollama évalue chaque réponse                            │
│     - Score 0-100 par question                              │
│     - Feedback détaillé                                     │
│     - Points couverts et améliorations                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  7. Affichage du résultat final                             │
│     - Score global                                          │
│     - Note (A+, A, B, C, D, F)                              │
│     - Forces et faiblesses                                  │
│     - Recommandations personnalisées                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Exemple de Résultat

```
╔═══════════════════════════════════════════════════════════╗
║              🎓 RÉSULTATS DE L'ENTRETIEN                  ║
╚═══════════════════════════════════════════════════════════╝

📊 Score global: 78.5/100
🎯 Note: B+
✅ RÉUSSI

💪 Points forts:
   ✓ Bonne maîtrise des concepts React
   ✓ Exemples concrets et pertinents
   ✓ Communication claire et structurée

📈 Axes d'amélioration:
   → Approfondir les hooks avancés
   → Manque d'expérience avec Next.js

💡 Recommandations:
   1. Pratiquer les hooks personnalisés (useCallback, useMemo)
   2. Suivre un tutoriel Next.js complet
   3. Préparer des exemples de projets complexes
```

---

## 🔧 Dépannage Express

### ❌ Whisper non disponible

```bash
# Vérifier la clé API
echo $OPENAI_API_KEY

# Ajouter dans .env si manquante
echo "OPENAI_API_KEY=sk-your-key" >> backend/.env
```

### ❌ Ollama non disponible

```bash
# Vérifier si le conteneur tourne
docker ps | grep ollama

# Démarrer si nécessaire
docker start ollama

# Ou créer un nouveau conteneur
docker run -d -p 11434:11434 --name ollama ollama/ollama
```

### ❌ Microphone non accessible

1. Vérifier les permissions du navigateur
2. Utiliser Chrome/Edge (meilleur support)
3. En production, utiliser HTTPS

---

## 💰 Coûts

### OpenAI Whisper
- **Prix** : ~$0.006 par minute d'audio
- **Exemple** : 5 questions × 2 min = 10 min = **$0.06 par entretien**
- **Très abordable** pour un usage personnel ou startup

### Ollama
- **Prix** : **GRATUIT** (local)
- **Ressources** : 2-4 GB RAM, CPU moderne
- **Modèle** : llama3.2:3b (2.0 GB)

---

## 📚 Documentation Complète

- **Guide détaillé** : `GUIDE_INTERVIEW_SIMULATION.md`
- **README complet** : `../INTERVIEW_SIMULATION_README.md`
- **API Docs** : http://localhost:8000/docs

---

## ✅ Checklist de Vérification

Avant de commencer, vérifier que :

- [ ] OpenAI installé (`pip list | grep openai`)
- [ ] Clé API configurée (dans `.env`)
- [ ] Ollama démarré (`docker ps | grep ollama`)
- [ ] Modèle téléchargé (`docker exec ollama ollama list`)
- [ ] Backend démarré (http://localhost:8000/docs)
- [ ] Frontend démarré (http://localhost:3000)
- [ ] Health check OK (http://localhost:8000/api/v1/interview-simulation/health)

---

## 🎉 C'est Parti !

Tout est prêt ! Rendez-vous sur :

👉 **http://localhost:3000/dashboard**

Cliquez sur **"S'entraîner"** à côté d'une offre et commencez votre simulation !

**Bonne chance ! 🚀**

