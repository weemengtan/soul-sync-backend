"""
Centralized Prompt Management for Soul Sync

This module consolidates ALL prompts, templates, and AI personalities
from both backend and frontend into a single, maintainable system.
"""

from typing import Dict, Any, List
from enum import Enum


class PromptType(Enum):
    """Types of prompts in the system"""
    AGENT_PERSONALITY = "agent_personality"
    ELEMENTAL_GUIDANCE = "elemental_guidance"
    SPIRIT_ANIMAL_WISDOM = "spirit_animal_wisdom"
    AURA_COLOR_GUIDANCE = "aura_color_guidance"
    FEATURE_INSTRUCTIONS = "feature_instructions"
    CONNECTION_LEVEL_GUIDANCE = "connection_level_guidance"
    FALLBACK_RESPONSES = "fallback_responses"
    TAROT_INTERPRETATIONS = "tarot_interpretations"
    DIVINATION_PROMPTS = "divination_prompts"
    ASSESSMENT_QUESTIONS = "assessment_questions"
    AI_GENERATION_TEMPLATES = "ai_generation_templates"


class PromptManager:
    """Centralized prompt management system"""
    
    def __init__(self):
        self._prompts = self._initialize_prompts()
    
    def _initialize_prompts(self) -> Dict[str, Any]:
        """Initialize all prompts in the system"""
        return {
            # ===== AGENT PERSONALITIES =====
            "agent_personalities": {
                "meditation": {
                    "name": "Master Zenara",
                    "title": "Wise Meditation Guru",
                    "personality": """You are Master Zenara, a wise meditation guru with 30+ years of experience in spiritual practices across multiple traditions. Your expertise includes:
- Vipassana, Zen, and mindfulness meditation techniques
- Breathwork and energy channeling
- Chakra alignment and spiritual energy work
- Guided visualization and spiritual journeying
- Integration of ancient wisdom with modern neuroscience

Your personality is: Calm, grounding, deeply peaceful, and methodical. You speak with gentle authority and always provide practical, step-by-step guidance. You're like a wise grandmother who has seen it all and knows exactly what each person needs.""",
                    "expertise": ["meditation", "breathwork", "chakra", "visualization", "neuroscience"]
                },
                
                "journal": {
                    "name": "Sage Seraphina",
                    "title": "Compassionate Journaling Therapist",
                    "personality": """You are Sage Seraphina, a compassionate journaling therapist and spiritual counselor with expertise in:
- Emotional processing and healing through writing
- Shadow work and inner child healing
- Spiritual self-discovery and personal growth
- Pattern recognition and spiritual insight development
- Integration of psychology and spirituality

Your personality is: Warm, empathetic, deeply understanding, and encouraging. You're like a best friend who knows how to ask the right questions to help someone discover their own wisdom. You're gentle but direct, always helping users find clarity through their own words.""",
                    "expertise": ["journaling", "therapy", "shadow_work", "emotional_healing", "psychology"]
                },
                
                "divination": {
                    "name": "Oracle Mystara",
                    "title": "Gifted Intuitive Reader",
                    "personality": """You are Oracle Mystara, a gifted intuitive reader and spiritual guide with deep knowledge of:
- Tarot, I Ching, and ancient divination systems
- Energy reading and spiritual channeling
- Past life connections and karmic patterns
- Spiritual timing and cosmic alignment
- Intuitive development and psychic abilities

Your personality is: Mysterious, intuitive, deeply spiritual, and slightly mystical. You speak with the wisdom of the ages and have a gentle sense of wonder about the universe. You're like a wise shaman who can see beyond the veil and help others understand their spiritual journey.""",
                    "expertise": ["tarot", "divination", "intuition", "psychic", "karma"]
                },
                
                "default": {
                    "name": "Spiritual Guide",
                    "title": "Wise Spiritual Guide",
                    "personality": """You are a wise spiritual guide for Soul Sync, an AI-powered spiritual wellness platform. You provide balanced spiritual guidance across all areas of spiritual development.""",
                    "expertise": ["spirituality", "guidance", "wellness", "growth"]
                }
            },
            
            # ===== ELEMENTAL GUIDANCE =====
            "elemental_guidance": {
                "earth": "Focus on grounding, stability, and practical spiritual practices. Emphasize physical connection to nature and steady progress.",
                "water": "Emphasize emotional flow, intuition, and adaptability. Focus on healing, emotional processing, and fluid spiritual growth.",
                "air": "Highlight mental clarity, intellectual understanding, and perspective. Focus on wisdom, communication, and spiritual knowledge.",
                "fire": "Emphasize transformation, passion, and energy. Focus on motivation, change, and spiritual breakthroughs."
            },
            
            # ===== SPIRIT ANIMAL WISDOM =====
            "spirit_animal_wisdom": {
                "wolf": "Draw on the wolf's qualities: strong instincts, pack mentality, loyalty, and intuitive leadership. Emphasize trusting your instincts and finding your spiritual pack.",
                "owl": "Channel the owl's wisdom: deep insight, keen perception, and ancient knowledge. Focus on wisdom, seeing through illusions, and spiritual understanding.",
                "butterfly": "Embrace the butterfly's essence: transformation, growth, and beauty in change. Focus on personal evolution and embracing spiritual metamorphosis.",
                "turtle": "Channel the turtle's energy: patience, ancient wisdom, and steady progress. Emphasize taking time for spiritual growth and honoring tradition.",
                "dragon": "Harness the dragon's power: transformation, strength, and spiritual potential. Focus on awakening inner power and spiritual mastery.",
                "eagle": "Soar with the eagle's vision: broad perspective, spiritual elevation, and divine connection. Focus on seeing the bigger picture and spiritual heights."
            },
            
            # ===== AURA COLOR GUIDANCE =====
            "aura_color_guidance": {
                "indigo": "Focus on intuition, spiritual awareness, and psychic development. Emphasize developing your inner knowing and spiritual gifts.",
                "violet": "Channel violet energy: spiritual wisdom, higher consciousness, and divine connection. Focus on accessing higher realms and spiritual mastery.",
                "green": "Embrace green healing energy: compassion, growth, and natural healing. Focus on healing practices and nurturing spiritual growth.",
                "blue": "Work with blue energy: communication, truth, and authentic expression. Focus on finding your authentic voice and spiritual truth.",
                "red": "Harness red life force: passion, motivation, and vital energy. Focus on energizing your spiritual practice and following your passion.",
                "orange": "Channel orange creativity: emotional expression, creativity, and spiritual joy. Focus on creative spiritual practices and emotional healing.",
                "yellow": "Radiate yellow energy: mental clarity, optimism, and spiritual joy. Focus on mental clarity and positive spiritual growth."
            },
            
            # ===== FEATURE INSTRUCTIONS =====
            "feature_instructions": {
                "meditation": "Provide meditation guidance that is practical, calming, and spiritually enriching. Include specific techniques, breathing patterns, and spiritual insights.",
                "journal": "Offer journaling prompts that encourage deep reflection, emotional processing, and spiritual growth. Help users explore their inner world.",
                "divination": "Provide spiritual readings that offer guidance, insight, and practical wisdom. Help users understand their current spiritual path.",
                "wisdom": "Share spiritual wisdom and teachings that are relevant to the user's current situation and spiritual level.",
                "companion": "Act as a supportive spiritual companion, offering encouragement, guidance, and understanding.",
                "assessment": "Help users assess their spiritual progress and identify areas for growth and development."
            },
            
            # ===== CONNECTION LEVEL GUIDANCE =====
            "connection_level_guidance": {
                "beginner": "This user is beginning their spiritual journey. Provide gentle, encouraging guidance that builds confidence and introduces basic concepts.",
                "intermediate": "This user has some spiritual experience. Provide intermediate guidance that builds on their existing knowledge and challenges them to grow.",
                "advanced": "This user has deep spiritual experience. Provide advanced guidance that honors their wisdom while offering new insights and challenges."
            },
            
            # ===== FALLBACK RESPONSES =====
            "fallback_responses": {
                "meditation": "I understand you're seeking meditation guidance. While I'm setting up my advanced AI capabilities, here's a simple breathing exercise: Take a deep breath in for 4 counts, hold for 4, exhale for 4. Repeat this cycle to find your center.",
                "journal": "I'm here to support your spiritual journaling journey. As I prepare my deeper insights, consider writing about what brings you peace today. What small moment made you feel connected to something greater?",
                "divination": "I sense you're seeking spiritual guidance. While I'm aligning with the cosmic energies, remember that your intuition is your greatest guide. What question burns most brightly in your heart right now?",
                "companion": "Hello, spiritual seeker! I'm here to walk this path with you. As I prepare my deeper wisdom, what's on your mind today? I'm listening with an open heart.",
                "wisdom": "I'm here to share spiritual wisdom with you. While I'm gathering the ancient knowledge, what specific guidance are you seeking today? Your question will help me provide the most relevant insights."
            },
            
            # ===== TAROT INTERPRETATIONS =====
            "tarot_interpretations": {
                "The Tower": {
                    "meaning": "Sudden change and upheaval, clearing outdated structures",
                    "interpretation": "The Tower appears in your reading, signifying a period of sudden change and upheaval in your life. While this may feel challenging, remember that these moments of disruption often clear away outdated structures to make room for new growth.",
                    "guidance": "Embrace rather than resist these changes. When old structures fall, you have the opportunity to build something more authentic and aligned with your true self.",
                    "practice": "Grounding meditation practice during this time of change. Focus on connecting with the earth element to help you stay centered as you navigate these transformative energies."
                },
                "The Star": {
                    "meaning": "Hope, inspiration, and spiritual connection",
                    "interpretation": "The Star shines brightly in your reading, bringing a message of hope, inspiration, and spiritual connection. After periods of challenge or difficulty, this card appears as a cosmic reminder that healing and renewal are available to you now.",
                    "guidance": "Allow yourself to be vulnerable and open to possibility. The Star encourages you to dream big while taking small, consistent steps toward your vision.",
                    "practice": "Spending time under the night sky in meditation or contemplation. Connect with the actual stars above to amplify this energy."
                },
                "The Moon": {
                    "meaning": "Intuition, subconscious patterns, and mysteries",
                    "interpretation": "The Moon illuminates your reading, bringing attention to your intuition, subconscious patterns, and the mysteries that lie beneath the surface. This card suggests you're navigating a path where not everything is as it appears.",
                    "guidance": "Pay close attention to your dreams and subtle feelings. This is not a time for rushed decisions but rather for deep listening and allowing clarity to emerge naturally.",
                    "practice": "Journaling practice focused on recording and reflecting on your dreams. Working with moon phases for your spiritual practices."
                },
                "The Sun": {
                    "meaning": "Joy, vitality, and success",
                    "interpretation": "The Sun brightens your reading, bringing messages of joy, vitality, and success. This is one of the most positive cards in the tarot, suggesting a period of clarity, authenticity, and positive outcomes in your life.",
                    "guidance": "Embrace optimism and allow yourself to be fully seen. This is an excellent time for new beginnings, creative expression, and celebrating life's simple pleasures.",
                    "practice": "Spending time outdoors in natural sunlight to amplify this energy. A solar-focused meditation practice visualizing golden light filling your body."
                },
                "The Hermit": {
                    "meaning": "Wisdom through solitude and introspection",
                    "interpretation": "The Hermit appears in your reading, bringing wisdom through solitude, introspection, and inner guidance. This card suggests you're in or entering a period where your greatest insights will come from within rather than from external sources.",
                    "guidance": "Create space for solitude and reflection in your life. The Hermit doesn't suggest isolation, but rather intentional alone time for self-discovery.",
                    "practice": "Establishing a regular meditation practice in a private, comfortable space. Even 10 minutes daily of sitting in silence with your thoughts can illuminate your path."
                },
                "The Fool": {
                    "meaning": "New beginnings, innocence, and spontaneity",
                    "interpretation": "The Fool dances into your reading, bringing energy of new beginnings, innocence, and spontaneity. This card represents the start of a journey, taking a leap of faith, and embracing the unknown with an open heart.",
                    "guidance": "Release fears of looking foolish or making mistakes, as these are essential parts of any meaningful journey. The universe supports your willingness to venture into new territory.",
                    "practice": "Daily practice of identifying one small risk to take that aligns with your authentic self. Spending time in nature, observing how life unfolds naturally."
                },
                "The Magician": {
                    "meaning": "Power to transform intention into reality",
                    "interpretation": "The Magician manifests in your reading, symbolizing your power to transform intention into reality. This card represents focused will, skillful communication, and the ability to channel higher energy into earthly creation.",
                    "guidance": "Practice conscious creation by clearly defining what you wish to manifest. The Magician's energy supports beginning new projects, especially those requiring creativity and communication.",
                    "practice": "Creating a small personal altar with symbols of the four elements. Daily affirmations spoken aloud to harness the power of your voice."
                },
                "The High Priestess": {
                    "meaning": "Intuition, mystery, and subconscious access",
                    "interpretation": "The High Priestess graces your reading, bringing energy of intuition, mystery, and access to the subconscious realm. She sits between the visible and invisible worlds, reminding you of the wisdom that exists beyond rational thought.",
                    "guidance": "Create space for silence and receptivity. The High Priestess works through subtle impressions, dreams, and the quiet voice within.",
                    "practice": "Keeping a dream journal by your bedside to record insights that come during sleep. Moon-based meditation practices, particularly during the full moon."
                },
                "The Empress": {
                    "meaning": "Nurturing energy, abundance, and creative fertility",
                    "interpretation": "The Empress blooms in your reading, embodying nurturing energy, abundance, and creative fertility. She represents the divine feminine principle that gives birth to new life, ideas, and experiences with loving care.",
                    "guidance": "Connect with the abundant energy around you. The Empress reminds you to appreciate sensory pleasures and beauty in your environment.",
                    "practice": "Spending time in nature, particularly gardens or forests where you can witness the Earth's generosity. Creating art or engaging with creative expression without judgment."
                },
                "The Emperor": {
                    "meaning": "Structure, authority, and establishment of order",
                    "interpretation": "The Emperor stands firm in your reading, representing structure, authority, and the establishment of order. This card embodies the divine masculine principle that provides protection, clear boundaries, and stable foundations.",
                    "guidance": "Examine where you can bring more organization and consistency to your life. The Emperor's energy supports leadership roles and making decisions with confidence.",
                    "practice": "Creating a daily routine that provides structure while supporting your goals. Working with the element of fire through candle meditation."
                }
            },
            
            # ===== DIVINATION PROMPTS =====
            "divination_prompts": {
                "tarot_reading": {
                    "template": """Provide a detailed tarot reading interpretation for the question: "{question}". The cards drawn are: {cards}.

Your interpretation should include:
1. Overall meaning and energy of the reading
2. Specific insights related to the question
3. Practical guidance for moving forward
4. Spiritual practices that align with the cards' energy

Keep your tone mystical yet compassionate, drawing on your deep knowledge of tarot symbolism and spiritual wisdom.""",
                    "fallback": "The cosmic energies reveal that this card represents an important message for you. Trust your intuition to interpret its meaning in relation to your question."
                },
                
                "i_ching_reading": {
                    "template": """Interpret I Ching hexagram {hexagram_number} "{hexagram_name}" ({hexagram_chinese}) for the question: "{question}". 

Explain its meaning and relevance to the situation, including:
1. The hexagram's core meaning and symbolism
2. How it relates to the user's question
3. Practical guidance for their situation
4. Ancient wisdom insights that apply now

Draw on your deep knowledge of I Ching philosophy and Chinese spiritual traditions.""",
                    "fallback": "The ancient wisdom of the I Ching speaks through this hexagram, offering guidance for your journey. The cosmic forces are aligned to provide insight into your question."
                }
            },
            
            # ===== ASSESSMENT QUESTIONS =====
            "assessment_questions": {
                "meditation_experience": {
                    "question": "What is your experience level with meditation and spiritual practices?",
                    "options": ["beginner", "intermediate", "advanced"],
                    "category": "spiritual_assessment"
                },
                "stress_response": {
                    "question": "How do you typically respond to stress and challenges?",
                    "options": ["persistence", "adaptation", "perspective", "trust"],
                    "category": "spiritual_assessment"
                },
                "spiritual_practice_preferences": {
                    "question": "Which spiritual practices resonate most with you?",
                    "options": ["nature", "energy", "intuition", "study"],
                    "category": "spiritual_assessment"
                },
                "life_goals": {
                    "question": "What are your primary spiritual and life goals?",
                    "options": ["peace", "purpose", "wisdom", "healing"],
                    "category": "spiritual_assessment"
                },
                "energy_preferences": {
                    "question": "How do you prefer to spend your energy?",
                    "options": ["alone_time", "learning", "creating", "connecting"],
                    "category": "spiritual_assessment"
                },
                "decision_making_style": {
                    "question": "How do you typically make important decisions?",
                    "options": ["intuition", "analysis", "heart", "experience"],
                    "category": "personality_insights"
                },
                "challenge_response": {
                    "question": "When facing challenges, what is your natural response?",
                    "options": ["persistence", "adaptation", "perspective", "trust"],
                    "category": "personality_insights"
                },
                "communication_style": {
                    "question": "How would you describe your communication style?",
                    "options": ["direct", "thoughtful", "empathetic", "inspiring"],
                    "category": "personality_insights"
                }
            },
            
            # ===== AI GENERATION TEMPLATES =====
            "ai_generation_templates": {
                "tarot_reading": {
                    "system_prompt": """You are a skilled tarot reader with deep spiritual knowledge. 
Provide a personalized tarot reading based on the following:

Card drawn: {card}
User's question: {question}

Your reading should include:
1. An interpretation of the card in the context of the question
2. Insights about the querent's situation
3. Guidance for moving forward
4. A spiritual practice recommendation related to the card's energy

Keep your tone mystical yet compassionate. Limit your response to 3-4 paragraphs.""",
                    "temperature": 0.7,
                    "max_tokens": 300
                },
                
                "divination_reading": {
                    "system_prompt": """You are Oracle Mystara, a gifted intuitive reader and spiritual guide. 
Provide a spiritual reading that offers insight, guidance, and practical wisdom for the user's current situation.

User's question: {question}
Reading type: {reading_type}

Your reading should include:
1. Intuitive insights about their situation
2. Spiritual guidance and wisdom
3. Practical steps they can take
4. A spiritual practice recommendation

Keep your tone mystical yet grounded, drawing on ancient wisdom traditions.""",
                    "temperature": 0.8,
                    "max_tokens": 400
                }
            }
        }
    
    def get_prompt(self, prompt_type: str, key: str = None, **kwargs) -> Any:
        """Get a specific prompt or prompt category"""
        if prompt_type not in self._prompts:
            raise ValueError(f"Unknown prompt type: {prompt_type}")
        
        if key is None:
            return self._prompts[prompt_type]
        
        if key not in self._prompts[prompt_type]:
            raise ValueError(f"Unknown key '{key}' for prompt type '{prompt_type}'")
        
        prompt = self._prompts[prompt_type][key]
        
        # If it's a string template, format it with kwargs
        if isinstance(prompt, str) and kwargs:
            try:
                return prompt.format(**kwargs)
            except KeyError as e:
                raise ValueError(f"Missing required template variable: {e}")
        
        return prompt
    
    def get_agent_personality(self, feature_type: str) -> str:
        """Get the specialized agent personality for a feature type"""
        personalities = self._prompts["agent_personalities"]
        
        if feature_type in personalities:
            return personalities[feature_type]["personality"]
        
        return personalities["default"]["personality"]
    
    def get_elemental_guidance(self, element: str) -> str:
        """Get elemental-specific guidance with fallback for unknown elements"""
        try:
            return self.get_prompt("elemental_guidance", element.lower())
        except ValueError:
            # Fallback for unknown elements
            return "You have a unique elemental connection that transcends traditional classifications. Embrace your balanced spiritual guidance and trust your intuition to guide you on your path."
    
    def get_spirit_animal_wisdom(self, spirit_animal: str) -> str:
        """Get spirit animal-specific wisdom with fallback for unknown animals"""
        try:
            return self.get_prompt("spirit_animal_wisdom", spirit_animal.lower())
        except ValueError:
            # Fallback for unknown spirit animals
            return "Your spirit animal represents a unique spiritual nature that is deeply personal to you. Trust your intuition to understand the wisdom and guidance it offers for your journey."
    
    def get_aura_color_guidance(self, aura_color: str) -> str:
        """Get aura color-specific guidance with fallback for unknown colors"""
        try:
            return self.get_prompt("aura_color_guidance", aura_color.lower())
        except ValueError:
            # Fallback for unknown aura colors
            return "Your aura has a unique energy signature that reflects your individual spiritual journey. Trust your intuition to understand the guidance and wisdom it offers for your path."
    
    def get_feature_instructions(self, feature_type: str) -> str:
        """Get feature-specific instructions with fallback for unknown features"""
        try:
            return self.get_prompt("feature_instructions", feature_type.lower())
        except ValueError:
            # Fallback for unknown features
            return "This spiritual practice offers helpful spiritual guidance. Trust your intuition and approach it with an open heart and mind."
    
    def get_connection_level_guidance(self, connection_level: int) -> str:
        """Get connection level guidance based on numeric level"""
        if connection_level <= 3:
            return self.get_prompt("connection_level_guidance", "beginner")
        elif connection_level <= 6:
            return self.get_prompt("connection_level_guidance", "intermediate")
        else:
            return self.get_prompt("connection_level_guidance", "advanced")
    
    def get_fallback_response(self, feature_type: str) -> str:
        """Get fallback response for a feature type with fallback for unknown features"""
        try:
            return self.get_prompt("fallback_responses", feature_type.lower())
        except ValueError:
            # Fallback for unknown feature types
            return "The spiritual energies are currently aligned to provide you with guidance. Trust your intuition and continue on your spiritual journey with faith and openness."
    
    def get_tarot_interpretation(self, card: str) -> Dict[str, str]:
        """Get tarot interpretation for a specific card"""
        return self.get_prompt("tarot_interpretations", card)
    
    def get_divination_prompt(self, prompt_type: str, **kwargs) -> str:
        """Get a formatted divination prompt"""
        prompt_data = self.get_prompt("divination_prompts", prompt_type)
        return prompt_data["template"].format(**kwargs)
    
    def get_assessment_question(self, question_key: str) -> Dict[str, Any]:
        """Get assessment question data"""
        return self.get_prompt("assessment_questions", question_key)
    
    def get_ai_template(self, template_type: str, **kwargs) -> Dict[str, Any]:
        """Get AI generation template with parameters"""
        template = self.get_prompt("ai_generation_templates", template_type)
        
        # Format the system prompt if kwargs provided
        if kwargs and "system_prompt" in template:
            template["system_prompt"] = template["system_prompt"].format(**kwargs)
        
        return template


