# 🚀 Démarrage Rapide - Interface Administrateur

## En 3 étapes simples

### 1️⃣ Démarrer le Backend

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**✅ Vérifiez que vous voyez :**
```
============================================================
✓ Compte administrateur cree avec succes!
============================================================
  Email: admin@smarthire.com
  Mot de passe: Admin@2025
============================================================
```

### 2️⃣ Démarrer le Frontend

```bash
# Dans un autre terminal
npm run dev
```

### 3️⃣ Se Connecter

1. Ouvrez : **http://localhost:3000/auth**
2. Entrez :
   - Email : `admin@smarthire.com`
   - Mot de passe : `Admin@2025`
3. Cliquez sur **"Se connecter"**

**🎉 Vous serez automatiquement redirigé vers `/admin` !**

## 🎯 C'est tout !

Vous avez maintenant accès à :
- Dashboard avec statistiques
- Gestion des utilisateurs
- Journal d'activité
- Paramètres système

---

📖 Pour plus de détails, voir [ADMIN_LOGIN.md](ADMIN_LOGIN.md)

