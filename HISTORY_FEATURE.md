# 📚 Système d'Historique - SmartHire

## Vue d'ensemble

Le système d'historique permet de sauvegarder et consulter tous les entretiens de simulation et matchings CV-Offres effectués par l'utilisateur.

## 🗄️ Tables de Base de Données

### 1. `interview_history` - Historique des Entretiens

Stocke les résultats complets de chaque simulation d'entretien.

**Colonnes principales :**
- `id` : Identifiant unique
- `user_id` : Utilisateur propriétaire
- `cv_id` : CV utilisé (optionnel)
- `job_offer_id` : Offre d'emploi concernée
- `job_title`, `company_name` : Informations sauvegardées
- `session_id` : Identifiant de la session d'entretien
- `score_global` : Score final (0-100)
- `total_questions`, `questions_answered` : Statistiques
- `points_forts` : Liste des points forts (JSONB)
- `axes_amelioration` : Axes d'amélioration (JSONB)
- `competences_demontrees` : Compétences démontrées (JSONB)
- `questions_reponses` : Détails Q&R (JSONB)
- `recommandations` : Recommandations textuelles
- `duree_entretien_minutes` : Durée de l'entretien
- `created_at` : Date de création

### 2. `matching_history` - Historique des Matchings

Stocke les résultats de chaque analyse de compatibilité CV-Offre.

**Colonnes principales :**
- `id` : Identifiant unique
- `user_id` : Utilisateur propriétaire
- `cv_id`, `job_offer_id` : Éléments matchés
- `cv_name`, `job_title`, `company_name` : Informations sauvegardées
- `score_global` : Score de compatibilité (0-100)
- `probabilite_acceptation` : Probabilité d'être accepté
- `score_competences`, `score_experience`, etc. : Scores détaillés
- `competences_matchees` : Compétences correspondantes (JSONB)
- `competences_manquantes` : Compétences manquantes (JSONB)
- `competences_bonus` : Compétences supplémentaires (JSONB)
- `recommandations` : Liste de recommandations (JSONB)
- `matching_type` : Type de matching ("cv_to_offer" ou "offer_to_cv")
- `created_at` : Date de création

## 📡 API Endpoints

### Historique des Entretiens

```http
GET /api/v1/history/interviews
```
Récupère la liste des entretiens (paginé)
- Query params: `limit` (défaut: 20), `skip` (défaut: 0)
- Retourne: Liste de résumés d'entretiens

```http
GET /api/v1/history/interviews/{interview_id}
```
Récupère les détails complets d'un entretien
- Retourne: Détails complets avec Q&R, points forts, axes d'amélioration

```http
DELETE /api/v1/history/interviews/{interview_id}
```
Supprime un entretien de l'historique

### Historique des Matchings

```http
GET /api/v1/history/matchings
```
Récupère la liste des matchings (paginé)
- Query params: `limit` (défaut: 20), `skip` (défaut: 0)
- Retourne: Liste de résumés de matchings

```http
GET /api/v1/history/matchings/{matching_id}
```
Récupère les détails complets d'un matching
- Retourne: Détails complets avec scores, compétences, recommandations

```http
DELETE /api/v1/history/matchings/{matching_id}
```
Supprime un matching de l'historique

### Statistiques

```http
GET /api/v1/history/statistics
```
Récupère les statistiques globales de l'utilisateur
- Retourne:
  - `total_interviews` : Nombre total d'entretiens
  - `average_interview_score` : Score moyen des entretiens
  - `total_matchings` : Nombre total de matchings
  - `average_matching_score` : Score moyen des matchings
  - `best_interview_score` : Meilleur score d'entretien
  - `best_matching_score` : Meilleur score de matching
  - `recent_activity_count` : Activité des 7 derniers jours

## 🎨 Interface Frontend

### Page d'Historique (`/dashboard/history`)

La page d'historique affiche :

1. **Statistiques en haut** :
   - Nombre total d'entretiens et matchings
   - Scores moyens
   - Meilleur score
   - Activité récente (7 jours)

2. **Deux onglets** :
   - **Entretiens** : Liste des simulations d'entretien
   - **Matchings** : Liste des analyses de compatibilité

3. **Pour chaque élément** :
   - Titre du poste / Nom du CV
   - Entreprise
   - Score avec barre de progression
   - Date de création
   - Actions : Voir détails, Supprimer

## 🔄 Enregistrement Automatique

### Entretiens
L'historique est automatiquement enregistré lors de l'évaluation finale de l'entretien :
- Fichier: `backend/app/api/v1/endpoints/interview_simulation.py`
- Endpoint: `POST /evaluate/{session_id}`
- Moment: Après le calcul du score final

### Matchings
L'historique est automatiquement enregistré lors de chaque matching :
- Fichier: `backend/app/api/v1/endpoints/matching.py`
- Endpoint: `GET /match-cv-to-offer`
- Moment: Pour chaque CV analysé

## 📊 Données Sauvegardées

### Entretien
```json
{
  "score_global": 85.5,
  "total_questions": 5,
  "questions_answered": 5,
  "points_forts": [
    "Excellente maîtrise technique",
    "Communication claire"
  ],
  "axes_amelioration": [
    "Approfondir les exemples concrets",
    "Développer la partie gestion de projet"
  ],
  "competences_demontrees": [
    "Python",
    "FastAPI",
    "PostgreSQL"
  ],
  "duree_entretien_minutes": 15.5
}
```

### Matching
```json
{
  "score_global": 78.3,
  "probabilite_acceptation": 82.1,
  "score_competences": 85.0,
  "score_experience": 70.0,
  "competences_matchees": ["Python", "React", "PostgreSQL"],
  "competences_manquantes": ["Docker", "Kubernetes"],
  "competences_bonus": ["TypeScript", "Next.js"],
  "recommandations": [
    "Ajoutez les compétences manquantes à votre CV"
  ]
}
```

## 🎯 Cas d'Usage

1. **Suivi de progression** : Voir l'évolution des scores d'entretien au fil du temps
2. **Analyse des points faibles** : Identifier les axes d'amélioration récurrents
3. **Comparaison CV-Offres** : Comparer plusieurs matchings pour choisir le meilleur CV
4. **Préparation ciblée** : Revoir les entretiens passés avant un vrai entretien
5. **Statistiques personnelles** : Suivre ses performances globales

## 🔐 Sécurité

- Tous les endpoints nécessitent une authentification JWT
- Chaque utilisateur ne peut accéder qu'à son propre historique
- Les données sont isolées par `user_id`
- Suppression en cascade si l'utilisateur est supprimé
- `SET NULL` si le CV ou l'offre est supprimé (données conservées)

## 🚀 Prochaines Améliorations Possibles

1. **Export PDF** : Générer un rapport PDF de l'historique
2. **Graphiques** : Visualisation de l'évolution des scores
3. **Comparaison** : Comparer deux entretiens ou matchings côte à côte
4. **Filtres avancés** : Filtrer par date, score, entreprise
5. **Tags** : Ajouter des tags personnalisés aux historiques
6. **Notes** : Permettre d'ajouter des notes personnelles
7. **Partage** : Partager un résultat avec un conseiller
8. **Notifications** : Alertes sur les nouveaux records personnels

