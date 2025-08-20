"""
Divination API endpoints for Soul Sync

Provides secure access to divination features including tarot readings,
I Ching interpretations, and spiritual guidance.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.api.dependencies import CurrentUser, DatabaseSession
from app.models.user import User
from app.services.divination import DivinationService

router = APIRouter()
divination_service = DivinationService()


@router.get("/tarot/reading")
async def get_tarot_reading(
    card: str,
    question: str,
    current_user: CurrentUser,
    db: DatabaseSession
) -> Dict[str, Any]:
    """
    Get a tarot reading for a specific card and question
    
    Args:
        card: The tarot card to interpret
        question: The user's question for the reading
        current_user: Authenticated user (from dependency)
        db: Database session (from dependency)
        
    Returns:
        Dict containing the tarot reading interpretation
    """
    try:
        # Validate tarot card
        if not divination_service.validate_tarot_card(card):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid tarot card: {card}"
            )
        
        # Get tarot reading
        result = await divination_service.get_tarot_reading(
            card=card,
            question=question,
            user_profile=None  # Could be enhanced with user profile later
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate tarot reading"
            )
        
        reading_data = result["reading"]
        return {
            "success": True,
            "card": card,
            "question": question,
            "reading": reading_data["interpretation"],
            "interpretation": reading_data["meaning"],
            "guidance": reading_data["guidance"],
            "practice": reading_data.get("practice", ""),
            "personalized": reading_data.get("personalized", False)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Tarot reading failed: {str(e)}"
        )


@router.get("/i-ching/reading")
async def get_i_ching_reading(
    hexagram_number: int,
    hexagram_name: str,
    hexagram_chinese: str,
    question: str,
    current_user: CurrentUser,
    db: DatabaseSession
) -> Dict[str, Any]:
    """
    Get an I Ching reading for a specific hexagram and question
    
    Args:
        hexagram_number: The hexagram number (1-64)
        hexagram_name: The English name of the hexagram
        hexagram_chinese: The Chinese character for the hexagram
        question: The user's question for the reading
        current_user: Authenticated user (from dependency)
        db: Database session (from dependency)
        
    Returns:
        Dict containing the I Ching reading interpretation
    """
    try:
        # Validate hexagram number
        if not 1 <= hexagram_number <= 64:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hexagram number must be between 1 and 64"
            )
        
        # Get I Ching reading
        result = await divination_service.get_i_ching_reading(
            hexagram_number=hexagram_number,
            hexagram_name=hexagram_name,
            hexagram_chinese=hexagram_chinese,
            question=question,
            user_profile=None  # Could be enhanced with user profile later
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate I Ching reading"
            )
        
        reading_data = result["reading"]
        return {
            "success": True,
            "hexagram": {
                "number": hexagram_number,
                "name": hexagram_name,
                "chinese": hexagram_chinese
            },
            "question": question,
            "reading": reading_data.get("prompt_template", ""),
            "interpretation": f"Hexagram {hexagram_number}: {hexagram_name}",
            "advice": "Trust your intuition and the ancient wisdom of the I Ching",
            "personalized": reading_data.get("personalized", False)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"I Ching reading failed: {str(e)}"
        )


@router.get("/tarot/cards")
async def get_supported_tarot_cards(
    current_user: CurrentUser,
    db: DatabaseSession
) -> Dict[str, Any]:
    """
    Get list of supported tarot cards
    
    Args:
        current_user: Authenticated user (from dependency)
        db: Database session (from dependency)
        
    Returns:
        Dict containing list of supported tarot cards
    """
    try:
        cards = divination_service.get_supported_tarot_cards()
        return {
            "success": True,
            "supported_cards": cards,
            "total_cards": len(cards)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tarot cards: {str(e)}"
        )


@router.get("/summary")
async def get_divination_summary(
    current_user: CurrentUser,
    db: DatabaseSession
) -> Dict[str, Any]:
    """
    Get a summary of available divination features
    
    Args:
        current_user: Authenticated user (from dependency)
        db: Database session (from dependency)
        
    Returns:
        Dict containing divination feature summary
    """
    try:
        summary = await divination_service.get_divination_summary()
        return {
            "success": True,
            "summary": summary,
            "available_features": [
                "tarot_readings",
                "i_ching_readings",
                "spiritual_guidance"
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get divination summary: {str(e)}"
        )
