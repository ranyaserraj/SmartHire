# 🌟 Système de Favoris - Documentation

## Vue d'ensemble

Le système de favoris permet aux candidats de sauvegarder les offres d'emploi qui les intéressent pour y accéder rapidement plus tard. Cette fonctionnalité améliore l'expérience utilisateur en facilitant la gestion des offres pertinentes.

## 🎯 Fonctionnalités

### 1. Ajouter/Retirer des Favoris
- **Icône cœur** sur chaque offre d'emploi (pages Recommandées et Recherche)
- **Toggle rapide** : cliquer sur l'icône pour ajouter/retirer instantanément
- **Feedback visuel** : 
  - Cœur rouge rempli = offre favorite
  - Cœur gris vide = offre non favorite
- **Animation** au survol pour une meilleure interaction

### 2. Page Favoris Dédiée
- **Accès via le menu** : Icône cœur dans la barre latérale
- **Vue complète** : Toutes les offres favorites avec leurs détails
- **Actions disponibles** :
  - S'entraîner (interview simulation)
  - Analyser (matching CV-offre)
  - Voir l'offre (lien externe)
  - Retirer des favoris (icône poubelle)
- **Date d'ajout** affichée pour chaque offre

### 3. Compteur de Favoris
- **Badge de popularité** : Affiche le nombre d'utilisateurs ayant mis l'offre en favoris
- **Visible uniquement si > 0** : Ne s'affiche que si au moins un utilisateur a favori l'offre
- **Mise à jour automatique** : S'incrémente/décrémente en temps réel
- **Indicateur social** : Aide à identifier les offres populaires

### 4. Notifications
- Toast de confirmation lors de l'ajout
- Toast d'information lors du retrait
- Message d'erreur en cas de problème

## 🛠️ Architecture Technique

### Backend

#### Modèle de Données (`backend/app/models/favorite.py`)
```python
class Favorite(Base):
    id: int (Primary Key)
    user_id: int (Foreign Key → users.id)
    job_offer_id: int (Foreign Key → scraped_offers.id)
    created_at: datetime
    
    # Contrainte unique pour éviter les doublons
    UNIQUE(user_id, job_offer_id)
```

#### Champ dans ScrapedOffer (`backend/app/models/offer.py`)
```python
class ScrapedOffer(Base):
    ...
    favoris_count: int (default=0)  # Nombre d'utilisateurs ayant mis l'offre en favoris
    ...
```

**Fonctionnement :**
- Quand un utilisateur ajoute une offre aux favoris → `favoris_count` s'incrémente de 1
- Quand un utilisateur retire une offre des favoris → `favoris_count` se décrémente de 1
- Ce compteur permet d'afficher la popularité des offres

#### API Endpoints (`backend/app/api/v1/endpoints/favorites.py`)
- `POST /api/v1/favorites/toggle/{job_offer_id}` - Ajouter/retirer un favori
- `GET /api/v1/favorites` - Liste des favoris de l'utilisateur
- `GET /api/v1/favorites/check/{job_offer_id}` - Vérifier si une offre est favorite
- `DELETE /api/v1/favorites/{job_offer_id}` - Retirer un favori
- `GET /api/v1/favorites/count` - Nombre de favoris

#### Schémas Pydantic (`backend/app/schemas/favorite.py`)
- `FavoriteCreate` : Créer un favori
- `FavoriteResponse` : Réponse avec détails du favori
- `FavoriteToggleResponse` : Réponse du toggle

### Frontend

#### Composants Modifiés
1. **`components/dashboard/job-search-tabs.tsx`**
   - Icône cœur ajoutée sur chaque offre
   - Gestion de l'état des favoris
   - Fonction `toggleFavorite()`
   - Chargement des favoris au montage

2. **`components/layouts/DashboardLayout.tsx`**
   - Nouvel élément "Favoris" dans le menu
   - Icône cœur pour navigation

#### Nouvelle Page
**`app/dashboard/favorites/page.tsx`**
- Affichage de toutes les offres favorites
- Suppression individuelle possible
- Actions complètes sur chaque offre
- Message si aucun favori

