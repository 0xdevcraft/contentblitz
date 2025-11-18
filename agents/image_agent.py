# agents/image_agent.py
from typing import Dict, Any, List, Optional
import openai
import os
from datetime import datetime

class ImageAgent:
    """
    Generates custom visual content using DALL-E 3
    Creates optimized prompts and provides usage recommendations
    """
    
    def __init__(self):
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.image_model = os.getenv("IMAGE_MODEL", "dall-e-3")
        self.default_size = "1024x1024"
        self.default_quality = "standard"  # or "hd"
        
    async def generate(self, query: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """
        Generate image using DALL-E 3
        """
        
        # Build context
        context = self._build_context(conversation_history)
        
        # Optimize the prompt for DALL-E
        optimized_prompt = await self._optimize_prompt(query, context)
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            # Generate image
            response = await client.images.generate(
                model=self.image_model,
                prompt=optimized_prompt,
                size=self._determine_size(query),
                quality=self._determine_quality(query),
                n=1
            )
            
            image_url = response.data[0].url
            revised_prompt = response.data[0].revised_prompt if hasattr(response.data[0], 'revised_prompt') else optimized_prompt
            
            # Generate usage recommendations
            recommendations = await self._generate_recommendations(query, optimized_prompt)
            
            result = {
                "image_url": image_url,
                "original_query": query,
                "optimized_prompt": optimized_prompt,
                "revised_prompt": revised_prompt,
                "size": self._determine_size(query),
                "quality": self._determine_quality(query),
                "usage_recommendations": recommendations,
                "style_notes": self._generate_style_notes(optimized_prompt),
                "timestamp": datetime.now().isoformat(),
                "model": self.image_model
            }
            
            return result
            
        except Exception as e:
            print(f"Error generating image: {e}")
            return {
                "error": str(e),
                "original_query": query,
                "image_url": None,
                "message": "Failed to generate image. Please try again or rephrase your request.",
                "timestamp": datetime.now().isoformat()
            }
    
    async def _optimize_prompt(self, query: str, context: str) -> str:
        """
        Optimize the user's query into an effective DALL-E prompt
        """
        
        optimization_prompt = f"""You are an expert at creating prompts for DALL-E 3 image generation.

User request: {query}

{context}

Transform this request into a detailed, effective DALL-E prompt that will generate a high-quality image.

Guidelines:
- Be specific about style, composition, lighting, and mood
- Include relevant details about colors, perspective, and atmosphere
- Avoid text in images (DALL-E handles text poorly)
- Focus on visual elements and artistic direction
- Keep it under 400 characters
- Make it professional and suitable for business/marketing content

Respond with ONLY the optimized prompt, no explanations."""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert at crafting DALL-E prompts."},
                    {"role": "user", "content": optimization_prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            optimized = response.choices[0].message.content.strip()
            return optimized
            
        except Exception as e:
            print(f"Error optimizing prompt: {e}")
            # Fallback to original query with basic enhancements
            return f"Professional, high-quality image: {query}. Clean composition, good lighting, modern style."
    
    def _build_context(self, conversation_history: List[Dict]) -> str:
        """Build context from conversation"""
        
        if not conversation_history:
            return ""
        
        context_parts = ["Recent context:"]
        recent_messages = conversation_history[-2:]
        
        for msg in recent_messages:
            content = msg.get("content", "")[:150]
            context_parts.append(f"- {content}")
        
        return "\n".join(context_parts)
    
    def _determine_size(self, query: str) -> str:
        """Determine appropriate image size based on query"""
        
        query_lower = query.lower()
        
        # Wide format for banners, headers
        if any(word in query_lower for word in ["banner", "header", "wide", "cover", "landscape"]):
            return "1792x1024"
        
        # Tall format for stories, mobile
        elif any(word in query_lower for word in ["story", "portrait", "tall", "vertical", "mobile"]):
            return "1024x1792"
        
        # Default square
        else:
            return "1024x1024"
    
    def _determine_quality(self, query: str) -> str:
        """Determine image quality based on query"""
        
        query_lower = query.lower()
        
        # Use HD for high-quality requests
        if any(word in query_lower for word in ["high quality", "hd", "detailed", "professional", "print"]):
            return "hd"
        
        return "standard"
    
    async def _generate_recommendations(self, query: str, prompt: str) -> List[str]:
        """Generate usage recommendations for the image"""
        
        recommendations = []
        
        query_lower = query.lower()
        
        # Content type recommendations
        if "blog" in query_lower:
            recommendations.append("Perfect for blog post featured images")
            recommendations.append("Use at the top of your article for maximum impact")
        
        if "social" in query_lower or "linkedin" in query_lower:
            recommendations.append("Optimized for social media sharing")
            recommendations.append("Add text overlay for better engagement")
        
        if "hero" in query_lower or "banner" in query_lower:
            recommendations.append("Ideal for website hero sections")
            recommendations.append("Consider adding headline text overlay")
        
        # General recommendations
        recommendations.append("Ensure proper alt text for accessibility")
        recommendations.append("Compress image before uploading to reduce load time")
        
        # Style-specific recommendations
        if "professional" in prompt.lower():
            recommendations.append("Suitable for corporate and professional contexts")
        
        return recommendations[:6]  # Limit to 6 recommendations
    
    def _generate_style_notes(self, prompt: str) -> Dict[str, str]:
        """Extract style notes from the prompt"""
        
        prompt_lower = prompt.lower()
        
        notes = {
            "style": "modern" if "modern" in prompt_lower else "professional",
            "mood": "neutral",
            "color_palette": "balanced",
            "composition": "standard"
        }
        
        # Detect mood
        if any(word in prompt_lower for word in ["vibrant", "energetic", "dynamic"]):
            notes["mood"] = "energetic"
        elif any(word in prompt_lower for word in ["calm", "peaceful", "serene"]):
            notes["mood"] = "calm"
        elif any(word in prompt_lower for word in ["bold", "striking", "dramatic"]):
            notes["mood"] = "dramatic"
        
        # Detect color palette
        if any(word in prompt_lower for word in ["colorful", "vibrant colors", "bright"]):
            notes["color_palette"] = "vibrant"
        elif any(word in prompt_lower for word in ["monochrome", "black and white", "grayscale"]):
            notes["color_palette"] = "monochrome"
        elif any(word in prompt_lower for word in ["pastel", "soft colors", "muted"]):
            notes["color_palette"] = "pastel"
        
        # Detect composition
        if any(word in prompt_lower for word in ["minimal", "minimalist", "simple"]):
            notes["composition"] = "minimalist"
        elif any(word in prompt_lower for word in ["complex", "detailed", "intricate"]):
            notes["composition"] = "detailed"
        
        return notes
