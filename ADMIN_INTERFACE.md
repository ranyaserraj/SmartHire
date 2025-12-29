# Interface Administrateur - SmartHire

## Vue d'ensemble

L'interface administrateur permet aux utilisateurs ayant le rôle `admin` de gérer la plateforme SmartHire, incluant la gestion des utilisateurs, la visualisation des statistiques globales, et le suivi des activités.

## Accès

### Création d'un compte admin

Un compte administrateur par défaut est créé lors de la migration SQL :

```
Email: admin@smarthire.com
Mot de passe: Admin@2025
```

**⚠️ IMPORTANT :** Changez le mot de passe par défaut en production !

### Connexion

1. Accédez à la page de connexion : `http://localhost:3000/auth`
2. Connectez-vous avec les identifiants admin
3. Vous serez automatiquement redirigé vers `/admin` au lieu de `/dashboard`

## Fonctionnalités

### 1. Dashboard Admin (`/admin`)

**Statistiques globales :**
- Nombre total d'utilisateurs et utilisateurs actifs
- Nombre de CVs uploadés
- Nombre d'entretiens réalisés
- Nombre de matchings effectués
- Nombre d'offres d'emploi disponibles
- Nombre de favoris
- Statistiques mensuelles (nouveaux utilisateurs, entretiens, matchings)

**Visualisations :**
- **Graphique en barres** : Activité du mois en cours
- **Graphique circulaire** : Distribution des activités (CVs, entretiens, matchings, favoris)

**Activité récente :**
- Liste des 20 dernières activités (entretiens et matchings)
- Informations sur l'utilisateur, l'action, et le score obtenu

### 2. Gestion des Utilisateurs (`/admin/users`)

**Liste des utilisateurs :**
- Tableau complet avec pagination (20 utilisateurs par page)
- Informations : nom, prénom, email, rôle, statut, nombre de CVs, nombre d'entretiens
- **Bouton "Ajouter un utilisateur"** : Créer de nouveaux comptes utilisateur

**Filtres disponibles :**
- **Recherche** : par nom, prénom ou email
- **Rôle** : Tous, Candidats, Admins
- **Statut** : Tous, Actifs, Inactifs

**Actions rapides :**
- **👁️ Voir** : Accéder aux détails complets de l'utilisateur
- **✓/✗ Activer/Désactiver** : Basculer le statut actif/inactif d'un compte

**Création d'utilisateur :**
- Modal intuitif pour créer un nouveau compte
- Champs : prénom, nom, email, mot de passe, téléphone, ville, rôle, statut
- Validation automatique des données
- Hachage sécurisé du mot de passe

### 3. Détails Utilisateur (`/admin/users/[id]`)

**Informations affichées :**

**Statistiques :**
- Nombre de CVs
- Nombre d'entretiens réalisés
- Nombre de matchings effectués
- Nombre de favoris

**Informations personnelles :**
- Prénom, nom, email, téléphone, ville

**Informations du compte :**
- Rôle (candidat/admin)
- Statut (actif/inactif)
- Date d'inscription
- Dernière mise à jour

**Préférences d'emploi :**
- Salaire minimum
- Type de contrat préféré
- Secteur d'activité
- Accepte le télétravail

**Actions disponibles :**
- **Modifier** : Éditer les informations de l'utilisateur
- **Activer/Désactiver** : Basculer le statut du compte

### 4. Activité de la Plateforme (`/admin/activity`)

