"""
Chat Routes
Endpoints for RAG-powered chatbot interactions.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.config.database import get_db
from src.middleware.auth import get_current_user
from src.models.user import User
from src.services.chat_service import chat_service


router = APIRouter(prefix="/chat", tags=["chat"])


# Request/Response Models
class ChatRequest(BaseModel):
    """Request body for chat endpoint."""
    query: str = Field(..., min_length=1, max_length=2000, description="User's question")
    chapter_id: Optional[str] = Field(None, description="Optional chapter context")


class Citation(BaseModel):
    """Citation information for a response."""
    chunk_id: str
    chapter_id: str
    chapter_title: str
    chapter_slug: str
    text_preview: str
    similarity_score: float


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    id: str
    query: str
    response: str
    citations: list[Citation]
    is_grounded: bool
    similarity_score: Optional[float]
    created_at: Optional[str]


class ChatMessage(BaseModel):
    """Chat message in history."""
    id: str
    user_id: str
    chapter_id: Optional[str]
    query: str
    response: str
    citations: list[dict]
    is_grounded: bool
    similarity_score: Optional[float]
    created_at: Optional[str]


class ChatHistoryResponse(BaseModel):
    """Response for chat history endpoint."""
    messages: list[ChatMessage]
    total: int
    limit: int
    offset: int
    has_more: bool


class DeleteResponse(BaseModel):
    """Response for delete operations."""
    success: bool
    message: str


@router.post("", response_model=ChatResponse)
async def send_chat_message(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChatResponse:
    """
    Send a chat message and get a RAG-powered response.

    The response is grounded in the textbook content. If the question
    cannot be answered from the textbook, an appropriate message is returned.

    Args:
        request: Chat request with query and optional chapter context
        db: Database session
        current_user: Authenticated user

    Returns:
        Chat response with answer, citations, and grounding status
    """
    # Get user's expertise level for content filtering
    expertise_level = current_user.expertise_level.value if current_user.expertise_level else None

    result = await chat_service.chat(
        db=db,
        user_id=current_user.id,
        query=request.query,
        chapter_id=request.chapter_id,
        expertise_level=expertise_level,
    )

    return ChatResponse(
        id=result["id"],
        query=result["query"],
        response=result["response"],
        citations=[Citation(**c) for c in result["citations"]],
        is_grounded=result["is_grounded"],
        similarity_score=result["similarity_score"],
        created_at=result["created_at"],
    )


@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    chapter_id: Optional[str] = Query(None, description="Filter by chapter"),
    limit: int = Query(50, ge=1, le=100, description="Maximum messages to return"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChatHistoryResponse:
    """
    Get chat history for the current user.

    Args:
        chapter_id: Optional filter by chapter
        limit: Maximum messages to return (1-100)
        offset: Pagination offset
        db: Database session
        current_user: Authenticated user

    Returns:
        Paginated list of chat messages
    """
    result = await chat_service.get_chat_history(
        db=db,
        user_id=current_user.id,
        chapter_id=chapter_id,
        limit=limit,
        offset=offset,
    )

    return ChatHistoryResponse(
        messages=[ChatMessage(**m) for m in result["messages"]],
        total=result["total"],
        limit=result["limit"],
        offset=result["offset"],
        has_more=result["has_more"],
    )


@router.get("/{message_id}", response_model=ChatMessage)
async def get_chat_message(
    message_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChatMessage:
    """
    Get a specific chat message.

    Args:
        message_id: ID of the message
        db: Database session
        current_user: Authenticated user

    Returns:
        Chat message details

    Raises:
        HTTPException 404: If message not found or unauthorized
    """
    result = await chat_service.get_message_by_id(
        db=db,
        message_id=message_id,
        user_id=current_user.id,
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )

    return ChatMessage(**result)


@router.delete("/{message_id}", response_model=DeleteResponse)
async def delete_chat_message(
    message_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeleteResponse:
    """
    Delete a chat message.

    Args:
        message_id: ID of the message to delete
        db: Database session
        current_user: Authenticated user

    Returns:
        Success status

    Raises:
        HTTPException 404: If message not found or unauthorized
    """
    deleted = await chat_service.delete_message(
        db=db,
        message_id=message_id,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )

    return DeleteResponse(success=True, message="Message deleted")


@router.delete("/history/clear", response_model=DeleteResponse)
async def clear_chat_history(
    chapter_id: Optional[str] = Query(None, description="Only clear for specific chapter"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DeleteResponse:
    """
    Clear chat history for the current user.

    Args:
        chapter_id: Optional - only clear for specific chapter
        db: Database session
        current_user: Authenticated user

    Returns:
        Success status with count of deleted messages
    """
    count = await chat_service.clear_history(
        db=db,
        user_id=current_user.id,
        chapter_id=chapter_id,
    )

    return DeleteResponse(
        success=True,
        message=f"Cleared {count} message(s)",
    )
