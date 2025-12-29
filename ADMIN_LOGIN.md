# Connexion Administrateur - SmartHire

## 🔐 Compte Admin par Défaut

Lors du premier démarrage du backend, un compte administrateur est **automatiquement créé** :

```
📧 Email: admin@smarthire.com
🔑 Mot de passe: Admin@2025
```

## 🚀 Comment se connecter

### 1. Démarrer le backend

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Au démarrage, vous verrez ces messages :

```
Creating database tables...
✓ Database tables created

============================================================
INITIALISATION DU SYSTEME ADMINISTRATEUR
============================================================
Ajout de la colonne 'role'...
✓ Colonne 'role' ajoutee
Ajout de la colonne 'is_active'...
✓ Colonne 'is_active' ajoutee
Creation du compte administrateur...
============================================================
✓ Compte administrateur cree avec succes!
============================================================
  Email: admin@smarthire.com
  Mot de passe: Admin@2025
============================================================
IMPORTANT: Changez ce mot de passe en production!
============================================================
```

### 2. Accéder à l'interface de connexion

Ouvrez votre navigateur et allez sur :
```
http://localhost:3000/auth
```

### 3. Se connecter

1. Cliquez sur l'onglet **"Connexion"**
2. Entrez les identifiants :
   - **Email** : `admin@smarthire.com`
   - **Mot de passe** : `Admin@2025`
3. Cliquez sur **"Se connecter"**

### 4. Accéder au Dashboard Admin

Après connexion, vous serez automatiquement redirigé vers :
```
http://localhost:3000/admin
```

## 📊 Fonctionnalités Admin

Une fois connecté, vous avez accès à :

- **Dashboard** (`/admin`) : Vue d'ensemble avec statistiques et graphiques
- **Utilisateurs** (`/admin/users`) : Gestion de tous les utilisateurs
- **Activité** (`/admin/activity`) : Journal des activités de la plateforme
- **Paramètres** (`/admin/settings`) : Configuration du système

## 🔄 Créer d'autres comptes admin

### Méthode 1 : Créer directement un nouvel admin

1. Connectez-vous en tant qu'admin
2. Allez dans **Utilisateurs** (`/admin/users`)
3. Cliquez sur **"Ajouter un utilisateur"**
4. Remplissez le formulaire :
   - Prénom, Nom, Email, Mot de passe
   - Sélectionnez **"Admin"** dans le champ Rôle
5. Cliquez sur **"Créer l'utilisateur"**

### Méthode 2 : Promouvoir un utilisateur existant

1. Connectez-vous en tant qu'admin
2. Allez dans **Utilisateurs** (`/admin/users`)
3. Cliquez sur un utilisateur existant
4. Cliquez sur **"Modifier"**
5. Changez le **"Rôle"** de `Candidat` à `Admin`
6. Cliquez sur **"Enregistrer"**

### Méthode 3 : Via la base de données

```sql
-- Promouvoir un utilisateur existant au rôle admin
UPDATE users 
SET role = 'admin' 
WHERE email = 'email@exemple.com';
```

### Méthode 4 : Via l'API

```bash
curl -X PUT http://localhost:8000/api/v1/admin/users/{user_id} \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"role": "admin"}'
```

## ⚠️ Sécurité

### IMPORTANT : Changez le mot de passe par défaut !

Pour changer le mot de passe de l'admin :

1. Connectez-vous avec le compte admin
2. Allez dans `/admin/users`
3. Cliquez sur le compte admin
4. Cliquez sur **"Modifier"**
5. Changez le mot de passe (fonctionnalité à ajouter)

Ou via SQL :

```sql
-- Générer un nouveau hash de mot de passe avec bcrypt
-- Puis l'insérer dans la base de données
UPDATE users 
SET mot_de_passe = '$2b$12$VOTRE_NOUVEAU_HASH' 
WHERE email = 'admin@smarthire.com';
```

## 🐛 Dépannage

### Le compte admin n'existe pas

Si le compte admin n'a pas été créé automatiquement :

1. Arrêtez le backend
2. Relancez le backend
3. Vérifiez les logs pour voir les messages d'initialisation

### Erreur "Access forbidden"

Vérifiez que :
1. Le compte a bien le rôle `admin` dans la base de données
2. Le compte est actif (`is_active = true`)

```sql
-- Vérifier le statut
SELECT email, role, is_active FROM users WHERE email = 'admin@smarthire.com';
```

### Le compte est inactif

Pour réactiver un compte :

```sql
UPDATE users 
SET is_active = true 
WHERE email = 'admin@smarthire.com';
```

## 📝 Notes

- Un utilisateur ne peut avoir qu'un seul rôle à la fois : `candidat` ou `admin`
- Les comptes inactifs (`is_active = false`) ne peuvent pas se connecter
- Un admin ne peut pas désactiver son propre compte
- Un admin ne peut pas supprimer son propre compte

## 🔗 Liens utiles

- Documentation API : http://localhost:8000/docs
- Interface candidat : http://localhost:3000/dashboard
- Interface admin : http://localhost:3000/admin

## 💡 Conseils

1. **Production** : Changez immédiatement le mot de passe par défaut
2. **Sécurité** : Ne créez que le minimum de comptes admin nécessaires
3. **Audit** : Surveillez régulièrement la page `/admin/activity`
4. **Backup** : Effectuez des sauvegardes régulières de la base de données

