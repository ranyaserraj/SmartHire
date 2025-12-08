# 🚀 Démarrage Rapide - Correction Auth

## ✅ Problème Corrigé

Le backend crashait à cause d'une erreur Pydantic 2.x avec les configurations.

**Corrigé** : Fichier `backend/app/config.py` mis à jour pour accepter les champs extras.

---

## 🔥 REDÉMARRER MAINTENANT

### 1. **Arrêter le Backend** (Ctrl+C)

Dans le terminal backend, appuyez sur `Ctrl+C` pour arrêter le serveur qui plante.

### 2. **Redémarrer le Backend**

```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Vous devriez voir** :
```
🚀 Initialisation CV Extractor V3...
✅ 2685 compétences chargées
Creating database tables...
✓ Database tables created

==================================================
🚀 SmartHire API Started
==================================================
📚 Documentation: http://localhost:8000/docs
==================================================

INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Application startup complete.
```

### 3. **Vérifier que ça fonctionne**

```bash
# Ouvrir dans un navigateur
http://localhost:8000/docs
```

Vous devriez voir la documentation Swagger avec tous les endpoints `/api/v1/...`

---

## 📝 Tester l'Authentification

### 1. Créer un Compte

Via l'interface web (`http://localhost:3000`) :
- Cliquer sur "S'inscrire"
- Remplir :
  - Prénom: Ahmed
  - Nom: Serraj Andaloussi
  - Email: ahmed@gmail.com
  - Mot de passe: ......
  - Photo: (optionnel)
- Cliquer sur "Création du compte..."

### 2. Se Connecter

- Email: ahmed@gmail.com
- Mot de passe: ......
- Cliquer sur "Se connecter"

---

## 🐛 Si Problème Persiste

### Erreur: Base de données

**Symptôme**: `could not connect to server`

**Solution**:
```bash
# Vérifier que PostgreSQL tourne
# Windows: Services → PostgreSQL
# Ou installer PostgreSQL si pas installé

# OU utiliser SQLite (plus simple)
```

**Pour SQLite**, modifiez `backend/app/config.py` ligne 8:
```python
DATABASE_URL: str = "sqlite:///./smarthire.db"
```

Puis redémarrez.

### Erreur: Module not found

**Solution**:
```bash
cd backend
pip install -r requirements.txt
```

---

## 📊 Checklist

- [ ] Backend démarre sans erreur
- [ ] Peut voir http://localhost:8000/docs
- [ ] Frontend sur http://localhost:3000
- [ ] Peut créer un compte
- [ ] Peut se connecter

---

## 🎯 Commandes Résumées

```bash
# Terminal 1 : Backend
cd backend
python -m uvicorn app.main:app --reload

# Terminal 2 : Frontend
npm run dev

# Terminal 3 : Tester
curl http://localhost:8000/docs
```

**Tout devrait fonctionner maintenant ! 🚀**