#### Configuration API (`lib/config.ts`)
```typescript
FAVORITES: {
  LIST: `${API_URL}/favorites`,
  TOGGLE: (jobOfferId: number) => `${API_URL}/favorites/toggle/${jobOfferId}`,
  CHECK: (jobOfferId: number) => `${API_URL}/favorites/check/${jobOfferId}`,
  DELETE: (jobOfferId: number) => `${API_URL}/favorites/${jobOfferId}`,
  COUNT: `${API_URL}/favorites/count`,
}
```

## 🗄️ Base de Données

### Migration SQL
```sql
-- Script: backend/migrations/006_add_favorites_table.sql

CREATE TABLE favorites (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_offer_id INTEGER NOT NULL REFERENCES scraped_offers(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_user_job_favorite UNIQUE (user_id, job_offer_id)
);

-- Index pour performances
CREATE INDEX idx_favorites_user_id ON favorites(user_id);
CREATE INDEX idx_favorites_job_offer_id ON favorites(job_offer_id);
CREATE INDEX idx_favorites_created_at ON favorites(created_at);
```

### Relations
- **CASCADE DELETE** : Si un utilisateur ou une offre est supprimé, les favoris associés sont automatiquement supprimés
- **UNIQUE CONSTRAINT** : Un utilisateur ne peut ajouter la même offre qu'une seule fois

## 📱 Interface Utilisateur

### Emplacement des Favoris
1. **Menu latéral** : Accès direct via l'icône cœur
2. **Offres recommandées** : Icône cœur à côté du titre
3. **Résultats de recherche** : Icône cœur sur chaque offre
4. **Page dédiée** : `/dashboard/favorites`

### Workflow Utilisateur
1. Parcourir les offres (Dashboard ou Recherche)
2. Cliquer sur l'icône cœur pour sauvegarder
3. Accéder aux favoris via le menu
4. Gérer ses favoris (analyser, s'entraîner, supprimer)

## 🔐 Sécurité

- **Authentification requise** : Toutes les routes nécessitent un token JWT
- **Isolation des données** : Chaque utilisateur ne voit que ses propres favoris
- **Validation** : Vérification de l'existence de l'offre avant ajout

## 🚀 Utilisation

### Pour l'utilisateur
1. Naviguer vers le Dashboard
2. Cliquer sur l'icône ❤️ sur une offre intéressante
3. L'offre est ajoutée aux favoris instantanément
4. Accéder aux favoris via le menu latéral

### Pour le développeur
```typescript
// Charger les favoris
const response = await fetch(API_ENDPOINTS.FAVORITES.LIST, {
  headers: { 'Authorization': `Bearer ${token}` }
})

// Toggle un favori
const response = await fetch(API_ENDPOINTS.FAVORITES.TOGGLE(offerId), {
  method: 'POST',
  headers: { 
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  }
})
```

## 📊 Améliorations Futures Possibles

1. **Statistiques** : Nombre de favoris par catégorie/ville
2. **Export** : Exporter la liste des favoris en PDF
3. **Partage** : Partager une sélection de favoris
4. **Collections** : Organiser les favoris en dossiers/catégories
5. **Notifications** : Alertes si une offre favorite expire bientôt
6. **Tri et filtres** : Trier les favoris par date, match score, etc.

## ✅ Tests

### Tests Manuels
- [x] Ajouter une offre aux favoris
- [x] Retirer une offre des favoris
- [x] Afficher la liste des favoris
- [x] Vérifier la persistance après rafraîchissement
- [x] Supprimer un favori depuis la page dédiée
- [x] Naviguer vers les actions (interview, matching, voir offre)

### Points de Test
- Authentification requise
- Doublons impossibles
- Cascade delete fonctionnel
- Performance avec beaucoup de favoris

## 📝 Notes

- La table `favorites` est créée automatiquement via SQLAlchemy
- Les favoris sont chargés au montage du composant pour une expérience fluide
- L'icône cœur change instantanément pour un feedback immédiat
- Les favoris sont triés par date d'ajout (plus récents en premier)

