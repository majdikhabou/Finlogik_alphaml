from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import UserOut, UserCreate, UserFullOut, UserUpdate
from app.schemas.auth import UserRegister
from app.models.user import User
from app.services.user_service import user_service
from app.api.deps import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED, summary="Créer un compte utilisateur (POST /api/users)")
@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_user(user_in: UserCreate, db: Session = Depends(get_db)):
    if user_service.get_by_email(db, user_in.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un utilisateur avec cette adresse e-mail existe déjà."
        )
    if user_service.get_by_username(db, user_in.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ce nom d'utilisateur est déjà pris."
        )
    reg_data = UserRegister(username=user_in.username, email=user_in.email, password=user_in.password)
    user = user_service.create_user(db, reg_data)
    return user

@router.get("/", response_model=List[UserFullOut], summary="Récupérer tous les comptes (GET /api/users - id, username, email, password_hash)")
@router.get("", response_model=List[UserFullOut], include_in_schema=False)
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.asc()).all()
    return users

@router.get("/me", response_model=UserOut, summary="Consulter le profil de l'utilisateur connecté")
def get_user_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserOut, summary="Modifier ses informations de profil")
def update_user_profile(
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if user_in.email and user_in.email != current_user.email:
        existing = user_service.get_by_email(db, user_in.email)
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="E-mail déjà utilisé par un autre compte.")
    if user_in.username and user_in.username != current_user.username:
        existing = user_service.get_by_username(db, user_in.username)
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nom d'utilisateur déjà pris.")

    updated_user = user_service.update_user(db, current_user, user_in)
    return updated_user

@router.delete("/me", status_code=status.HTTP_200_OK, summary="Supprimer son propre compte")
def delete_user_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user_service.delete_user(db, current_user)
    return {"message": "Compte supprimé avec succès"}