- Liste détaillée de toutes les activités récentes (jusqu'à 50)
- Informations : utilisateur, type d'activité, action, détails, date et heure
- Filtrage par type (entretiens, matchings)

### 5. Paramètres (`/admin/settings`)

Page de configuration pour les fonctionnalités futures :
- Paramètres généraux
- Base de données
- Sécurité
- Notifications

## Architecture Backend

### Modèle de données

**Table `users` - Nouveaux champs :**
```sql
role VARCHAR(20) DEFAULT 'candidat' CHECK (role IN ('candidat', 'admin'))
is_active BOOLEAN DEFAULT true
```

### Endpoints API

**Base URL :** `/api/v1/admin`

**Protection :** Tous les endpoints nécessitent :
1. Un token JWT valide (`Authorization: Bearer <token>`)
2. Le rôle `admin` (vérifié par le middleware `get_current_admin_user`)

**Endpoints disponibles :**

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/stats` | Statistiques globales du système |
| GET | `/users` | Liste des utilisateurs (avec pagination et filtres) |
| POST | `/users` | Créer un nouvel utilisateur |
| GET | `/users/{user_id}` | Détails complets d'un utilisateur |
| PUT | `/users/{user_id}` | Mettre à jour un utilisateur |
| DELETE | `/users/{user_id}` | Désactiver un utilisateur (soft delete) |
| GET | `/users/{user_id}/activity` | Résumé d'activité d'un utilisateur |
| GET | `/activity/recent` | Activités récentes du système |
| GET | `/users/count/by-role` | Nombre d'utilisateurs par rôle |
| GET | `/users/count/by-status` | Nombre d'utilisateurs par statut |

### Schémas Pydantic

**Définis dans :** `backend/app/schemas/admin.py`

- `UserDetail` : Détails complets d'un utilisateur avec statistiques
- `UserListItem` : Item de liste d'utilisateurs
- `UserCreate` : Création d'un nouvel utilisateur (email, password, nom, prenom, téléphone, ville, rôle, statut)
- `UserUpdate` : Mise à jour d'un utilisateur
- `SystemStats` : Statistiques globales du système
- `ActivityLog` : Journal d'activité
- `UserActivitySummary` : Résumé d'activité d'un utilisateur

### Middleware d'authentification

**Défini dans :** `backend/app/core/deps.py`

```python
def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user and verify they have admin role"""
    if getattr(current_user, 'role', 'candidat') != 'admin':
        raise HTTPException(
            status_code=403,
            detail="Access forbidden. Admin privileges required."
        )
    return current_user
```

## Architecture Frontend

### Layout Admin

**Fichier :** `app/admin/layout.tsx`

**Caractéristiques :**
- Sidebar avec navigation (Dashboard, Utilisateurs, Activité, Paramètres)
- Vérification automatique du rôle admin au chargement
- Redirection vers `/dashboard` si non-admin
- Menu de déconnexion

### Pages Admin

| Route | Fichier | Description |
|-------|---------|-------------|
| `/admin` | `app/admin/page.tsx` | Dashboard avec statistiques |
| `/admin/users` | `app/admin/users/page.tsx` | Liste des utilisateurs |
| `/admin/users/[id]` | `app/admin/users/[id]/page.tsx` | Détails utilisateur |
| `/admin/activity` | `app/admin/activity/page.tsx` | Activité de la plateforme |
| `/admin/settings` | `app/admin/settings/page.tsx` | Paramètres |

### Composants utilisés

- **Shadcn/UI** : Card, Button, Input, Badge, Label, Select
- **Lucide React** : Icônes
- **Recharts** : Graphiques (BarChart, PieChart)

## Sécurité

### Protections mises en place

1. **Authentification requise** : Token JWT obligatoire
2. **Vérification du rôle** : Middleware `get_current_admin_user`
3. **Vérification du statut** : Comptes inactifs ne peuvent pas se connecter
4. **Protection contre l'auto-modification** : Un admin ne peut pas se désactiver ou se supprimer lui-même
5. **Soft delete** : Les comptes ne sont jamais supprimés, seulement désactivés

### Bonnes pratiques

- Changez le mot de passe admin par défaut
- Limitez le nombre de comptes admin
- Surveillez régulièrement l'activité via `/admin/activity`
- Désactivez les comptes inactifs ou suspects

## Installation et Configuration

### ✨ Initialisation Automatique

L'interface administrateur s'initialise **automatiquement** au démarrage du backend !

Le système :
- ✅ Ajoute automatiquement les colonnes `role` et `is_active` à la table `users`
- ✅ Crée automatiquement le compte admin par défaut
- ✅ Configure les index pour optimiser les performances

### 1. Démarrer le backend

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Au démarrage, vous verrez :**
```
============================================================
INITIALISATION DU SYSTEME ADMINISTRATEUR
============================================================
✓ Colonne 'role' ajoutee
✓ Colonne 'is_active' ajoutee
✓ Compte administrateur cree avec succes!
============================================================
  Email: admin@smarthire.com
  Mot de passe: Admin@2025
============================================================
```

### 2. Démarrer le frontend

```bash
npm run dev
```

### 3. Tester la connexion admin

1. Accédez à `http://localhost:3000/auth`
2. Connectez-vous avec `admin@smarthire.com` / `Admin@2025`
3. Vous devriez être redirigé vers `/admin`

## Dépannage

### Problème : "Access forbidden. Admin privileges required."

**Cause** : L'utilisateur n'a pas le rôle admin

**Solution** :
```sql
-- Via psql, mettre à jour le rôle d'un utilisateur
UPDATE users SET role = 'admin' WHERE email = 'votre@email.com';
```

### Problème : "Account is inactive"

**Cause** : Le compte est désactivé

**Solution** :
```sql
-- Via psql, réactiver un compte
UPDATE users SET is_active = true WHERE email = 'votre@email.com';
```

### Problème : Redirection vers /dashboard au lieu de /admin

**Cause** : Le rôle n'est pas correctement stocké dans localStorage

**Solution** :
1. Ouvrir la console du navigateur
2. Vérifier `localStorage.getItem('user')`
3. Si `role` n'est pas présent, se déconnecter et se reconnecter

## Évolutions futures

- [ ] Gestion des permissions granulaires (super-admin, modérateur, etc.)
- [ ] Export des données (CSV, Excel)
- [ ] Logs d'audit détaillés
- [ ] Dashboard en temps réel avec WebSockets
- [ ] Notifications pour les admins
- [ ] Paramètres de configuration du système
- [ ] Gestion des offres d'emploi par les admins
- [ ] Modération des CVs et contenus

## Support

Pour toute question ou problème, contactez l'équipe de développement SmartHire.

