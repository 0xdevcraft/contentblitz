# agents/orchestrator.py
from typing import Dict, Any, Optional, List
import openai
import os
from datetime import datetime

class AgentOrchestrator:
    """
    Routes queries to appropriate agents and coordinates multi-agent workflows
    Uses GPT-4 for intelligent query classification
    """
    
    def __init__(self, research_agent, blog_agent, linkedin_agent, image_agent, conversation_memory):
        self.research_agent = research_agent
        self.blog_agent = blog_agent
        self.linkedin_agent = linkedin_agent
        self.image_agent = image_agent
        self.conversation_memory = conversation_memory
        
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.default_model = os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview")
    
    async def process_query(self, query: str, conversation_id: str, include_seo: bool = True) -> Dict[str, Any]:
        """
        Process user query by routing to appropriate agent
        """
        
        # Get conversation context
        conversation_history = self.conversation_memory.get_history(conversation_id)
        
        # Determine which agent should handle the query
        agent_type = await self._route_query(query, conversation_history)
        
        # Route to appropriate agent
        if agent_type == "research":
            result = await self.research_agent.generate(query, conversation_history)
            return {
                "agent": "research",
                "content_type": "research_report",
                "content": result,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "model": self.default_model
                }
            }
        
        elif agent_type == "blog":
            result = await self.blog_agent.generate(query, conversation_history, include_seo)
            return {
                "agent": "blog",
                "content_type": "blog_article",
                "content": result,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "seo_optimized": include_seo,
                    "model": self.default_model
                }
            }
        
        elif agent_type == "linkedin":
            result = await self.linkedin_agent.generate(query, conversation_history)
            return {
                "agent": "linkedin",
                "content_type": "social_post",
                "content": result,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "platform": "linkedin",
                    "model": self.default_model
                }
            }
        
        elif agent_type == "image":
            result = await self.image_agent.generate(query, conversation_history)
            return {
                "agent": "image",
                "content_type": "image",
                "content": result,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "model": os.getenv("IMAGE_MODEL", "dall-e-3")
                }
            }
        
        else:
            # Default to blog agent
            result = await self.blog_agent.generate(query, conversation_history, include_seo)
            return {
                "agent": "blog",
                "content_type": "blog_article",
                "content": result,
                "metadata": {
                    "timestamp": datetime.now().isoformat(),
                    "seo_optimized": include_seo,
                    "model": self.default_model
                }
            }
    
    async def _route_query(self, query: str, conversation_history: List[Dict]) -> str:
        """
        Use GPT-4 to intelligently route queries to the appropriate agent
        """
        
        routing_prompt = f"""You are a query router for a content marketing system. Analyze the user's query and determine which agent should handle it.

Available agents:
- research: Market research, competitor analysis, trend identification, data gathering
- blog: Long-form blog posts, articles, guides (1500-2500 words)
- linkedin: Social media posts, LinkedIn content, short-form professional content
- image: Image generation, visual content creation using DALL-E

User query: "{query}"

Recent conversation context:
{self._format_conversation(conversation_history[-3:] if conversation_history else [])}

Respond with ONLY one word: research, blog, linkedin, or image"""

        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            
            response = await client.chat.completions.create(
                model=self.default_model,
                messages=[
                    {"role": "system", "content": "You are a query routing assistant. Respond with only one word."},
                    {"role": "user", "content": routing_prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            agent_type = response.choices[0].message.content.strip().lower()
            
            # Validate response
            if agent_type in ["research", "blog", "linkedin", "image"]:
                return agent_type
            else:
                # Default to blog if unclear
                return "blog"
                
        except Exception as e:
            print(f"Error routing query: {e}")
            # Fallback: simple keyword matching
            query_lower = query.lower()
            
            if any(word in query_lower for word in ["research", "analyze", "trends", "market", "competitor"]):
                return "research"
            elif any(word in query_lower for word in ["linkedin", "post", "social", "tweet"]):
                return "linkedin"
            elif any(word in query_lower for word in ["image", "picture", "visual", "graphic", "illustration"]):
                return "image"
            else:
                return "blog"
    
    def _format_conversation(self, messages: List[Dict]) -> str:
        """Format conversation history for context"""
        if not messages:
            return "No previous context"
        
        formatted = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")[:200]  # Limit length
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)
