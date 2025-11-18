# main.py - FastAPI Server
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
from datetime import datetime
import os

from agents.orchestrator import AgentOrchestrator
from agents.research_agent import ResearchAgent
from agents.blog_agent import BlogAgent
from agents.linkedin_agent import LinkedInAgent
from agents.image_agent import ImageAgent
from memory.vector_store import VectorStore
from memory.conversation import ConversationMemory
from brand.voice_manager import BrandVoiceManager

# Initialize FastAPI app
app = FastAPI(
    title="ContentBlitz API",
    description="Multi-Agent Content Marketing System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize components
vector_store = VectorStore()
conversation_memory = ConversationMemory()
brand_voice_manager = BrandVoiceManager()

# Initialize agents
research_agent = ResearchAgent(vector_store)
blog_agent = BlogAgent(vector_store, brand_voice_manager)
linkedin_agent = LinkedInAgent(brand_voice_manager)
image_agent = ImageAgent()

# Initialize orchestrator
orchestrator = AgentOrchestrator(
    research_agent=research_agent,
    blog_agent=blog_agent,
    linkedin_agent=linkedin_agent,
    image_agent=image_agent,
    conversation_memory=conversation_memory
)

# Pydantic models
class BrandVoice(BaseModel):
    tone: str = "professional"
    industry: str = "technology"
    target_audience: str = "B2B decision makers"
    key_values: List[str] = []
    writing_style_examples: List[str] = []

class ContentRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None
    brand_voice: Optional[BrandVoice] = None
    include_seo: bool = True
    include_images: bool = False

class Message(BaseModel):
    role: str
    content: str
    agent: Optional[str] = None
    timestamp: str

class ContentResponse(BaseModel):
    agent: str
    content_type: str
    content: Dict[str, Any]
    metadata: Dict[str, Any]
    conversation_id: str

class HealthResponse(BaseModel):
    status: str
    version: str
    agents_available: List[str]

# API Endpoints
@app.get("/ui")
async def serve_ui():
    """Serve the web UI"""
    return FileResponse("static/index.html")

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "agents_available": ["research", "blog", "linkedin", "image"]
    }

@app.post("/api/generate", response_model=ContentResponse)
async def generate_content(request: ContentRequest, background_tasks: BackgroundTasks):
    """
    Main endpoint for content generation
    Routes query to appropriate agent and returns generated content
    """
    try:
        # Set brand voice if provided
        if request.brand_voice:
            # Pydantic v2 uses model_dump() instead of dict()
            brand_voice_data = request.brand_voice.model_dump() if hasattr(request.brand_voice, 'model_dump') else request.brand_voice.dict()
            brand_voice_manager.set_brand_voice(brand_voice_data)
        
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or f"conv_{datetime.now().timestamp()}"
        
        # Add user message to conversation memory
        conversation_memory.add_message(
            conversation_id,
            role="user",
            content=request.query
        )
        
        # Route and process query
        result = await orchestrator.process_query(
            query=request.query,
            conversation_id=conversation_id,
            include_seo=request.include_seo
        )
        
        # Add assistant response to conversation memory
        conversation_memory.add_message(
            conversation_id,
            role="assistant",
            content=str(result["content"]),
            agent=result["agent"]
        )
        
        # Store in vector database for future reference (non-blocking)
        try:
            background_tasks.add_task(
                vector_store.add_content,
                content=result["content"],
                metadata={
                    "agent": result["agent"],
                    "conversation_id": conversation_id,
                    "timestamp": datetime.now().isoformat()
                }
            )
        except Exception as bg_error:
            print(f"Background task error: {bg_error}")
            # Don't fail the request if background task fails
        
        return ContentResponse(
            agent=result["agent"],
            content_type=result["content_type"],
            content=result["content"],
            metadata=result["metadata"],
            conversation_id=conversation_id
        )
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error in generate_content: {error_details}")
        raise HTTPException(
            status_code=500, 
            detail=f"Error generating content: {str(e)}"
        )

@app.get("/api/conversation/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Retrieve conversation history"""
    try:
        messages = conversation_memory.get_conversation(conversation_id)
        return {"conversation_id": conversation_id, "messages": messages}
    except Exception as e:
        raise HTTPException(status_code=404, detail="Conversation not found")

@app.post("/api/brand-voice")
async def set_brand_voice(brand_voice: BrandVoice):
    """Set or update brand voice settings"""
    try:
        brand_voice_manager.set_brand_voice(brand_voice.dict())
        return {"status": "success", "message": "Brand voice updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/brand-voice")
async def get_brand_voice():
    """Get current brand voice settings"""
    return brand_voice_manager.get_brand_voice()

@app.post("/api/train-brand-voice")
async def train_brand_voice(examples: List[str]):
    """Train brand voice with example content"""
    try:
        brand_voice_manager.train_from_examples(examples)
        return {"status": "success", "message": f"Trained with {len(examples)} examples"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/search-content")
async def search_content(query: str, limit: int = 5):
    """Search previously generated content"""
    try:
        results = vector_store.search(query, limit=limit)
        return {"query": query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze-seo")
async def analyze_seo(content: str, target_keywords: List[str]):
    """Analyze SEO score of content"""
    try:
        from utils.seo_analyzer import SEOAnalyzer
        analyzer = SEOAnalyzer()
        score = analyzer.analyze(content, target_keywords)
        return {"seo_score": score}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation"""
    try:
        conversation_memory.delete_conversation(conversation_id)
        return {"status": "success", "message": "Conversation deleted"}
    except Exception as e:
        raise HTTPException(status_code=404, detail="Conversation not found")

@app.get("/api/stats")
async def get_stats():
    """Get system statistics"""
    return {
        "total_conversations": conversation_memory.get_total_conversations(),
        "total_content_pieces": vector_store.get_count(),
        "agents_active": 4
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
