"""
Divination Service for Soul Sync

Handles all tarot readings, I Ching interpretations, and divination functionality.
This service consolidates all divination logic that was previously in the frontend.
"""

from typing import Dict, Any, List, Optional
from app.core.prompts import (
    get_tarot_interpretation,
    get_divination_prompt,
    get_ai_template
)


class DivinationService:
    """Service for handling all divination and spiritual reading functionality"""
    
    def __init__(self):
        self.supported_tarot_cards = [
            "The Tower", "The Star", "The Moon", "The Sun", "The Hermit",
            "The Fool", "The Magician", "The High Priestess", "The Empress", "The Emperor"
        ]
    
    async def get_tarot_reading(
        self,
        card: str,
        question: str,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get a tarot reading for a specific card and question
        
        Args:
            card: The tarot card drawn
            question: User's question
            user_profile: Optional user profile for personalization
            
        Returns:
            Tarot reading with interpretation, guidance, and practice
        """
        
        # Get the stored interpretation from centralized prompts
        try:
            interpretation_data = get_tarot_interpretation(card)
            
            # Build personalized reading
            reading = {
                "card": card,
                "question": question,
                "meaning": interpretation_data["meaning"],
                "interpretation": interpretation_data["interpretation"],
                "guidance": interpretation_data["guidance"],
                "practice": interpretation_data["practice"],
                "personalized": False
            }
            
            # If user profile provided, add personalization context
            if user_profile:
                reading["personalized"] = True
                reading["user_context"] = {
                    "element": user_profile.get("dominantElement"),
                    "spirit_animal": user_profile.get("spiritAnimal"),
                    "aura_color": user_profile.get("auraColor")
                }
            
            return {
                "success": True,
                "reading": reading,
                "source": "stored_interpretation"
            }
            
        except (KeyError, ValueError):
            # Fallback for unknown cards
            return {
                "success": True,
                "reading": {
                    "card": card,
                    "question": question,
                    "meaning": "Cosmic guidance and spiritual insight",
                    "interpretation": "The cosmic energies reveal that this card represents an important message for you. Trust your intuition to interpret its meaning in relation to your question.",
                    "guidance": "The universe is guiding you toward the answers you seek, even if the path isn't immediately clear. Take time to reflect on how this card's energy resonates with your current situation.",
                    "practice": "Meditation and contemplation on the card's symbolism will reveal deeper insights when you're ready to receive them.",
                    "personalized": False
                },
                "source": "fallback_interpretation"
            }
    
    async def get_i_ching_reading(
        self,
        hexagram_number: int,
        hexagram_name: str,
        hexagram_chinese: str,
        question: str,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get an I Ching reading for a specific hexagram
        
        Args:
            hexagram_number: The hexagram number
            hexagram_name: English name of the hexagram
            hexagram_chinese: Chinese characters
            question: User's question
            user_profile: Optional user profile for personalization
            
        Returns:
            I Ching reading with interpretation and guidance
        """
        
        # Get the divination prompt template
        try:
            prompt_template = get_divination_prompt(
                "i_ching_reading",
                hexagram_number=hexagram_number,
                hexagram_name=hexagram_name,
                hexagram_chinese=hexagram_chinese,
                question=question
            )
            
            # For now, return the structured prompt
            # In the future, this could be sent to an AI service for interpretation
            reading = {
                "hexagram_number": hexagram_number,
                "hexagram_name": hexagram_name,
                "hexagram_chinese": hexagram_chinese,
                "question": question,
                "prompt_template": prompt_template,
                "personalized": user_profile is not None
            }
            
            if user_profile:
                reading["user_context"] = {
                    "element": user_profile.get("dominantElement"),
                    "spirit_animal": user_profile.get("spiritAnimal"),
                    "aura_color": user_profile.get("auraColor")
                }
            
            return {
                "success": True,
                "reading": reading,
                "source": "prompt_template"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to generate I Ching reading: {str(e)}",
                "source": "error"
            }
    
    async def get_ai_generated_tarot_reading(
        self,
        card: str,
        question: str,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get an AI-generated tarot reading (when AI services are available)
        
        Args:
            card: The tarot card drawn
            question: User's question
            user_profile: Optional user profile for personalization
            
        Returns:
            AI-generated tarot reading
        """
        
        try:
            # Get the AI generation template
            template = get_ai_template("tarot_reading", card=card, question=question)
            
            # This would typically be sent to an AI service
            # For now, return the template structure
            return {
                "success": True,
                "template": template,
                "card": card,
                "question": question,
                "source": "ai_template",
                "personalized": user_profile is not None
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to generate AI tarot reading: {str(e)}",
                "source": "error"
            }
    
    def get_supported_tarot_cards(self) -> List[str]:
        """Get list of supported tarot cards"""
        return self.supported_tarot_cards.copy()
    
    def validate_tarot_card(self, card: str) -> bool:
        """Validate if a tarot card is supported"""
        return card in self.supported_tarot_cards
    
    async def get_divination_summary(
        self,
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get a summary of available divination methods
        
        Args:
            user_profile: Optional user profile for personalization
            
        Returns:
            Summary of divination options
        """
        
        summary = {
            "available_methods": {
                "tarot": {
                    "description": "Traditional tarot card readings for spiritual guidance",
                    "cards_available": len(self.supported_tarot_cards),
                    "personalization": True
                },
                "i_ching": {
                    "description": "Ancient Chinese divination using hexagrams",
                    "personalization": True
                }
            },
            "user_context": None
        }
        
        if user_profile:
            summary["user_context"] = {
                "element": user_profile.get("dominantElement"),
                "spirit_animal": user_profile.get("spiritAnimal"),
                "aura_color": user_profile.get("auraColor"),
                "connection_level": user_profile.get("connectionLevel")
            }
        
        return summary
