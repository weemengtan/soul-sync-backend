"""
Personalization Service for Soul Sync

Creates intelligent, personalized prompts for Llama 3.2 based on user spiritual profiles.
Each feature has its own specialized LLM agent with distinct personality and expertise.
"""

from typing import Dict, Any
from app.core import FeatureType
from app.core.prompts import (
    get_agent_personality,
    get_elemental_guidance,
    get_spirit_animal_wisdom,
    get_aura_color_guidance,
    get_feature_instructions,
    get_connection_level_guidance
)


class PersonalizationService:
    """Service for personalizing AI responses based on user spiritual profiles"""
    
    async def create_prompt(
        self,
        question: str,
        feature_type: str,
        user_profile: Dict[str, Any]
    ) -> str:
        """
        Create intelligent, personalized prompt for Llama 3.2
        
        Args:
            question: User's question or request
            feature_type: Type of feature (meditation, journal, divination, etc.)
            user_profile: User's spiritual profile
            
        Returns:
            Personalized prompt for Llama 3.2
        """
        
        # Extract profile information
        element = user_profile.get("dominantElement", "unknown")
        spirit_animal = user_profile.get("spiritAnimal", "unknown")
        aura_color = user_profile.get("auraColor", "unknown")
        connection_level = user_profile.get("connectionLevel", 5)
        
        # Get specialized agent personality based on feature type
        agent_personality = get_agent_personality(feature_type)
        
        # Build personalized prompt using centralized prompts
        prompt = f"""{agent_personality}

USER'S SPIRITUAL PROFILE:
- Elemental Nature: {element}
- Spirit Animal: {spirit_animal}
- Aura Color: {aura_color}
- Spiritual Connection Level: {connection_level}/10

FEATURE TYPE: {feature_type}

USER'S QUESTION/REQUEST: {question}

PERSONALIZATION GUIDANCE:
{get_elemental_guidance(element)}
{get_spirit_animal_wisdom(spirit_animal)}
{get_aura_color_guidance(aura_color)}
{get_feature_instructions(feature_type)}
{get_connection_level_guidance(connection_level)}

INSTRUCTIONS:
1. Respond in your unique personality and expertise area
2. Provide guidance that is deeply personalized to this user's spiritual profile
3. Draw on the wisdom of their elemental nature, spirit animal, and aura color
4. Offer practical, actionable spiritual guidance specific to your expertise
5. Keep your response warm, encouraging, and spiritually authentic
6. Use language that resonates with their spiritual connection level
7. Provide specific suggestions, techniques, or insights they can use immediately
8. Always stay true to your specialized role and personality

Please provide your spiritual guidance now:"""

        return prompt.strip()
    
    async def create_meditation_prompt(
        self,
        user_profile: Dict[str, Any],
        session_type: str = "general"
    ) -> str:
        """Create specialized prompt for meditation guidance"""
        base_prompt = await self.create_prompt(
            question=f"I need guidance for a {session_type} meditation session",
            feature_type="meditation",
            user_profile=user_profile
        )
        
        return base_prompt + f"\n\nFocus specifically on meditation techniques, breathing patterns, and spiritual practices that align with their profile."
    
    async def create_journal_prompt(
        self,
        user_profile: Dict[str, Any],
        journal_focus: str = "general reflection"
    ) -> str:
        """Create specialized prompt for journal guidance"""
        base_prompt = await self.create_prompt(
            question=f"I need journaling guidance for {journal_focus}",
            feature_type="journal",
            user_profile=user_profile
        )
        
        return base_prompt + f"\n\nProvide specific journaling prompts, reflection questions, and emotional processing guidance."
    
    async def create_divination_prompt(
        self,
        user_profile: Dict[str, Any],
        reading_type: str = "general guidance"
    ) -> str:
        """Create specialized prompt for divination guidance"""
        base_prompt = await self.create_prompt(
            question=f"I need a {reading_type} divination reading",
            feature_type="divination",
            user_profile=user_profile
        )
        
        return base_prompt + f"\n\nProvide a spiritual reading that offers insight, guidance, and practical wisdom for their current situation."
