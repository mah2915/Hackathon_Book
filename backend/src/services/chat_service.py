"""
Chat Service
Business logic for RAG-powered chatbot with grounding and citations.
"""

import sys
from pathlib import Path
from typing import Optional

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

# Add project root for RAG imports
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings import settings
from src.models.chat_message import ChatMessage
from src.models.chapter import Chapter

# Import RAG components
from rag.retriever.retriever import retriever


class ChatService:
    """
    Service for handling chat interactions with RAG-powered responses.

    Features:
    - Retrieves relevant context from indexed chapters
    - Generates responses using LLM with grounding
    - Tracks chat history per user
    - Handles ungrounded queries with appropriate responses
    """

    SYSTEM_PROMPT = """You are an AI teaching assistant for an educational textbook about Generative AI and Agentic Applications. Your role is to help students understand the material covered in the textbook.

IMPORTANT GUIDELINES:
1. Only answer questions based on the provided context from the textbook.
2. If the context doesn't contain relevant information to answer the question, say so clearly.
3. Always be helpful, clear, and educational in your responses.
4. When possible, reference the specific chapter where the information comes from.
5. Keep responses concise but thorough.

Context from the textbook:
{context}

User's question: {query}

Please provide a helpful response based on the textbook content above. If the question cannot be answered from the provided context, let the user know that this topic may not be covered in the textbook."""

    UNGROUNDED_RESPONSE = """I apologize, but I couldn't find relevant information in the textbook to answer your question about "{query}".

This might be because:
- The topic isn't covered in the current textbook chapters
- Your question might need to be rephrased
- This is outside the scope of the Generative AI and Agentic Applications textbook

Feel free to:
- Ask about a different topic covered in the chapters
- Rephrase your question with more specific terms
- Browse the chapter list to find relevant topics"""

    async def chat(
        self,
        db: AsyncSession,
        user_id: str,
        query: str,
        chapter_id: Optional[str] = None,
        expertise_level: Optional[str] = None,
    ) -> dict:
        """
        Process a chat query and generate a response.

        Args:
            db: Database session
            user_id: ID of the user asking
            query: User's question
            chapter_id: Optional chapter context
            expertise_level: User's expertise level for filtering

        Returns:
            Dictionary with response, citations, and metadata
        """
        # Step 1: Retrieve relevant context from RAG
        rag_result = retriever.get_context_for_llm(
            query=query,
            expertise_level=expertise_level,
            chapter_id=chapter_id,
            max_tokens=2000,
        )

        # Step 2: Generate response based on grounding status
        if not rag_result["is_grounded"]:
            # Query not grounded in textbook content
            response_text = self.UNGROUNDED_RESPONSE.format(query=query)
            citations = []
        else:
            # Generate response using LLM
            response_text = await self._generate_llm_response(
                query=query,
                context=rag_result["context"],
            )
            citations = rag_result["citations"]

        # Step 3: Save chat message to database
        chat_message = ChatMessage(
            user_id=user_id,
            chapter_id=chapter_id,
            query=query,
            response=response_text,
            citations=citations,
            is_grounded=rag_result["is_grounded"],
            similarity_score=rag_result["max_score"],
        )
        db.add(chat_message)
        await db.flush()

        return {
            "id": chat_message.id,
            "query": query,
            "response": response_text,
            "citations": citations,
            "is_grounded": rag_result["is_grounded"],
            "similarity_score": rag_result["max_score"],
            "created_at": chat_message.created_at.isoformat() if chat_message.created_at else None,
        }

    async def _generate_llm_response(
        self,
        query: str,
        context: str,
    ) -> str:
        """
        Generate a response using the configured LLM.

        Args:
            query: User's question
            context: Retrieved context from RAG

        Returns:
            Generated response text
        """
        # Check if OpenAI API key is configured
        if not settings.openai_api_key:
            # Fallback to context-based response without LLM
            return self._generate_fallback_response(query, context)

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
            )

            prompt = self.SYSTEM_PROMPT.format(
                context=context,
                query=query,
            )

            response = await client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {"role": "system", "content": "You are a helpful educational assistant."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=settings.llm_max_tokens,
                temperature=settings.llm_temperature,
            )

            return response.choices[0].message.content

        except ImportError:
            # OpenAI package not installed
            return self._generate_fallback_response(query, context)
        except Exception as e:
            # Log error and use fallback
            print(f"LLM error: {e}")
            return self._generate_fallback_response(query, context)

    def _generate_fallback_response(self, query: str, context: str) -> str:
        """
        Generate a simple fallback response without LLM.

        Used when LLM is not configured or fails.

        Args:
            query: User's question
            context: Retrieved context

        Returns:
            Simple response with context
        """
        return f"""Based on the textbook content, here's what I found related to your question:

{context[:1500]}...

Note: This is a direct excerpt from the textbook. For a more detailed explanation, please review the relevant chapter."""

    async def get_chat_history(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """
        Get chat history for a user.

        Args:
            db: Database session
            user_id: ID of the user
            chapter_id: Optional filter by chapter
            limit: Maximum messages to return
            offset: Pagination offset

        Returns:
            Dictionary with messages and pagination info
        """
        # Build query
        query = select(ChatMessage).where(ChatMessage.user_id == user_id)

        if chapter_id:
            query = query.where(ChatMessage.chapter_id == chapter_id)

        query = query.order_by(desc(ChatMessage.created_at))
        query = query.limit(limit).offset(offset)

        result = await db.execute(query)
        messages = result.scalars().all()

        # Count total
        count_query = select(ChatMessage).where(ChatMessage.user_id == user_id)
        if chapter_id:
            count_query = count_query.where(ChatMessage.chapter_id == chapter_id)
        count_result = await db.execute(count_query)
        total = len(count_result.scalars().all())

        return {
            "messages": [msg.to_dict() for msg in messages],
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": offset + limit < total,
        }

    async def get_message_by_id(
        self,
        db: AsyncSession,
        message_id: str,
        user_id: str,
    ) -> Optional[dict]:
        """
        Get a specific chat message.

        Args:
            db: Database session
            message_id: ID of the message
            user_id: ID of the user (for authorization)

        Returns:
            Message dict or None if not found/unauthorized
        """
        query = select(ChatMessage).where(
            ChatMessage.id == message_id,
            ChatMessage.user_id == user_id,
        )
        result = await db.execute(query)
        message = result.scalar_one_or_none()

        if message:
            return message.to_dict()
        return None

    async def delete_message(
        self,
        db: AsyncSession,
        message_id: str,
        user_id: str,
    ) -> bool:
        """
        Delete a chat message.

        Args:
            db: Database session
            message_id: ID of the message
            user_id: ID of the user (for authorization)

        Returns:
            True if deleted, False if not found/unauthorized
        """
        query = select(ChatMessage).where(
            ChatMessage.id == message_id,
            ChatMessage.user_id == user_id,
        )
        result = await db.execute(query)
        message = result.scalar_one_or_none()

        if message:
            await db.delete(message)
            return True
        return False

    async def clear_history(
        self,
        db: AsyncSession,
        user_id: str,
        chapter_id: Optional[str] = None,
    ) -> int:
        """
        Clear chat history for a user.

        Args:
            db: Database session
            user_id: ID of the user
            chapter_id: Optional - only clear for specific chapter

        Returns:
            Number of messages deleted
        """
        query = select(ChatMessage).where(ChatMessage.user_id == user_id)
        if chapter_id:
            query = query.where(ChatMessage.chapter_id == chapter_id)

        result = await db.execute(query)
        messages = result.scalars().all()

        count = len(messages)
        for msg in messages:
            await db.delete(msg)

        return count


# Global service instance
chat_service = ChatService()
