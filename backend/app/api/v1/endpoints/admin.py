"""
Endpoints d'administration
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import List, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models.user import User
from app.models.cv import CV
from app.models.interview_history import InterviewHistory
from app.models.matching_history import MatchingHistory
from app.models.offer import ScrapedOffer
from app.models.favorite import Favorite
from app.schemas.admin import (
    UserDetail,
    UserListItem,
    UserCreate,
    UserUpdate,
    SystemStats,
    UserActivitySummary
)
from app.core.deps import get_current_admin_user
from app.core.security import get_password_hash

router = APIRouter()


@router.get("/stats", response_model=SystemStats)
def get_system_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Obtenir les statistiques globales du système"""
    
    # Date de début du mois en cours
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    
    # Compter tous les éléments
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar()
    total_cvs = db.query(func.count(CV.id)).scalar()
    total_interviews = db.query(func.count(InterviewHistory.id)).scalar()
    total_matchings = db.query(func.count(MatchingHistory.id)).scalar()
    total_job_offers = db.query(func.count(ScrapedOffer.id)).scalar()
    total_favorites = db.query(func.count(Favorite.id)).scalar()
    
    # Statistiques mensuelles
    users_this_month = db.query(func.count(User.id)).filter(
        User.created_at >= start_of_month
    ).scalar()
    
    interviews_this_month = db.query(func.count(InterviewHistory.id)).filter(
        InterviewHistory.created_at >= start_of_month
    ).scalar()
    
    matchings_this_month = db.query(func.count(MatchingHistory.id)).filter(
        MatchingHistory.created_at >= start_of_month
    ).scalar()
    
    return SystemStats(
        total_users=total_users or 0,
        active_users=active_users or 0,
        total_cvs=total_cvs or 0,
        total_interviews=total_interviews or 0,
        total_matchings=total_matchings or 0,
        total_job_offers=total_job_offers or 0,
        total_favorites=total_favorites or 0,
        users_this_month=users_this_month or 0,
        interviews_this_month=interviews_this_month or 0,
        matchings_this_month=matchings_this_month or 0
    )


@router.get("/users", response_model=List[UserListItem])
def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Lister tous les utilisateurs avec filtres"""
    
    query = db.query(User)
    
    # Filtres
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (User.nom.ilike(search_filter)) |
            (User.prenom.ilike(search_filter)) |
            (User.email.ilike(search_filter))
        )
    
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    # Ordre par date de création décroissante
    query = query.order_by(User.created_at.desc())
    
    # Pagination
    users = query.offset(skip).limit(limit).all()
    
    # Enrichir avec les statistiques
    result = []
    for user in users:
        cv_count = db.query(func.count(CV.id)).filter(CV.user_id == user.id).scalar()
        interview_count = db.query(func.count(InterviewHistory.id)).filter(
            InterviewHistory.user_id == user.id
        ).scalar()
        
        result.append(UserListItem(
            id=user.id,
            email=user.email,
            nom=user.nom,
            prenom=user.prenom,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
            cv_count=cv_count or 0,
            interview_count=interview_count or 0
        ))
    
    return result


@router.post("/users", response_model=UserDetail, status_code=201)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Créer un nouvel utilisateur"""
    
    # Vérifier si l'email existe déjà
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Un utilisateur avec cet email existe déjà"
        )
    
    # Hasher le mot de passe
    hashed_password = get_password_hash(user_data.password)
    
    # Créer le nouvel utilisateur
    new_user = User(
        email=user_data.email,
        mot_de_passe=hashed_password,
        nom=user_data.nom,
        prenom=user_data.prenom,
        telephone=user_data.telephone,
        ville_preferee=user_data.ville_preferee,
        role=user_data.role,
        is_active=user_data.is_active
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Retourner les détails de l'utilisateur créé
    return UserDetail(
        id=new_user.id,
        email=new_user.email,
        nom=new_user.nom,
        prenom=new_user.prenom,
        telephone=new_user.telephone,
        photo_profil=new_user.photo_profil,
        ville_preferee=new_user.ville_preferee,
        salaire_minimum=new_user.salaire_minimum,
        type_contrat_prefere=new_user.type_contrat_prefere,
        secteur_activite=new_user.secteur_activite,
        accepte_teletravail=new_user.accepte_teletravail,
        role=new_user.role,
        is_active=new_user.is_active,
        created_at=new_user.created_at,
        updated_at=new_user.updated_at,
        cv_count=0,
        interview_count=0,
        matching_count=0,
        favorite_count=0
    )


@router.get("/users/{user_id}", response_model=UserDetail)
def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Obtenir les détails complets d'un utilisateur"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Compter les activités
    cv_count = db.query(func.count(CV.id)).filter(CV.user_id == user_id).scalar()
    interview_count = db.query(func.count(InterviewHistory.id)).filter(
        InterviewHistory.user_id == user_id
    ).scalar()
    matching_count = db.query(func.count(MatchingHistory.id)).filter(
        MatchingHistory.user_id == user_id
    ).scalar()
    favorite_count = db.query(func.count(Favorite.id)).filter(
        Favorite.user_id == user_id
    ).scalar()
    
    return UserDetail(
        id=user.id,
        email=user.email,
        nom=user.nom,
        prenom=user.prenom,
        telephone=user.telephone,
        photo_profil=user.photo_profil,
        ville_preferee=user.ville_preferee,
        salaire_minimum=user.salaire_minimum,
        type_contrat_prefere=user.type_contrat_prefere,
        secteur_activite=user.secteur_activite,
        accepte_teletravail=user.accepte_teletravail,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
        cv_count=cv_count or 0,
        interview_count=interview_count or 0,
        matching_count=matching_count or 0,
        favorite_count=favorite_count or 0
    )


@router.put("/users/{user_id}", response_model=UserDetail)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Mettre à jour un utilisateur"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Ne pas permettre à l'admin de se désactiver lui-même
    if user.id == current_admin.id and user_update.is_active is False:
        raise HTTPException(
            status_code=400,
            detail="Vous ne pouvez pas désactiver votre propre compte"
        )
    
    # Mettre à jour les champs
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    # Retourner les détails mis à jour
    return get_user_detail(user_id, db, current_admin)


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Supprimer un utilisateur (soft delete - désactivation)"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Ne pas permettre à l'admin de se supprimer lui-même
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=400,
            detail="Vous ne pouvez pas supprimer votre propre compte"
        )
    
    # Soft delete: juste désactiver le compte
    user.is_active = False
    db.commit()
    
    return {"message": "Utilisateur désactivé avec succès"}