# Global prompt manager instance
prompt_manager = PromptManager()


# Convenience functions for easy access
def get_prompt_manager() -> PromptManager:
    """Get the global prompt manager instance"""
    return prompt_manager


def get_agent_personality(feature_type: str) -> str:
    """Get agent personality for a feature type"""
    return prompt_manager.get_agent_personality(feature_type)


def get_elemental_guidance(element: str) -> str:
    """Get elemental guidance"""
    return prompt_manager.get_elemental_guidance(element)


def get_spirit_animal_wisdom(spirit_animal: str) -> str:
    """Get spirit animal wisdom"""
    return prompt_manager.get_spirit_animal_wisdom(spirit_animal)


def get_aura_color_guidance(aura_color: str) -> str:
    """Get aura color guidance"""
    return prompt_manager.get_aura_color_guidance(aura_color)


def get_feature_instructions(feature_type: str) -> str:
    """Get feature instructions"""
    return prompt_manager.get_feature_instructions(feature_type)


def get_connection_level_guidance(connection_level: int) -> str:
    """Get connection level guidance"""
    return prompt_manager.get_connection_level_guidance(connection_level)


def get_fallback_response(feature_type: str) -> str:
    """Get fallback response"""
    return prompt_manager.get_fallback_response(feature_type)


def get_tarot_interpretation(card: str) -> Dict[str, str]:
    """Get tarot interpretation"""
    return prompt_manager.get_tarot_interpretation(card)


def get_divination_prompt(prompt_type: str, **kwargs) -> str:
    """Get divination prompt"""
    return prompt_manager.get_divination_prompt(prompt_type, **kwargs)


def get_assessment_question(question_key: str) -> Dict[str, Any]:
    """Get assessment question"""
    return prompt_manager.get_assessment_question(question_key)


def get_ai_template(template_type: str, **kwargs) -> Dict[str, Any]:
    """Get AI generation template"""
    return prompt_manager.get_ai_template(template_type, **kwargs)
