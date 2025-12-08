# 🔧 Configuration de l'API

## ✅ Problème Corrigé

Tous les endpoints ont été mis à jour pour utiliser le **bon port (8000)** et la **bonne structure d'URL** :

### Changements effectués :

| Fichier | Ancien | Nouveau |
|---------|--------|---------|
| `contexts/AuthContext.tsx` | `http://localhost:8080/api/auth/...` | `http://localhost:8000/api/v1/...` |
| `app/dashboard/page.tsx` | `http://localhost:8080/api/cvs/...` | `http://localhost:8000/api/v1/cvs/...` |
| `app/dashboard/profil/page.tsx` | `http://localhost:8080/api/...` | `http://localhost:8000/api/v1/...` |
| `components/layouts/DashboardLayout.tsx` | `http://localhost:8080/...` | `http://localhost:8000/...` |

---

## 🎯 Configuration Centralisée

Un nouveau fichier `lib/config.ts` a été créé pour centraliser toutes les URLs :

```typescript
import { API_ENDPOINTS } from '@/lib/config'

// Utiliser les endpoints configurés
const response = await fetch(API_ENDPOINTS.AUTH.LOGIN, {
  method: 'POST',
  // ...
})
```

### Avantages :
- ✅ **Un seul endroit** pour changer l'URL de l'API
- ✅ **Évite les erreurs** de port ou de path
- ✅ **Facilite le passage en production**

---

## 🚀 Utilisation

### 1. Créer un fichier `.env.local` (optionnel)

```bash
# À la racine du projet
touch .env.local
```

Contenu :
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 2. Redémarrer le serveur Frontend

```bash
# Arrêter le serveur (Ctrl+C)
# Puis redémarrer
npm run dev
```

---

## 🔄 Migration vers la Config Centralisée (Recommandé)

Pour utiliser la nouvelle configuration centralisée, remplacez :

```typescript
// ❌ ANCIEN (hardcodé)
const response = await fetch("http://localhost:8000/api/v1/auth/login", {
  // ...
})
```

Par :

```typescript
// ✅ NOUVEAU (centralisé)
import { API_ENDPOINTS } from '@/lib/config'

const response = await fetch(API_ENDPOINTS.AUTH.LOGIN, {
  // ...
})
```

---

## 📊 Endpoints Disponibles

Voir `lib/config.ts` pour la liste complète :

### Auth
- `API_ENDPOINTS.AUTH.LOGIN`
- `API_ENDPOINTS.AUTH.REGISTER`
- `API_ENDPOINTS.AUTH.ME`

### Users
- `API_ENDPOINTS.USERS.PROFILE`
- `API_ENDPOINTS.USERS.PHOTO`

### CVs
- `API_ENDPOINTS.CVS.UPLOAD`
- `API_ENDPOINTS.CVS.UPDATE(id)`
- `API_ENDPOINTS.CVS.DELETE(id)`

### Jobs
- `API_ENDPOINTS.JOBS.LIST`
- `API_ENDPOINTS.JOBS.SEARCH`

---

## 🐛 Troubleshooting

### Erreur "Failed to fetch"

**Causes possibles :**
1. Le backend n'est pas démarré
2. Le port est incorrect
3. CORS n'est pas configuré

**Solutions :**

#### 1. Vérifier que le backend tourne
```bash
# Terminal 1
cd backend
python -m uvicorn app.main:app --reload

# Devrait afficher :
# INFO: Uvicorn running on http://127.0.0.1:8000
```

#### 2. Tester l'API directement
```bash
# Dans un navigateur ou avec curl
http://localhost:8000/docs

# Devrait afficher la documentation Swagger
```

#### 3. Vérifier les logs du backend
```bash
# Dans le terminal du backend, vous devriez voir :
INFO:     127.0.0.1:XXXXX - "POST /api/v1/auth/login HTTP/1.1" 200 OK
```

### Erreur CORS

Si vous voyez une erreur CORS, vérifiez dans `backend/app/main.py` :

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## ✅ Checklist de Démarrage

- [x] Tous les ports corrigés (8080 → 8000)
- [x] Structure d'URL mise à jour (`/api/v1/...`)
- [x] Configuration centralisée créée (`lib/config.ts`)
- [ ] Backend démarré sur le port 8000
- [ ] Frontend démarré sur le port 3000
- [ ] Test de connexion réussi

---

## 🎉 Commandes de Démarrage

### Terminal 1 : Backend
```bash
cd backend
python -m uvicorn app.main:app --reload
```

### Terminal 2 : Frontend
```bash
npm run dev
```

### Tester
```bash
# Ouvrir dans le navigateur
http://localhost:3000
```

**L'authentification devrait maintenant fonctionner ! 🚀**

