# 👤 Créer des Utilisateurs - Interface Admin

## Vue d'ensemble

L'administrateur peut maintenant créer de nouveaux utilisateurs directement depuis l'interface admin, sans avoir besoin d'accéder à la base de données ou à l'API.

## 🎯 Comment créer un utilisateur

### 1. Accéder à l'interface de gestion

1. Connectez-vous en tant qu'admin
2. Naviguez vers **Utilisateurs** (`/admin/users`)
3. Cliquez sur le bouton **"Ajouter un utilisateur"** en haut à droite

### 2. Remplir le formulaire

**Champs obligatoires :**
- **Prénom** : Le prénom de l'utilisateur
- **Nom** : Le nom de famille de l'utilisateur
- **Email** : L'adresse email (doit être unique)
- **Mot de passe** : Le mot de passe initial (minimum 6 caractères)

**Champs optionnels :**
- **Téléphone** : Numéro de téléphone de l'utilisateur
- **Ville** : Ville de résidence ou ville préférée

**Configuration du compte :**
- **Rôle** : 
  - `Candidat` (par défaut) - Accès au dashboard candidat
  - `Admin` - Accès à l'interface d'administration
- **Statut** :
  - `Actif` (par défaut) - Le compte peut se connecter
  - `Inactif` - Le compte ne peut pas se connecter

### 3. Créer le compte

1. Vérifiez que tous les champs obligatoires sont remplis
2. Cliquez sur **"Créer l'utilisateur"**
3. Une confirmation s'affiche si la création est réussie
4. Le nouvel utilisateur apparaît dans la liste

## ✅ Cas d'usage

### Créer un compte candidat

```
Prénom: Mohamed
Nom: ALAMI
Email: mohamed.alami@exemple.com
Mot de passe: MotDePasse123
Téléphone: +212 6 12 34 56 78
Ville: Casablanca
Rôle: Candidat
Statut: Actif
```

L'utilisateur pourra se connecter avec `mohamed.alami@exemple.com` et accéder au dashboard candidat.

### Créer un compte administrateur

```
Prénom: Fatima
Nom: BENALI
Email: fatima.benali@smarthire.com
Mot de passe: AdminSecure@2025
Rôle: Admin
Statut: Actif
```

L'utilisateur pourra se connecter avec `fatima.benali@smarthire.com` et accéder à l'interface admin.

### Créer un compte inactif (à activer plus tard)

```
Prénom: Youssef
Nom: IDRISSI
Email: youssef.idrissi@exemple.com
Mot de passe: TempPassword123
Rôle: Candidat
Statut: Inactif
```

Le compte est créé mais l'utilisateur ne peut pas se connecter tant que le statut n'est pas changé en "Actif".

## 🔒 Sécurité

### Hachage du mot de passe

Le mot de passe est automatiquement **haché avec bcrypt** côté serveur avant d'être stocké dans la base de données. Vous n'avez pas besoin de le hacher manuellement.

### Validation des données

Le backend valide automatiquement :
- ✅ Format d'email valide
- ✅ Unicité de l'email (pas de doublons)
- ✅ Mot de passe non vide
- ✅ Rôle valide (`candidat` ou `admin`)

### Permissions

Seuls les utilisateurs avec le rôle **admin** peuvent créer de nouveaux utilisateurs.

## 🛠️ Architecture technique

### Backend

**Endpoint** : `POST /api/v1/admin/users`

**Schéma de requête** (`UserCreate`) :
```json
{
  "email": "exemple@email.com",
  "password": "motdepasse",
  "nom": "Nom",
  "prenom": "Prenom",
  "telephone": "+212 6XX XX XX XX",
  "ville_preferee": "Casablanca",
  "role": "candidat",
  "is_active": true
}
```

**Schéma de réponse** (`UserDetail`) :
```json
{
  "id": 1,
  "email": "exemple@email.com",
  "nom": "Nom",
  "prenom": "Prenom",
  "telephone": "+212 6XX XX XX XX",
  "ville_preferee": "Casablanca",
  "role": "candidat",
  "is_active": true,
  "created_at": "2025-12-29T10:00:00",
  "updated_at": "2025-12-29T10:00:00",
  "cv_count": 0,
  "interview_count": 0,
  "matching_count": 0,
  "favorite_count": 0
}
```

### Frontend

**Composant** : `app/admin/users/page.tsx`

**Fonctionnalités** :
- Modal réactif avec formulaire complet
- Validation côté client avant soumission
- Messages d'erreur descriptifs
- Réinitialisation automatique du formulaire après création
- Rechargement de la liste des utilisateurs

## ❌ Erreurs courantes

### "Un utilisateur avec cet email existe déjà"

**Cause** : L'email est déjà utilisé par un autre compte.

**Solution** : Utilisez une autre adresse email ou modifiez l'utilisateur existant.

### "Veuillez remplir tous les champs obligatoires"

**Cause** : Un ou plusieurs champs obligatoires sont vides.

**Solution** : Vérifiez que prénom, nom, email et mot de passe sont bien remplis.

### "Access forbidden"

**Cause** : Vous n'êtes pas connecté en tant qu'admin.

**Solution** : Connectez-vous avec un compte ayant le rôle admin.

## 💡 Conseils

1. **Mots de passe temporaires** : Créez des comptes avec des mots de passe temporaires et demandez aux utilisateurs de les changer lors de leur première connexion.

2. **Nommage des emails** : Pour les admins, utilisez des emails avec le domaine de votre organisation (ex: `admin@smarthire.com`).

3. **Comptes inactifs** : Créez des comptes en statut "Inactif" si vous voulez préparer des comptes à l'avance sans les activer immédiatement.

4. **Documentation** : Notez les identifiants créés dans un gestionnaire de mots de passe sécurisé.

5. **Principe du moindre privilège** : Ne créez des comptes admin que lorsque c'est vraiment nécessaire. La plupart des utilisateurs devraient être des candidats.

## 📊 Statistiques

Après la création d'un utilisateur, les compteurs suivants sont initialisés à **0** :
- CVs uploadés
- Entretiens réalisés
- Matchings effectués
- Favoris enregistrés

Ces statistiques seront mises à jour automatiquement au fur et à mesure que l'utilisateur utilise la plateforme.

## 🔗 Liens connexes

- [ADMIN_INTERFACE.md](ADMIN_INTERFACE.md) - Documentation complète de l'interface admin
- [ADMIN_LOGIN.md](ADMIN_LOGIN.md) - Guide de connexion admin
- [QUICK_START_ADMIN.md](QUICK_START_ADMIN.md) - Démarrage rapide

## 📞 Support

Pour toute question ou problème, contactez l'équipe de développement SmartHire.

