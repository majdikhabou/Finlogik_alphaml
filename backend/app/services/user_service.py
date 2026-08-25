from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.auth import UserRegister
from app.schemas.user import UserUpdate
from app.core.security import get_password_hash, verify_password

class UserService:
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email.lower().strip()).first()

    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username.strip()).first()

    @staticmethod
    def create_user(db: Session, user_in: UserRegister) -> User:
        db_user = User(
            username=user_in.username.strip(),
            email=user_in.email.lower().strip(),
            password_hash=get_password_hash(user_in.password),
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate(db: Session, login_identifier: str, password: str) -> Optional[User]:
        identifier = login_identifier.strip()
        user = UserService.get_by_email(db, identifier) or UserService.get_by_username(db, identifier)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def update_user(db: Session, user: User, update_data: UserUpdate) -> User:
        if update_data.username is not None:
            user.username = update_data.username.strip()
        if update_data.email is not None:
            user.email = update_data.email.lower().strip()
        if update_data.password is not None and update_data.password.strip():
            user.password_hash = get_password_hash(update_data.password)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user: User) -> None:
        db.delete(user)
        db.commit()

user_service = UserService()
