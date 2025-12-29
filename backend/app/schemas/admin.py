"""
Schémas Pydantic pour l'administration
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    """Schéma de base pour un utilisateur"""
    email: EmailStr
    nom: str
    prenom: str
    telephone: Optional[str] = None
    ville_preferee: Optional[str] = None
    role: str = "candidat"
    is_active: bool = True


class UserDetail(UserBase):
    """Détails complets d'un utilisateur pour l'admin"""
    id: int
    photo_profil: Optional[str] = None
    salaire_minimum: Optional[int] = None
    type_contrat_prefere: Optional[str] = None
    secteur_activite: Optional[str] = None
    accepte_teletravail: bool = False
    created_at: datetime
    updated_at: datetime
    
    # Statistiques
    cv_count: int = 0
    interview_count: int = 0
    matching_count: int = 0
    favorite_count: int = 0
    
    class Config:
        from_attributes = True


class UserListItem(BaseModel):
    """Item de liste d'utilisateurs"""
    id: int
    email: EmailStr
    nom: str
    prenom: str
    role: str
    is_active: bool
    created_at: datetime
    cv_count: int = 0
    interview_count: int = 0
    
    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    """Création d'un utilisateur par l'admin"""
    email: EmailStr
    password: str
    nom: str
    prenom: str
    telephone: Optional[str] = None
    ville_preferee: Optional[str] = None
    role: str = "candidat"
    is_active: bool = True


class UserUpdate(BaseModel):
    """Mise à jour d'un utilisateur par l'admin"""
    nom: Optional[str] = None
    prenom: Optional[str] = None
    telephone: Optional[str] = None
    ville_preferee: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class SystemStats(BaseModel):
    """Statistiques globales du système"""
    total_users: int
    active_users: int
    total_cvs: int
    total_interviews: int
    total_matchings: int
    total_job_offers: int
    total_favorites: int
    users_this_month: int
    interviews_this_month: int
    matchings_this_month: int


class ActivityLog(BaseModel):
    """Journal d'activité"""
    id: int
    user_id: int
    user_name: str
    action: str
    details: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserActivitySummary(BaseModel):
    """Résumé d'activité d'un utilisateur"""
    user_id: int
    user_name: str
    total_cvs: int
    total_interviews: int
    total_matchings: int
    last_login: Optional[datetime] = None
    created_at: datetime

