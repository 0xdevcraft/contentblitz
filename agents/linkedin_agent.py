# agents/linkedin_agent.py
from typing import Dict, Any, List, Optional
import openai
import os
from datetime import datetime, time

class LinkedInAgent:
    """
    Generates platform-optimized LinkedIn posts and social media content
    Creates multiple style variations and provides engagement tips
    """
    
    def __init__(self, brand_voice_manager):
        self.brand_voice_manager = brand_voice_manager
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview")
        
        # Best posting times for LinkedIn (weekdays, business hours)
        self.best_posting_times = [
            "Tuesday-Thursday, 9-11 AM",
            "Tuesday-Thursday, 12-1 PM",
            "Wednesday, 3-4 PM"
        ]
    
    async def generate(self, query: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """
        Generate LinkedIn post with multiple variations
        """
        
        # Get brand voice settings
        brand_voice = self.brand_voice_manager.get_brand_voice()
        
        # Build context
        context = self._build_context(conversation_history, brand_voice)
        
        # Generate LinkedIn content
        linkedin_prompt = f"""You are an expert LinkedIn content creator who understands professional social media engagement.

Topic/Request: {query}

Brand Voice:
- Tone: {brand_voice.get('tone', 'professional')}
- Industry: {brand_voice.get('industry', 'technology')}
- Target Audience: {brand_voice.get('target_audience', 'B2B decision makers')}

{context}

Create a compelling LinkedIn post with the following:

1. **Main Post** (150-200 words):
   - Start with a strong hook
   - Provide value or insight
   - Include a clear call-to-action
   - Use line breaks for readability
   - Maintain {brand_voice.get('tone', 'professional')} tone

2. **Three Style Variations**:
   a) **Storytelling Version**: Personal narrative or case study approach
   b) **Educational Version**: Tips, how-to, or insights-driven
   c) **Thought Leadership Version**: Industry perspective or bold opinion

3. **Hashtags**: 3-5 relevant, high-engagement hashtags

4. **Engagement Tips**: 2-3 specific tips to maximize reach

Format each section clearly. Make the content authentic, engaging, and aligned with the brand voice."""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"You are a LinkedIn content expert specializing in {brand_voice.get('industry', 'technology')} industry posts that drive engagement."},
                    {"role": "user", "content": linkedin_prompt}
                ],
                temperature=0.8,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            
            # Parse the generated content
            main_post = self._extract_main_post(content)
            variations = self._extract_variations(content)
            hashtags = self._extract_hashtags(content)
            engagement_tips = self._extract_engagement_tips(content)
            
            # Calculate character count
            character_count = len(main_post)
            
            result = {
                "main_post": main_post,
                "variations": variations,
                "hashtags": hashtags,
                "character_count": character_count,
                "engagement_tips": engagement_tips,
                "best_posting_times": self.best_posting_times,
                "platform": "LinkedIn",
                "timestamp": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"Error generating LinkedIn content: {e}")
            return {
                "main_post": "Error generating LinkedIn post. Please try again.",
                "error": str(e),
                "variations": {},
                "hashtags": [],
                "timestamp": datetime.now().isoformat()
            }
    
    def _build_context(self, conversation_history: List[Dict], brand_voice: Dict) -> str:
        """Build context from conversation"""
        
        if not conversation_history:
            return ""
        
        context_parts = ["Recent conversation context:"]
        recent_messages = conversation_history[-3:]
        
        for msg in recent_messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")[:200]
            context_parts.append(f"- {role}: {content}")
        
        return "\n".join(context_parts)
    
    def _extract_main_post(self, content: str) -> str:
        """Extract the main LinkedIn post"""
        
        lines = content.split("\n")
        post_lines = []
        capturing = False
        
        for line in lines:
            # Start capturing after "Main Post" heading
            if "main post" in line.lower() and ("**" in line or "#" in line or line.strip().startswith("1")):
                capturing = True
                continue
            
            # Stop at next major section
            if capturing and any(marker in line.lower() for marker in ["variation", "hashtag", "engagement tip"]):
                if line.strip().startswith(("**", "#", "2", "3", "4")):
                    break
            
            if capturing and line.strip() and not line.strip().startswith(("**Main", "# Main")):
                post_lines.append(line)
        
        main_post = "\n".join(post_lines).strip()
        
        # Fallback: get first substantial paragraph
        if not main_post or len(main_post) < 50:
            paragraphs = content.split("\n\n")
            for para in paragraphs:
                if 50 < len(para.strip()) < 500:
                    main_post = para.strip()
                    break
        
        return main_post
    
    def _extract_variations(self, content: str) -> Dict[str, str]:
        """Extract style variations"""
        
        variations = {
            "storytelling": "",
            "educational": "",
            "thought_leadership": ""
        }
        
        content_lower = content.lower()
        
        # Extract storytelling version
        variations["storytelling"] = self._extract_variation(content, ["storytelling", "story"])
        
        # Extract educational version
        variations["educational"] = self._extract_variation(content, ["educational", "tips", "how-to"])
        
        # Extract thought leadership version
        variations["thought_leadership"] = self._extract_variation(content, ["thought leadership", "leadership", "perspective"])
        
        return variations
    
    def _extract_variation(self, content: str, keywords: List[str]) -> str:
        """Extract a specific variation by keywords"""
        
        lines = content.split("\n")
        variation_lines = []
        capturing = False
        
        for line in lines:
            line_lower = line.lower()
            
            # Start capturing
            if any(keyword in line_lower for keyword in keywords):
                if "**" in line or "#" in line or line.strip().startswith(("a)", "b)", "c)")):
                    capturing = True
                    continue
            
            # Stop at next variation or section
            if capturing:
                if line.strip().startswith(("**", "#", "a)", "b)", "c)", "2.", "3.", "4.")):
                    if not any(keyword in line_lower for keyword in keywords):
                        break
            
            if capturing and line.strip():
                variation_lines.append(line)
        
        return "\n".join(variation_lines).strip()
    
    def _extract_hashtags(self, content: str) -> List[str]:
        """Extract hashtags from content"""
        
        lines = content.split("\n")
        hashtags = []
        
        for line in lines:
            if "hashtag" in line.lower() and ("**" in line or "#" in line):
                # Look at this line and next few lines
                idx = lines.index(line)
                search_lines = lines[idx:idx+5]
                
                for search_line in search_lines:
                    # Find hashtags
                    found_hashtags = [tag.strip() for tag in search_line.split() if tag.startswith("#")]
                    hashtags.extend(found_hashtags)
                
                break
        
        # Clean and deduplicate
        hashtags = [h.strip("#").strip() for h in hashtags]
        hashtags = ["#" + h for h in hashtags if h]
        
        return hashtags[:5]  # Limit to 5
    
    def _extract_engagement_tips(self, content: str) -> List[str]:
        """Extract engagement tips"""
        
        lines = content.split("\n")
        tips = []
        capturing = False
        
        for line in lines:
            if "engagement tip" in line.lower() and ("**" in line or "#" in line or "4" in line):
                capturing = True
                continue
            
            if capturing:
                line = line.strip()
                if line.startswith(("-", "•", "*")) or (line and line[0].isdigit()):
                    tip = line.lstrip("-•*0123456789. ").strip()
                    if tip and len(tip) > 10:
                        tips.append(tip)
                elif not line:
                    continue
                elif line.startswith(("**", "#")):
                    break
        
        return tips[:5]  # Limit to 5 tips
