# brand/voice_manager.py
from typing import Dict, Any, List, Optional
import openai
import os
from datetime import datetime

class BrandVoiceManager:
    """
    Manages brand voice consistency across all content
    Learns from examples and applies voice settings to generation
    """
    
    def __init__(self):
        self.brand_voice = {
            "tone": "professional",
            "industry": "technology",
            "target_audience": "B2B decision makers",
            "key_values": [],
            "writing_style": {},
            "examples": [],
            "trained": False
        }
        
        openai.api_key = os.getenv("OPENAI_API_KEY")
    
    def set_brand_voice(self, voice_settings: Dict[str, Any]) -> None:
        """
        Set brand voice parameters
        
        Args:
            voice_settings: Dictionary with tone, industry, target_audience, etc.
        """
        self.brand_voice.update(voice_settings)
    
    def get_brand_voice(self) -> Dict[str, Any]:
        """
        Get current brand voice settings
        
        Returns:
            Dictionary with brand voice parameters
        """
        return self.brand_voice.copy()
    
    async def train_from_examples(self, examples: List[str]) -> Dict[str, Any]:
        """
        Train brand voice from example content
        Analyzes writing patterns, tone, and style
        
        Args:
            examples: List of example content pieces
        
        Returns:
            Extracted brand voice characteristics
        """
        
        if not examples:
            return {"error": "No examples provided"}
        
        # Store examples
        self.brand_voice["examples"] = examples
        
        # Analyze examples to extract brand voice
        analysis_prompt = f"""Analyze these content examples and extract the brand voice characteristics:

Examples:
{'---'.join(examples[:3])}  

Identify and provide:
1. Overall Tone (e.g., professional, casual, authoritative, friendly)
2. Writing Style (e.g., concise, detailed, storytelling, data-driven)
3. Key Phrases or terminology commonly used
4. Sentence structure patterns (short/long, simple/complex)
5. Level of formality (1-10 scale)
6. Use of humor or personality (yes/no and examples)
7. Target audience impression

Provide a structured analysis."""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a brand voice analyst expert."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            analysis = response.choices[0].message.content
            
            # Extract key characteristics
            characteristics = self._parse_analysis(analysis)
            
            # Update brand voice with learned characteristics
            self.brand_voice.update({
                "writing_style": characteristics,
                "trained": True,
                "training_date": datetime.now().isoformat(),
                "training_examples_count": len(examples)
            })
            
            return {
                "status": "success",
                "characteristics": characteristics,
                "analysis": analysis,
                "examples_analyzed": len(examples)
            }
            
        except Exception as e:
            print(f"Error training brand voice: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _parse_analysis(self, analysis: str) -> Dict[str, Any]:
        """
        Parse the AI analysis into structured characteristics
        """
        characteristics = {
            "tone": self._extract_field(analysis, "tone"),
            "writing_style": self._extract_field(analysis, "writing style"),
            "key_phrases": self._extract_field(analysis, "key phrases"),
            "sentence_structure": self._extract_field(analysis, "sentence structure"),
            "formality_level": self._extract_field(analysis, "formality"),
            "personality": self._extract_field(analysis, "humor|personality"),
            "target_audience": self._extract_field(analysis, "target audience")
        }
        
        return characteristics
    
    def _extract_field(self, text: str, field_name: str) -> str:
        """
        Extract a specific field from analysis text
        """
        lines = text.split("\n")
        
        for i, line in enumerate(lines):
            if field_name.lower() in line.lower():
                # Get this line and possibly the next
                content = line.split(":", 1)[-1].strip()
                
                # If content is empty, check next line
                if not content and i + 1 < len(lines):
                    content = lines[i + 1].strip()
                
                return content
        
        return ""
    
    def get_voice_prompt_addition(self) -> str:
        """
        Get a prompt addition that describes the brand voice for content generation
        
        Returns:
            String describing the brand voice to be added to generation prompts
        """
        
        if not self.brand_voice.get("trained"):
            # Basic voice description
            return f"""
Brand Voice Guidelines:
- Tone: {self.brand_voice['tone']}
- Industry: {self.brand_voice['industry']}
- Target Audience: {self.brand_voice['target_audience']}

Write in a {self.brand_voice['tone']} tone that resonates with {self.brand_voice['target_audience']} in the {self.brand_voice['industry']} industry.
"""
        
        else:
            # Detailed voice description from training
            style = self.brand_voice.get("writing_style", {})
            
            prompt_addition = f"""
Brand Voice Guidelines (trained from examples):
- Tone: {style.get('tone', self.brand_voice['tone'])}
- Writing Style: {style.get('writing_style', 'balanced')}
- Formality: {style.get('formality_level', 'moderate')}
- Sentence Structure: {style.get('sentence_structure', 'varied')}
- Target Audience: {style.get('target_audience', self.brand_voice['target_audience'])}

Key Characteristics:
{style.get('key_phrases', '')}

Maintain this consistent voice throughout the content.
"""
            return prompt_addition
    
    def reset(self) -> None:
        """
        Reset brand voice to defaults
        """
        self.brand_voice = {
            "tone": "professional",
            "industry": "technology",
            "target_audience": "B2B decision makers",
            "key_values": [],
            "writing_style": {},
            "examples": [],
            "trained": False
        }
