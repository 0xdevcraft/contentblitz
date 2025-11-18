# agents/blog_agent.py
from typing import Dict, Any, List, Optional
import openai
import os
from datetime import datetime
from utils.seo_analyzer import SEOAnalyzer
import re

class BlogAgent:
    """
    Generates SEO-optimized long-form blog content (1500-2500 words)
    Maintains brand voice consistency and content quality
    """
    
    def __init__(self, vector_store, brand_voice_manager):
        self.vector_store = vector_store
        self.brand_voice_manager = brand_voice_manager
        self.seo_analyzer = SEOAnalyzer()
        
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview")
    
    async def generate(self, query: str, conversation_history: List[Dict] = None, include_seo: bool = True) -> Dict[str, Any]:
        """
        Generate comprehensive blog article
        """
        
        # Get brand voice settings
        brand_voice = self.brand_voice_manager.get_brand_voice()
        
        # Search for related content
        related_content = await self.vector_store.search(query, limit=3, content_type="blog")
        
        # Build context
        context = self._build_context(conversation_history, related_content, brand_voice)
        
        # Generate blog content
        blog_prompt = f"""You are an expert content writer specializing in creating high-quality, engaging blog posts.

Topic/Query: {query}

Brand Voice:
- Tone: {brand_voice.get('tone', 'professional')}
- Industry: {brand_voice.get('industry', 'technology')}
- Target Audience: {brand_voice.get('target_audience', 'B2B decision makers')}

{context}

Write a comprehensive, SEO-optimized blog article (1500-2500 words) with the following structure:

1. **Compelling Title**: Create an engaging, SEO-friendly title (60 characters or less)

2. **Meta Description**: Write a concise meta description (150-160 characters)

3. **Introduction** (150-200 words):
   - Hook the reader
   - Present the problem or opportunity
   - Preview what the article will cover

4. **Main Body** (1200-2000 words):
   - Use clear H2 and H3 subheadings
   - Include actionable insights and examples
   - Break up text with bullet points and numbered lists
   - Maintain consistent brand voice throughout

5. **Conclusion** (150-200 words):
   - Summarize key takeaways
   - Include a clear call-to-action

6. **Keywords**: List 5-8 primary keywords naturally incorporated throughout

Requirements:
- Write in an engaging, {brand_voice.get('tone', 'professional')} tone
- Use concrete examples and data where relevant
- Make it actionable and valuable for readers
- Optimize for readability (short paragraphs, clear language)
- Include natural keyword placement

Write the complete article now:"""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"You are an expert content writer with deep knowledge of {brand_voice.get('industry', 'technology')} and SEO best practices."},
                    {"role": "user", "content": blog_prompt}
                ],
                temperature=0.7,
                max_tokens=3500
            )
            
            article_content = response.choices[0].message.content
            
            # Parse the article
            title = self._extract_title(article_content)
            meta_description = self._extract_meta_description(article_content)
            body = self._extract_body(article_content)
            keywords = self._extract_keywords_from_content(article_content)
            
            # Calculate reading time
            word_count = len(body.split())
            reading_time = max(1, round(word_count / 200))  # Average reading speed: 200 words/min
            
            result = {
                "title": title,
                "meta_description": meta_description,
                "body": body,
                "keywords": keywords,
                "word_count": word_count,
                "reading_time_minutes": reading_time,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add SEO analysis if requested
            if include_seo:
                seo_analysis = self.seo_analyzer.analyze(body, keywords)
                result["seo_analysis"] = seo_analysis
                result["seo_score"] = seo_analysis["overall_score"]
                result["seo_grade"] = seo_analysis["seo_grade"]
                result["recommendations"] = seo_analysis["recommendations"]
            
            return result
            
        except Exception as e:
            print(f"Error generating blog content: {e}")
            return {
                "title": "Error Generating Content",
                "error": str(e),
                "body": "An error occurred while generating the blog post. Please try again.",
                "timestamp": datetime.now().isoformat()
            }
    
    def _build_context(self, conversation_history: List[Dict], related_content: List[Dict], brand_voice: Dict) -> str:
        """Build context from conversation and previous content"""
        
        context_parts = []
        
        # Add conversation context
        if conversation_history:
            recent_messages = conversation_history[-3:]
            context_parts.append("Previous conversation context:")
            for msg in recent_messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")[:200]
                context_parts.append(f"- {role}: {content}")
        
        # Add related content insights
        if related_content:
            context_parts.append("\nRelated previous content (for reference, don't duplicate):")
            for content in related_content:
                snippet = str(content.get("content", ""))[:150]
                context_parts.append(f"- {snippet}")
        
        return "\n".join(context_parts) if context_parts else ""
    
    def _extract_title(self, content: str) -> str:
        """Extract title from generated content"""
        
        # Look for title patterns
        lines = content.split("\n")
        for line in lines[:10]:  # Check first 10 lines
            line = line.strip()
            if line.startswith("# ") or line.startswith("**Title"):
                title = re.sub(r'^#+\s*|\*\*Title[:\s]*\*\*|^Title[:\s]*', '', line).strip()
                return title.strip("*").strip()
        
        # Fallback: use first substantial line
        for line in lines:
            if len(line.strip()) > 20:
                return line.strip()[:100]
        
        return "Untitled Article"
    
    def _extract_meta_description(self, content: str) -> str:
        """Extract meta description from content"""
        
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if "meta description" in line.lower():
                # Get the next line that has content
                for j in range(i, min(i + 5, len(lines))):
                    desc = lines[j].strip().strip("*").strip("-").strip()
                    if len(desc) > 50:
                        return desc[:160]
        
        # Fallback: create from first paragraph
        paragraphs = [p.strip() for p in content.split("\n\n") if len(p.strip()) > 100]
        if paragraphs:
            return paragraphs[0][:160] + "..."
        
        return "Read this comprehensive guide to learn more."
    
    def _extract_body(self, content: str) -> str:
        """Extract main body content"""
        
        # Remove meta sections and return the main content
        lines = content.split("\n")
        body_lines = []
        skip_patterns = ["meta description", "keywords:", "**keywords**"]
        
        for line in lines:
            # Skip meta lines
            if any(pattern in line.lower() for pattern in skip_patterns):
                continue
            body_lines.append(line)
        
        return "\n".join(body_lines).strip()
    
    def _extract_keywords_from_content(self, content: str) -> List[str]:
        """Extract keywords from content"""
        
        # Look for explicit keywords section
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if re.match(r'^\*?\*?keywords?\*?\*?:', line.lower().strip()):
                # Get the keywords from this line or next few lines
                keywords_text = line
                for j in range(i + 1, min(i + 5, len(lines))):
                    if lines[j].strip():
                        keywords_text += " " + lines[j]
                    else:
                        break
                
                # Extract keywords
                keywords_text = re.sub(r'^\*?\*?keywords?\*?\*?:', '', keywords_text.lower())
                keywords = [k.strip().strip("-*") for k in re.split(r'[,\n]', keywords_text)]
                keywords = [k for k in keywords if k and len(k) > 2]
                return keywords[:10]
        
        return []
