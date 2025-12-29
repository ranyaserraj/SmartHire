from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.auth import UserCreate, UserLogin, Token
from app.schemas.user import UserResponse
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.deps import get_current_user

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Vérifier si l'email existe déjà
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Créer le nouvel utilisateur
    hashed_password = get_password_hash(user_data.password)
    
    # Diviser full_name en nom et prenom
    name_parts = user_data.full_name.split(' ', 1)
    prenom = name_parts[0] if len(name_parts) > 0 else ""
    nom = name_parts[1] if len(name_parts) > 1 else ""
    
    new_user = User(
        email=user_data.email,
        mot_de_passe=hashed_password,
        nom=nom,
        prenom=prenom
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Construire la réponse avec full_name
    user_dict = {
        "id": new_user.id,
        "nom": new_user.nom,
        "prenom": new_user.prenom,
        "email": new_user.email,
        "full_name": new_user.full_name,
        "telephone": new_user.telephone,
        "photo_profil": new_user.photo_profil,
        "ville_preferee": new_user.ville_preferee,
        "salaire_minimum": new_user.salaire_minimum,
        "type_contrat_prefere": new_user.type_contrat_prefere,
        "secteur_activite": new_user.secteur_activite,
        "accepte_teletravail": new_user.accepte_teletravail or False,
        "created_at": new_user.created_at,
        "updated_at": new_user.updated_at
    }
    return UserResponse(**user_dict)

@router.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    # Vérifier l'utilisateur
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.mot_de_passe):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Vérifier si l'utilisateur est actif
    is_active = getattr(user, 'is_active', True)
    if not is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact administrator."
        )
    
    # Créer le token JWT avec l'email (comme attendu par get_current_user)
    access_token = create_access_token(data={"sub": user.email})
    
    # Préparer les informations utilisateur
    user_info = {
        "id": user.id,
        "email": user.email,
        "nom": user.nom,
        "prenom": user.prenom,
        "full_name": user.full_name,
        "role": getattr(user, 'role', 'candidat'),
        "is_active": is_active,
        "telephone": user.telephone,
        "photo_profil": user.photo_profil,
        "ville_preferee": user.ville_preferee,
    }
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user": user_info
    }



