# agents/research_agent.py
from typing import Dict, Any, List, Optional
import openai
import os
from datetime import datetime
import asyncio

class ResearchAgent:
    """
    Conducts market research, competitor analysis, and trend identification
    Provides comprehensive research reports with actionable insights
    """
    
    def __init__(self, vector_store):
        self.vector_store = vector_store
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview")
    
    async def generate(self, query: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """
        Generate comprehensive research report
        """
        
        # Search for related research in vector database
        related_research = await self.vector_store.search(query, limit=3, content_type="research")
        
        # Build context from conversation and previous research
        context = self._build_context(conversation_history, related_research)
        
        # Generate research report
        research_prompt = f"""You are an expert market researcher and analyst. Conduct comprehensive research on the following topic.

Query: {query}

{context}

Provide a detailed research report with the following sections:

1. EXECUTIVE SUMMARY
   - Key findings overview
   - Main insights (3-5 bullet points)

2. MARKET ANALYSIS
   - Current market size and trends
   - Growth projections
   - Key market drivers

3. COMPETITOR LANDSCAPE
   - Major players and market share
   - Competitive advantages
   - Market gaps and opportunities

4. TRENDS & INSIGHTS
   - Emerging trends
   - Technology developments
   - Consumer behavior shifts

5. OPPORTUNITIES
   - Actionable recommendations
   - Market entry strategies
   - Content opportunities

6. RELEVANT KEYWORDS
   - 10-15 high-value keywords for content creation

Format the response as a comprehensive, data-driven report. Use specific examples and statistics where relevant."""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert market research analyst with deep knowledge across industries."},
                    {"role": "user", "content": research_prompt}
                ],
                temperature=0.7,
                max_tokens=2500
            )
            
            research_content = response.choices[0].message.content
            
            # Extract keywords from the research
            keywords = await self._extract_keywords(research_content)
            
            # Parse the research into structured format
            result = {
                "title": f"Research Report: {query}",
                "executive_summary": self._extract_section(research_content, "EXECUTIVE SUMMARY"),
                "market_analysis": self._extract_section(research_content, "MARKET ANALYSIS"),
                "competitor_landscape": self._extract_section(research_content, "COMPETITOR LANDSCAPE"),
                "trends_insights": self._extract_section(research_content, "TRENDS & INSIGHTS"),
                "opportunities": self._extract_section(research_content, "OPPORTUNITIES"),
                "keywords": keywords,
                "full_report": research_content,
                "timestamp": datetime.now().isoformat(),
                "sources_reviewed": len(related_research)
            }
            
            return result
            
        except Exception as e:
            print(f"Error generating research: {e}")
            return {
                "title": f"Research Report: {query}",
                "error": str(e),
                "executive_summary": "Error generating research report. Please try again.",
                "keywords": [],
                "timestamp": datetime.now().isoformat()
            }
    
    def _build_context(self, conversation_history: List[Dict], related_research: List[Dict]) -> str:
        """Build context from conversation and previous research"""
        
        context_parts = []
        
        # Add conversation context
        if conversation_history:
            recent_messages = conversation_history[-5:]
            context_parts.append("Recent conversation context:")
            for msg in recent_messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")[:300]
                context_parts.append(f"- {role}: {content}")
        
        # Add related research
        if related_research:
            context_parts.append("\nRelated previous research:")
            for research in related_research:
                content = research.get("content", "")[:200]
                context_parts.append(f"- {content}")
        
        return "\n".join(context_parts) if context_parts else "No additional context available."
    
    def _extract_section(self, content: str, section_name: str) -> str:
        """Extract a specific section from the research report"""
        
        lines = content.split("\n")
        section_content = []
        capturing = False
        
        for line in lines:
            # Check if we're starting the target section
            if section_name.upper() in line.upper() and (line.startswith("#") or line.startswith("**") or line[0].isdigit()):
                capturing = True
                continue
            
            # Check if we've hit the next section
            if capturing and line.strip() and (line.startswith("#") or (line[0].isdigit() and "." in line[:3])):
                # If it's not just a sub-bullet, stop capturing
                if not line.startswith("   ") and not line.startswith("-"):
                    break
            
            if capturing and line.strip():
                section_content.append(line)
        
        return "\n".join(section_content).strip() if section_content else "Content not available"
    
    async def _extract_keywords(self, content: str) -> List[str]:
        """Extract relevant keywords from research content"""
        
        keyword_prompt = f"""Extract 10-15 high-value SEO keywords from this research content. 
Return ONLY the keywords as a comma-separated list, no explanations.

Content:
{content[:1500]}

Keywords:"""
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "user", "content": keyword_prompt}
                ],
                temperature=0.5,
                max_tokens=200
            )
            
            keywords_text = response.choices[0].message.content.strip()
            keywords = [k.strip() for k in keywords_text.split(",")]
            return keywords[:15]  # Limit to 15
            
        except Exception as e:
            print(f"Error extracting keywords: {e}")
            return []
