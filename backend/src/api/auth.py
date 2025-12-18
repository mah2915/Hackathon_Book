"""
Authentication Routes
Signup, login, logout, and user profile endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user
from src.models.user import User, ExpertiseLevel
from src.services.auth_service import auth_service, UserCreate, UserLogin, AuthResponse


router = APIRouter(prefix="/auth", tags=["authentication"])


class UserResponse(BaseModel):
    """User profile response."""
    id: str
    email: str
    name: str | None
    expertise_level: str
    programming_experience: bool

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    """Profile update request."""
    name: str | None = None
    expertise_level: ExpertiseLevel | None = None
    programming_experience: bool | None = None


class LogoutResponse(BaseModel):
    """Logout response."""
    message: str


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """
    Register a new user account.

    Args:
        user_data: User registration data (email, password, name, expertise_level)
        db: Database session

    Returns:
        AuthResponse with user details and access token

    Raises:
        HTTPException 400: If email already exists
    """
    try:
        user, token = await auth_service.signup(db, user_data)
        return AuthResponse(
            access_token=token,
            token_type="bearer",
            id=str(user.id),
            email=user.email,
            name=user.name,
            expertise_level=user.expertise_level.value,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/login", response_model=AuthResponse)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    """
    Authenticate user and return access token.

    Args:
        credentials: Login credentials (email, password)
        db: Database session

    Returns:
        AuthResponse with user details and access token

    Raises:
        HTTPException 401: If credentials are invalid
    """
    try:
        user, token = await auth_service.login(db, credentials)
        return AuthResponse(
            access_token=token,
            token_type="bearer",
            id=str(user.id),
            email=user.email,
            name=user.name,
            expertise_level=user.expertise_level.value,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    current_user: User = Depends(get_current_user),
) -> LogoutResponse:
    """
    Logout the current user.

    Note: Since we use stateless JWT tokens, logout is handled client-side
    by removing the token. This endpoint exists for API completeness and
    can be extended for token blacklisting if needed.

    Args:
        current_user: The authenticated user

    Returns:
        Logout confirmation message
    """
    return LogoutResponse(message="Successfully logged out")


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    Get the current authenticated user's profile.

    Args:
        current_user: The authenticated user

    Returns:
        User profile information
    """
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        expertise_level=current_user.expertise_level.value,
        programming_experience=current_user.programming_experience,
    )


@router.patch("/profile", response_model=UserResponse)
async def update_profile(
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    Update the current user's profile.

    Allows updating name, expertise level, and programming experience.
    Only provided fields will be updated.

    Args:
        profile_data: Fields to update
        db: Database session
        current_user: The authenticated user

    Returns:
        Updated user profile

    Raises:
        HTTPException 404: If user not found (should not happen for authenticated user)
    """
    updated_user = await auth_service.update_profile(
        db=db,
        user_id=current_user.id,
        name=profile_data.name,
        expertise_level=profile_data.expertise_level,
        programming_experience=profile_data.programming_experience,
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserResponse(
        id=str(updated_user.id),
        email=updated_user.email,
        name=updated_user.name,
        expertise_level=updated_user.expertise_level.value,
        programming_experience=updated_user.programming_experience,
    )