@router.get("/users/{user_id}/activity", response_model=UserActivitySummary)
def get_user_activity(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Obtenir le résumé d'activité d'un utilisateur"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    total_cvs = db.query(func.count(CV.id)).filter(CV.user_id == user_id).scalar()
    total_interviews = db.query(func.count(InterviewHistory.id)).filter(
        InterviewHistory.user_id == user_id
    ).scalar()
    total_matchings = db.query(func.count(MatchingHistory.id)).filter(
        MatchingHistory.user_id == user_id
    ).scalar()
    
    return UserActivitySummary(
        user_id=user.id,
        user_name=user.full_name,
        total_cvs=total_cvs or 0,
        total_interviews=total_interviews or 0,
        total_matchings=total_matchings or 0,
        last_login=None,  # À implémenter avec un système de suivi de connexion
        created_at=user.created_at
    )


@router.get("/activity/recent", response_model=List[dict])
def get_recent_activity(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Obtenir les activités récentes du système"""
    
    # Combiner les activités récentes de différentes sources
    activities = []
    
    # Derniers entretiens
    recent_interviews = db.query(InterviewHistory).order_by(
        InterviewHistory.created_at.desc()
    ).limit(10).all()
    
    for interview in recent_interviews:
        user = db.query(User).filter(User.id == interview.user_id).first()
        activities.append({
            "id": f"interview_{interview.id}",
            "type": "interview",
            "user_id": interview.user_id,
            "user_name": user.full_name if user else "Utilisateur inconnu",
            "action": "Entretien complété",
            "details": f"Score: {interview.overall_score}%",
            "created_at": interview.created_at
        })
    
    # Derniers matchings
    recent_matchings = db.query(MatchingHistory).order_by(
        MatchingHistory.created_at.desc()
    ).limit(10).all()
    
    for matching in recent_matchings:
        user = db.query(User).filter(User.id == matching.user_id).first()
        activities.append({
            "id": f"matching_{matching.id}",
            "type": "matching",
            "user_id": matching.user_id,
            "user_name": user.full_name if user else "Utilisateur inconnu",
            "action": "Matching effectué",
            "details": f"Score: {matching.overall_score}%",
            "created_at": matching.created_at
        })
    
    # Trier par date et limiter
    activities.sort(key=lambda x: x["created_at"], reverse=True)
    return activities[:limit]


@router.get("/users/count/by-role")
def count_users_by_role(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Compter les utilisateurs par rôle"""
    
    roles = db.query(
        User.role,
        func.count(User.id).label('count')
    ).group_by(User.role).all()
    
    return [{"role": role, "count": count} for role, count in roles]


@router.get("/users/count/by-status")
def count_users_by_status(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Compter les utilisateurs par statut (actif/inactif)"""
    
    statuses = db.query(
        User.is_active,
        func.count(User.id).label('count')
    ).group_by(User.is_active).all()
    
    return [
        {"status": "actif" if is_active else "inactif", "count": count}
        for is_active, count in statuses
    ]

