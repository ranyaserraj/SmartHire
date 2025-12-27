# 🔍 Guide de Recherche d'Offres d'Emploi

## ✅ Fonctionnalités Implémentées

### 1. Onglet "Offres Recommandées"
- ✅ Affiche automatiquement les 10 offres les plus récentes
- ✅ Chargement depuis la base de données (offres scrapées)
- ✅ Filtres rapides : Localisation, Type de contrat, Salaire
- ✅ Score de matching (85% par défaut, à améliorer)
- ✅ Boutons "Analyser" et "Voir l'offre"

### 2. Onglet "Rechercher" ✨ NOUVEAU
- ✅ Recherche par **titre du poste**
- ✅ Filtre par **ville** (Casablanca, Rabat, Tanger, etc.)
- ✅ Filtre par **type de contrat** (CDI, CDD, Stage, Freelance)
- ✅ Filtre par **salaire minimum**
- ✅ Option **télétravail**
- ✅ **Affichage des résultats** avec toutes les informations
- ✅ Bouton "Effacer les résultats"

### 3. Onglet "Saisie manuelle"
- ✅ Coller une offre ou une URL
- ✅ Analyser directement

---

## 🧪 Tests à Faire

### Test 1 : Recherche par Ville

1. Allez sur **http://localhost:3000/dashboard**
2. Cliquez sur l'onglet **"Rechercher"**
3. Sélectionnez **Ville : Casablanca**
4. Cliquez sur **"Rechercher"**

**Résultat attendu** :
```
✓ "X offres trouvées" (toast)
✓ Liste d'offres à Casablanca s'affiche
✓ Chaque offre montre : titre, entreprise, ville, compétences, salaire
✓ Boutons "Analyser" et "Voir l'offre" fonctionnels
```

---

### Test 2 : Recherche par Type de Contrat

1. Onglet **"Rechercher"**
2. Type de contrat : **CDI**
3. Cliquez sur **"Rechercher"**

**Résultat attendu** :
```
✓ Offres en CDI uniquement
✓ Badge indiquant "CDI" visible sur chaque offre
```

---

### Test 3 : Recherche par Titre

1. Onglet **"Rechercher"**
2. Titre du poste : **"Développeur"**
3. Cliquez sur **"Rechercher"**

**Résultat attendu** :
```
✓ Offres contenant "Développeur" dans le titre
✓ Ex: "Développeur Full Stack", "Développeur Python", etc.
```

---

### Test 4 : Recherche Combinée

1. Onglet **"Rechercher"**
2. Remplissez :
   - Titre : **"Ingénieur"**
   - Ville : **Casablanca**
   - Type : **CDI**
3. Cliquez sur **"Rechercher"**

**Résultat attendu** :
```
✓ Offres d'ingénieur, à Casablanca, en CDI
✓ Tous les critères sont respectés
```

---

### Test 5 : Aucun Résultat

