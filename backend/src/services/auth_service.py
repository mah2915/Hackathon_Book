"""
Authentication Service
Handles user signup, login, logout, and JWT token management.
"""

import re
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt
from pydantic import BaseModel, EmailStr, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.settings import settings
from src.models.user import ExpertiseLevel, User


def validate_password(password: str) -> str:
    """
    Validate password meets requirements:
    - Exactly 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    - At least one special character
    """
    if len(password) != 8:
        raise ValueError("Password must be exactly 8 characters")

    if not re.search(r'[A-Z]', password):
        raise ValueError("Password must contain at least one uppercase letter")

    if not re.search(r'[a-z]', password):
        raise ValueError("Password must contain at least one lowercase letter")

    if not re.search(r'[0-9]', password):
        raise ValueError("Password must contain at least one number")

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValueError("Password must contain at least one special character (!@#$%^&*(),.?\":{}|<>)")

    return password


class TokenData(BaseModel):
    """JWT token payload data."""
    user_id: str
    email: str
    exp: datetime


class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str
    name: Optional[str] = None
    expertise_level: ExpertiseLevel = ExpertiseLevel.BEGINNER
    programming_experience: bool = False

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        return validate_password(v)


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Schema for authentication response."""
    access_token: str
    token_type: str = "bearer"
    id: str
    email: str
    name: Optional[str]
    expertise_level: str


class AuthService:
    """Service for handling authentication operations."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain text password using bcrypt."""
        # bcrypt 5.0+ requires bytes, limit to 72 bytes
        password_bytes = password.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        password_bytes = plain_password.encode('utf-8')[:72]
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)

    @staticmethod
    def create_access_token(user_id: str, email: str) -> str:
        """
        Create a JWT access token.

        Args:
            user_id: User's unique identifier
            email: User's email address

        Returns:
            Encoded JWT token string
        """
        expire = datetime.now(timezone.utc) + timedelta(hours=settings.jwt_expiration_hours)
        payload = {
            "sub": user_id,
            "email": email,
            "exp": expire,
            "iat": datetime.now(timezone.utc),
        }
        return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

    @staticmethod
    def decode_token(token: str) -> Optional[TokenData]:
        """
        Decode and validate a JWT token.

        Args:
            token: JWT token string

        Returns:
            TokenData if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret,
                algorithms=[settings.jwt_algorithm]
            )
            return TokenData(
                user_id=payload.get("sub"),
                email=payload.get("email"),
                exp=datetime.fromtimestamp(payload.get("exp"), tz=timezone.utc),
            )
        except JWTError:
            return None

    async def signup(
        self,
        db: AsyncSession,
        user_data: UserCreate
    ) -> tuple[User, str]:
        """
        Register a new user.

        Args:
            db: Database session
            user_data: User registration data

        Returns:
            Tuple of (created user, access token)

        Raises:
            ValueError: If email already exists
        """
        # Check if user already exists
        result = await db.execute(
            select(User).where(User.email == user_data.email)
        )
        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise ValueError("Email already registered")

        # Create new user
        user = User(
            email=user_data.email,
            password_hash=self.hash_password(user_data.password),
            name=user_data.name,
            expertise_level=user_data.expertise_level,
            programming_experience=user_data.programming_experience,
        )

        db.add(user)
        await db.flush()
        await db.refresh(user)

        # Generate access token
        token = self.create_access_token(user.id, user.email)

        return user, token

    async def login(
        self,
        db: AsyncSession,
        credentials: UserLogin
    ) -> tuple[User, str]:
        """
        Authenticate a user.

        Args:
            db: Database session
            credentials: Login credentials

        Returns:
            Tuple of (authenticated user, access token)

        Raises:
            ValueError: If credentials are invalid
        """
        result = await db.execute(
            select(User).where(User.email == credentials.email)
        )
        user = result.scalar_one_or_none()

        if not user or not self.verify_password(credentials.password, user.password_hash):
            raise ValueError("Invalid email or password")

        # Generate access token
        token = self.create_access_token(user.id, user.email)

        return user, token

    async def get_user_by_id(
        self,
        db: AsyncSession,
        user_id: str
    ) -> Optional[User]:
        """
        Get a user by their ID.

        Args:
            db: Database session
            user_id: User's unique identifier

        Returns:
            User if found, None otherwise
        """
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def update_profile(
        self,
        db: AsyncSession,
        user_id: str,
        name: Optional[str] = None,
        expertise_level: Optional[ExpertiseLevel] = None,
        programming_experience: Optional[bool] = None
    ) -> Optional[User]:
        """
        Update user profile.

        Args:
            db: Database session
            user_id: User's unique identifier
            name: New display name
            expertise_level: New expertise level
            programming_experience: New programming experience flag

        Returns:
            Updated user if found, None otherwise
        """
        user = await self.get_user_by_id(db, user_id)

        if not user:
            return None

        if name is not None:
            user.name = name
        if expertise_level is not None:
            user.expertise_level = expertise_level
        if programming_experience is not None:
            user.programming_experience = programming_experience

        await db.flush()
        await db.refresh(user)

        return user


# Global service instance
auth_service = AuthService()
