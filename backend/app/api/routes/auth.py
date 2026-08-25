from typing import Any, Union
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.services.user_service import user_service
from app.schemas.auth import UserRegister, UserLogin, Token
from app.schemas.user import UserOut
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED, summary="Créer un nouveau compte utilisateur")
def register(user_in: UserRegister, db: Session = Depends(get_db)):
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
    user = user_service.create_user(db, user_in)
    return user

@router.post("/login", response_model=Token, summary="Connexion utilisateur et génération de JWT access_token")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    identifier = login_data.email.strip()
    user = user_service.get_by_email(db, identifier) or user_service.get_by_username(db, identifier)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Compte introuvable. Veuillez créer un compte.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Mot de passe incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, token_type="bearer")

@router.post("/login/form", response_model=Token, summary="Connexion OAuth2 Form (Support Swagger UI)")
def login_form(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = user_service.authenticate(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Compte introuvable ou mot de passe incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, token_type="bearer")

@router.get("/me", response_model=UserOut, summary="Obtenir les informations de l'utilisateur connecté")
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/logout", summary="Déconnexion (Côté client le token doit être supprimé)")
def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Déconnexion réussie"}
