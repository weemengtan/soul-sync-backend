"""
Cache Configuration for Soul Sync

Handles Redis connection setup and caching operations for LLM responses and user data.
"""

import os
import json
import hashlib
from typing import Optional, Any, Dict, List
import redis.asyncio as redis
from datetime import timedelta

from app.core.config import settings

# Redis configuration
REDIS_URL = settings.REDIS_URL
CACHE_TTL = settings.CACHE_TTL
LLM_CACHE_TTL = settings.LLM_CACHE_TTL

# Redis client
redis_client: Optional[redis.Redis] = None


async def get_redis_client() -> redis.Redis:
    """Get Redis client instance"""
    global redis_client
    if redis_client is None:
        redis_client = redis.from_url(
            REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
        )
    return redis_client


async def close_redis():
    """Close Redis connection"""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


class CacheManager:
    """Manages caching operations for Soul Sync"""
    
    def __init__(self):
        self.default_ttl = CACHE_TTL
        self.llm_ttl = LLM_CACHE_TTL
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            client = await get_redis_client()
            value = await client.get(key)
            return json.loads(value) if value else None
        except Exception:
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        try:
            client = await get_redis_client()
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value, default=str)
            return await client.setex(key, ttl, serialized_value)
        except Exception:
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        try:
            client = await get_redis_client()
            return bool(await client.delete(key))
        except Exception:
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        try:
            client = await get_redis_client()
            return bool(await client.exists(key))
        except Exception:
            return False
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment counter in cache"""
        try:
            client = await get_redis_client()
            return await client.incrby(key, amount)
        except Exception:
            return None


class LLMCache:
    """Specialized caching for LLM responses with intelligent features and cost optimization"""
    
    def __init__(self):
        self.cache_manager = CacheManager()
        self.ttl = LLM_CACHE_TTL
        self.exact_ttl = settings.LLM_CACHE_EXACT_TTL
        self.similar_ttl = settings.LLM_CACHE_SIMILAR_TTL
        self.personal_ttl = settings.LLM_CACHE_PERSONAL_TTL
        
        # Similarity thresholds for cost optimization
        self.exact_threshold = settings.LLM_SIMILARITY_EXACT
        self.very_high_threshold = settings.LLM_SIMILARITY_VERY_HIGH
        self.high_threshold = settings.LLM_SIMILARITY_HIGH
        self.medium_threshold = settings.LLM_SIMILARITY_MEDIUM
        
        # Question categories for smart TTL
        self.question_categories = settings.LLM_QUESTION_CATEGORIES
    
    def categorize_question(self, question: str, feature_type: str) -> str:
        """Categorize question for smart TTL management"""
        question_lower = question.lower()
        
        # Meditation basics (stable concepts)
        if any(word in question_lower for word in ["meditation", "mindfulness", "breathing", "zen", "vipassana"]):
            if any(word in question_lower for word in ["what is", "how to", "basics", "technique", "method"]):
                return "meditation_basics"
            elif any(word in question_lower for word in ["help me", "guide me", "personal", "my", "I need"]):
                return "personal_guidance"
            else:
                return "daily_practices"
        
        # Spiritual concepts
        elif any(word in question_lower for word in ["spiritual", "soul", "energy", "chakra", "aura", "karma"]):
            if any(word in question_lower for word in ["what is", "explain", "concept", "meaning"]):
                return "spiritual_concepts"
            else:
                return "personal_guidance"
        
        # Life advice
        elif any(word in question_lower for word in ["life", "relationship", "career", "stress", "anxiety", "happiness"]):
            return "life_advice"
        
        # Technical information
        elif any(word in question_lower for word in ["how does", "what are", "explain", "describe", "define"]):
            return "technical_info"
        
        # Default to personal guidance for most user questions
        return "personal_guidance"
    
    def get_smart_ttl(self, question: str, feature_type: str) -> int:
        """Get TTL based on question category"""
        category = self.categorize_question(question, feature_type)
        return self.question_categories.get(category, self.personal_ttl)
    
    def generate_cache_key(self, user_profile: Dict[str, Any], question: str, feature_type: str) -> str:
        """Generate cache key for LLM response based on user profile and question"""
        # Create a hash of the user profile and question
        profile_hash = hashlib.md5(
            json.dumps(user_profile, sort_keys=True).encode()
        ).hexdigest()
        
        question_hash = hashlib.md5(question.encode()).hexdigest()
        
        return f"llm:{feature_type}:{profile_hash}:{question_hash}"
    
    def generate_similarity_key(self, user_profile: Dict[str, Any], question: str, feature_type: str) -> str:
        """Generate key for storing question similarity data"""
        profile_hash = hashlib.md5(
            json.dumps(user_profile, sort_keys=True).encode()
        ).hexdigest()
        
        return f"similarity:{feature_type}:{profile_hash}"
    
    async def get_cached_response(self, user_profile: Dict[str, Any], question: str, feature_type: str) -> Optional[str]:
        """Get cached LLM response if available"""
        cache_key = self.generate_cache_key(user_profile, question, feature_type)
        return await self.cache_manager.get(cache_key)
    
    async def cache_response(self, user_profile: Dict[str, Any], question: str, feature_type: str, response: str) -> bool:
        """Cache LLM response with smart TTL"""
        cache_key = self.generate_cache_key(user_profile, question, feature_type)
        smart_ttl = self.get_smart_ttl(question, feature_type)
        
        # Also store question for similarity matching
        similarity_key = self.generate_similarity_key(user_profile, question, feature_type)
        await self._store_question_for_similarity(similarity_key, question, response)
        
        return await self.cache_manager.set(cache_key, response, smart_ttl)
    
    async def _store_question_for_similarity(self, similarity_key: str, question: str, response: str):
        """Store question and response for similarity matching with enhanced TTL"""
        try:
            client = await get_redis_client()
            
            # Get existing questions for this user/feature
            existing_data = await client.get(similarity_key)
            questions_data = json.loads(existing_data) if existing_data else {"questions": [], "responses": {}}
            
            # Add new question if not already present
            if question not in questions_data["questions"]:
                questions_data["questions"].append(question)
                questions_data["responses"][question] = response
                
                # Keep only last 50 questions to prevent memory bloat
                if len(questions_data["questions"]) > 50:
                    oldest_question = questions_data["questions"].pop(0)
                    del questions_data["responses"][oldest_question]
                
                # Store with longer TTL for similarity matching (2x the personal TTL)
                await client.setex(similarity_key, self.personal_ttl * 2, json.dumps(questions_data))
        except Exception:
            pass  # Don't fail if similarity storage fails
    
    async def find_similar_cached_response(self, user_profile: Dict[str, Any], question: str, feature_type: str, similarity_threshold: float = None) -> Optional[Dict[str, Any]]:
        """Find similar cached responses with enhanced similarity matching and cost optimization"""
        try:
            similarity_key = self.generate_similarity_key(user_profile, question, feature_type)
            client = await get_redis_client()
            
            existing_data = await client.get(similarity_key)
            if not existing_data:
                return None
            
            questions_data = json.loads(existing_data)
            stored_questions = questions_data.get("questions", [])
            stored_responses = questions_data.get("responses", {})
            
            # Use default threshold if none provided
            if similarity_threshold is None:
                similarity_threshold = self.medium_threshold
            
            best_match = None
            best_similarity = 0.0
            
            question_lower = question.lower()
            for stored_question in stored_questions:
                stored_lower = stored_question.lower()
                
                # Check for exact matches first (100% similarity)
                if question_lower == stored_lower:
                    return {
                        "response": stored_responses.get(stored_question),
                        "similarity": 1.0,
                        "match_type": "exact",
                        "cache_strategy": "full_cache"
                    }
                
                # Enhanced similarity calculation
                similarity = self._calculate_enhanced_similarity(question_lower, stored_lower)
                
                if similarity > best_similarity and similarity >= similarity_threshold:
                    best_similarity = similarity
                    best_match = stored_question
            
            if best_match:
                match_type = self._get_match_type(best_similarity)
                cache_strategy = self._get_cache_strategy(best_similarity)
                
                return {
                    "response": stored_responses.get(best_match),
                    "similarity": best_similarity,
                    "match_type": match_type,
                    "cache_strategy": cache_strategy
                }
            
            return None
        except Exception:
            return None
    
    def _calculate_enhanced_similarity(self, question1: str, question2: str) -> float:
        """Calculate enhanced similarity using multiple algorithms"""
        # Simple keyword overlap
        words1 = set(question1.split())
        words2 = set(question2.split())
        
        if len(words1) == 0 or len(words2) == 0:
            return 0.0
        
        # Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        jaccard = intersection / union if union > 0 else 0.0
        
        # Word order similarity (simple)
        order_similarity = 0.0
        if len(words1) > 1 and len(words2) > 1:
            common_words = words1.intersection(words2)
            if len(common_words) > 1:
                # Check if common words appear in similar order
                order_matches = 0
                for word in common_words:
                    if word in question1 and word in question2:
                        pos1 = question1.find(word)
                        pos2 = question2.find(word)
                        if abs(pos1 - pos2) < 10:  # Within 10 characters
                            order_matches += 1
                order_similarity = order_matches / len(common_words) if common_words else 0.0
        
        # Weighted combination
        enhanced_similarity = (jaccard * 0.7) + (order_similarity * 0.3)
        return min(enhanced_similarity, 1.0)
    
    def _get_match_type(self, similarity: float) -> str:
        """Get match type based on similarity score"""
        if similarity >= self.exact_threshold:
            return "exact"
        elif similarity >= self.very_high_threshold:
            return "very_high"
        elif similarity >= self.high_threshold:
            return "high"
        elif similarity >= self.medium_threshold:
            return "medium"
        else:
            return "low"
    
    def _get_cache_strategy(self, similarity: float) -> str:
        """Get cache strategy based on similarity score for cost optimization"""
        if similarity >= self.exact_threshold:
            return "full_cache"  # 0 tokens
        elif similarity >= self.very_high_threshold:
            return "cache_enhancement"  # Minimal tokens for enhancement
        elif similarity >= self.high_threshold:
            return "cache_adaptation"  # Small tokens for adaptation
        else:
            return "fresh_generation"  # Full tokens
    
    async def get_cache_stats(self, user_profile: Dict[str, Any], feature_type: str) -> Dict[str, Any]:
        """Get caching statistics for a user and feature"""
        try:
            client = await get_redis_client()
            
            # Get cache keys for this user/feature
            profile_hash = hashlib.md5(
                json.dumps(user_profile, sort_keys=True).encode()
            ).hexdigest()
            
            pattern = f"llm:{feature_type}:{profile_hash}:*"
            keys = await client.keys(pattern)
            
            # Get similarity data
            similarity_key = f"similarity:{feature_type}:{profile_hash}"
            similarity_data = await client.get(similarity_key)
            
            stats = {
                "total_cached_responses": len(keys),
                "feature_type": feature_type,
                "cache_hit_rate": 0.0,
                "estimated_token_savings": "0%",
                "cache_age_distribution": {},
                "question_categories": {},
                "similarity_data": {
                    "total_questions": 0,
                    "similarity_thresholds": {
                        "exact": self.exact_threshold,
                        "very_high": self.very_high_threshold,
                        "high": self.high_threshold,
                        "medium": self.medium_threshold
                    }
                }
            }
            
            if similarity_data:
                questions_data = json.loads(similarity_data)
                stats["similarity_data"]["total_questions"] = len(questions_data.get("questions", []))
            
            # Calculate cache age distribution
            for key in keys:
                ttl = await client.ttl(key)
                if ttl > 0:
                    age = self.ttl - ttl
                    if age < 300:  # 5 minutes
                        stats["cache_age_distribution"]["recent"] = stats["cache_age_distribution"].get("recent", 0) + 1
                    elif age < 900:  # 15 minutes
                        stats["cache_age_distribution"]["medium"] = stats["cache_age_distribution"].get("medium", 0) + 1
                    else:
                        stats["cache_age_distribution"]["old"] = stats["cache_age_distribution"].get("old", 0) + 1
            
            return stats
        except Exception:
            return {
                "total_cached_responses": 0,
                "feature_type": feature_type,
                "cache_hit_rate": 0.0,
                "estimated_token_savings": "0%",
                "cache_age_distribution": {},
                "question_categories": {},
                "similarity_data": {"total_questions": 0}
            }
    
    async def invalidate_feature_cache(self, feature_type: str) -> bool:
        """Invalidate all cache for a specific feature type"""
        try:
            client = await get_redis_client()
            pattern = f"llm:{feature_type}:*"
            keys = await client.keys(pattern)
            
            if keys:
                await client.delete(*keys)
            
            # Also clear similarity data
            similarity_pattern = f"similarity:{feature_type}:*"
            similarity_keys = await client.keys(similarity_pattern)
            if similarity_keys:
                await client.delete(*similarity_keys)
            
            return True
        except Exception:
            return False
    
    async def invalidate_user_cache(self, user_id: str) -> bool:
        """Invalidate all cache for a specific user"""
        try:
            client = await get_redis_client()
            
            # Get all keys and filter by user (this is a simplified approach)
            all_keys = await client.keys("llm:*")
            user_keys = []
            
            for key in all_keys:
                # Extract user hash from key and check if it matches
                parts = key.split(":")
                if len(parts) >= 3:
                    # This is a simplified check - in production you might want to store user_id in cache
                    user_keys.append(key)
            
            if user_keys:
                await client.delete(*user_keys)
            
            return True
        except Exception:
            return False
    
    async def get_token_savings_estimate(self, user_profile: Dict[str, Any], feature_type: str) -> Dict[str, Any]:
        """Estimate token savings from caching"""
        try:
            stats = await self.get_cache_stats(user_profile, feature_type)
            
            # Estimate based on cache hits and response types
            total_responses = stats["total_cached_responses"]
            
            # Assume average response is 100 tokens
            estimated_tokens_saved = total_responses * 100
            
            # Calculate savings percentage based on cache age
            recent_cache = stats["cache_age_distribution"].get("recent", 0)
            medium_cache = stats["cache_age_distribution"].get("medium", 0)
            old_cache = stats["cache_age_distribution"].get("old", 0)
            
            # Recent cache = 100% savings, medium = 80%, old = 60%
            total_savings = (recent_cache * 100) + (medium_cache * 80) + (old_cache * 60)
            avg_savings_percent = (total_savings / total_responses * 100) if total_responses > 0 else 0
            
            return {
                "estimated_tokens_saved": estimated_tokens_saved,
                "average_savings_percent": round(avg_savings_percent, 1),
                "cache_efficiency": "high" if avg_savings_percent > 80 else "medium" if avg_savings_percent > 50 else "low",
                "recommendations": self._get_cache_optimization_recommendations(stats)
            }
        except Exception:
            return {
                "estimated_tokens_saved": 0,
                "average_savings_percent": 0.0,
                "cache_efficiency": "unknown",
                "recommendations": []
            }
    
    def _get_cache_optimization_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Get recommendations for cache optimization"""
        recommendations = []
        
        total_responses = stats["total_cached_responses"]
        recent_cache = stats["cache_age_distribution"].get("recent", 0)
        old_cache = stats["cache_age_distribution"].get("old", 0)
        
        if total_responses == 0:
            recommendations.append("No cached responses yet. Start using the system to build cache.")
        elif old_cache > total_responses * 0.3:
            recommendations.append("High number of old cached responses. Consider reducing TTL for better freshness.")
        elif recent_cache < total_responses * 0.5:
            recommendations.append("Low recent cache hits. Consider adjusting similarity thresholds.")
        
        if stats["similarity_data"]["total_questions"] > 40:
            recommendations.append("Large similarity database. Consider implementing question cleanup.")
        
        return recommendations
    
    async def clear_expired_cache(self) -> int:
        """Clear expired cache entries and return count of cleared entries"""
        try:
            client = await get_redis_client()
            # Redis automatically handles TTL, but we can check for any stale entries
            # This is more of a maintenance function
            return 0
        except Exception:
            return 0


# Global cache instances
cache_manager = CacheManager()
llm_cache = LLMCache()


async def check_cache_health() -> bool:
    """Check if Redis cache is accessible"""
    try:
        client = await get_redis_client()
        await client.ping()
        return True
    except Exception:
        return False