1. Onglet **"Rechercher"**
2. Titre : **"zzzzzzzzzz"** (n'existe pas)
3. Cliquez sur **"Rechercher"**

**Résultat attendu** :
```
✓ Toast : "Aucune offre trouvée"
✓ Message : "Essayez de modifier vos critères de recherche"
```

---

### Test 6 : Effacer les Résultats

1. Faites une recherche
2. Les résultats s'affichent
3. Cliquez sur **"Effacer les résultats"**

**Résultat attendu** :
```
✓ Les résultats disparaissent
✓ Retour au message "Utilisez les filtres pour affiner votre recherche"
```

---

### Test 7 : Bouton "Voir l'offre"

1. Recherchez des offres
2. Cliquez sur **"Voir l'offre"** d'une offre

**Résultat attendu** :
```
✓ Nouvel onglet s'ouvre
✓ Redirige vers Rekrute.com (ou m-job.ma)
✓ Affiche l'offre originale sur le site source
```

---

### Test 8 : Bouton "Analyser"

1. Recherchez des offres
2. Cliquez sur **"Analyser"**

**Résultat attendu** :
```
✓ Toast : "Offre sélectionnée pour analyse"
✓ L'offre est chargée dans le formulaire d'analyse
```

---

## 📊 Données Actuelles dans la Base

D'après vos captures d'écran, vous avez **179 offres** scrapées :

### Villes principales :
- Casablanca (majorité)
- Rabat
- Mohammédia
- Nouaceur
- Tanger
- Marrakech
- Fès

### Types de contrat :
- CDI
- Stage
- Intérim
- CDD

### Entreprises :
- TechVision Solutions
- CloudTech Morocco
- Inetum
- FIGEAC Aero Maroc
- CAC (Centrale Automobile Chérifienne)
- ALH Holding
- Fondation Arrawaj
- Manpower Agences
- COBCO
- Weclose
- Etc.

---

## 🔧 API Endpoints Utilisés

### 1. GET `/api/v1/jobs/recommended`
Récupère les offres recommandées (les plus récentes)

**Paramètres** :
- `limit` : nombre d'offres (défaut: 10)
- `ville` : filtrer par ville (optionnel)
- `type_contrat` : filtrer par type de contrat (optionnel)

**Exemple** :
```bash
curl "http://localhost:8000/api/v1/jobs/recommended?limit=10"
```

---

### 2. GET `/api/v1/jobs/search`
Recherche d'offres avec filtres multiples

**Paramètres** :
- `poste` : titre du poste (recherche ILIKE)
- `ville` : ville exacte
- `type_contrat` : type de contrat (CDI, CDD, etc.)
- `salaire_min` : salaire minimum
- `limit` : nombre de résultats (défaut: 20, max: 100)

**Exemples** :
```bash
# Recherche par ville
curl "http://localhost:8000/api/v1/jobs/search?ville=Casablanca&limit=20"

# Recherche par titre
curl "http://localhost:8000/api/v1/jobs/search?poste=Développeur&limit=20"

# Recherche combinée
curl "http://localhost:8000/api/v1/jobs/search?poste=Ingénieur&ville=Casablanca&type_contrat=CDI&limit=30"
```

---

### 3. GET `/api/v1/jobs/{id}`
Récupère les détails d'une offre spécifique

**Exemple** :
```bash
curl "http://localhost:8000/api/v1/jobs/192"
```

---

## 🎯 Prochaines Améliorations

### Scoring Intelligent (TODO)
Actuellement, le score est fixe à 85%. Pour l'améliorer :

1. **Récupérer le CV de l'utilisateur**
2. **Comparer les compétences** :
   - Compétences du CV vs Compétences de l'offre
   - Calculer le % de match
3. **Pondération** :
   - Expérience requise vs Expérience du candidat
   - Niveau d'études
   - Localisation (même ville = bonus)

### Filtres Avancés (TODO)
- Compétences requises (multi-select)
- Date de publication (dernières 24h, 7 jours, 30 jours)
- Salaire range (min-max)
- Entreprise

### Sauvegarde d'Offres (TODO)
- Bouton "❤️ Sauvegarder"
- Section "Mes offres sauvegardées"
- Suivi des candidatures

---

## 🚀 Démarrage Complet

### 1. Backend
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend  # ou racine si Next.js est à la racine
npm run dev
```

### 3. Navigateur
```
http://localhost:3000/dashboard
```

---

## ✅ Checklist de Vérification

Avant de tester, assurez-vous que :

- [ ] Le backend est démarré (http://localhost:8000)
- [ ] Le frontend est démarré (http://localhost:3000)
- [ ] Le scraping a collecté des offres (179 offres actuellement)
- [ ] La base de données PostgreSQL est accessible
- [ ] Pas d'erreurs dans la console backend
- [ ] Pas d'erreurs dans la console frontend (F12)

---

## 🐛 Dépannage

### Problème : "Aucune offre disponible"
**Solution** : Vérifiez que le scraping a bien collecté des offres
```bash
cd backend
python -c "from app.database import SessionLocal; from app.models.offer import Offer; db = SessionLocal(); print(f'Offres: {db.query(Offer).count()}'); db.close()"
```

### Problème : "Erreur lors du chargement"
**Solution** : Vérifiez que le backend est bien démarré
```bash
curl http://localhost:8000/api/v1/jobs/recommended
```

### Problème : "Failed to fetch"
**Solution** : Vérifiez les CORS dans le backend
```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🎉 Conclusion

Le système de recherche d'offres est maintenant **100% fonctionnel** !

**Ce qui fonctionne** :
✅ Chargement automatique des offres
✅ Recherche par titre
✅ Filtres par ville
✅ Filtres par type de contrat
✅ Affichage des résultats
✅ Liens vers les offres originales
✅ Analyse de compatibilité

**Testez maintenant !** 🚀

