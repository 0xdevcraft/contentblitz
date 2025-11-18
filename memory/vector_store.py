# memory/vector_store.py
# Fallback implementation for Python 3.13 (ChromaDB not yet compatible)
from typing import List, Dict, Any, Optional
import openai
import os
from datetime import datetime
import json

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not available. Using in-memory storage.")

class VectorStore:
    """
    Vector database for semantic search and content retrieval
    Falls back to in-memory storage if ChromaDB not available (Python 3.13)
    """
    
    def __init__(self, persist_directory: str = "./chromadb_data"):
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
        if CHROMADB_AVAILABLE:
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Create or get collections for different content types
            self.blog_collection = self.client.get_or_create_collection(
                name="blog_content",
                metadata={"description": "Blog articles and long-form content"}
            )
            
            self.research_collection = self.client.get_or_create_collection(
                name="research_data",
                metadata={"description": "Research reports and market analysis"}
            )
            
            self.social_collection = self.client.get_or_create_collection(
                name="social_posts",
                metadata={"description": "Social media content"}
            )
            self.use_chromadb = True
        else:
            # Fallback: in-memory storage
            self.blog_store = []
            self.research_store = []
            self.social_store = []
            self.use_chromadb = False
    
    async def add_content(self, content: Dict[str, Any], metadata: Dict[str, Any]) -> str:
        """Add content to appropriate collection"""
        
        content_type = metadata.get("agent", "blog")
        
        # Prepare document
        doc_id = f"{content_type}_{datetime.now().timestamp()}"
        document = json.dumps(content, ensure_ascii=False)
        
        if self.use_chromadb:
            # Generate embedding for ChromaDB
            embedding = await self._generate_embedding(str(content))
            
            # Store in appropriate collection
            if content_type == "blog":
                self.blog_collection.add(
                    embeddings=[embedding],
                    documents=[document],
                    ids=[doc_id],
                    metadatas=[metadata]
                )
            elif content_type == "research":
                self.research_collection.add(
                    embeddings=[embedding],
                    documents=[document],
                    ids=[doc_id],
                    metadatas=[metadata]
                )
            elif content_type == "linkedin":
                self.social_collection.add(
                    embeddings=[embedding],
                    documents=[document],
                    ids=[doc_id],
                    metadatas=[metadata]
                )
        else:
            # Fallback: store in memory
            item = {
                "id": doc_id,
                "content": content,
                "metadata": metadata,
                "document": document
            }
            
            if content_type == "blog":
                self.blog_store.append(item)
            elif content_type == "research":
                self.research_store.append(item)
            elif content_type == "linkedin":
                self.social_store.append(item)
        
        return doc_id
    
    async def search(self, query: str, limit: int = 5, content_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Semantic search across content"""
        
        results = []
        
        if self.use_chromadb:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Search in appropriate collections
            collections_to_search = []
            if content_type == "blog" or content_type is None:
                collections_to_search.append(("blog", self.blog_collection))
            if content_type == "research" or content_type is None:
                collections_to_search.append(("research", self.research_collection))
            if content_type == "linkedin" or content_type is None:
                collections_to_search.append(("social", self.social_collection))
            
            for coll_name, collection in collections_to_search:
                try:
                    search_results = collection.query(
                        query_embeddings=[query_embedding],
                        n_results=limit
                    )
                    
                    # Format results
                    if search_results["ids"] and search_results["ids"][0]:
                        for i, doc_id in enumerate(search_results["ids"][0]):
                            results.append({
                                "id": doc_id,
                                "content": json.loads(search_results["documents"][0][i]),
                                "metadata": search_results["metadatas"][0][i],
                                "distance": search_results["distances"][0][i] if "distances" in search_results else None,
                                "collection": coll_name
                            })
                except Exception as e:
                    print(f"Search error in {coll_name}: {e}")
            
            # Sort by distance (most relevant first)
            results.sort(key=lambda x: x.get("distance", float("inf")))
        else:
            # Fallback: simple keyword search in memory
            query_lower = query.lower()
            stores = []
            
            if content_type == "blog" or content_type is None:
                stores.extend([("blog", item) for item in self.blog_store])
            if content_type == "research" or content_type is None:
                stores.extend([("research", item) for item in self.research_store])
            if content_type == "linkedin" or content_type is None:
                stores.extend([("social", item) for item in self.social_store])
            
            # Simple text matching
            for coll_name, item in stores:
                content_str = json.dumps(item["content"]).lower()
                if query_lower in content_str:
                    results.append({
                        "id": item["id"],
                        "content": item["content"],
                        "metadata": item["metadata"],
                        "collection": coll_name
                    })
            
            # Limit results
            results = results[:limit]
        
        return results[:limit]
    
    async def search_similar_content(self, content: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Find similar content to given content"""
        return await self.search(content, limit=limit)
    
    async def _generate_embedding_sync(self, text: str) -> List[float]:
        """Generate embedding using OpenAI (sync version for compatibility)"""
        
        # Truncate text if too long
        max_tokens = 8000
        text = text[:max_tokens * 4]  # Rough approximation
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai.api_key)
            
            response = client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            print(f"Error generating embedding: {e}")
            # Return random vector as fallback
            import random
            return [random.random() for _ in range(1536)]
    
    def get_count(self, content_type: Optional[str] = None) -> int:
        """Get total number of stored items"""
        
        if content_type == "blog":
            return self.blog_collection.count()
        elif content_type == "research":
            return self.research_collection.count()
        elif content_type == "social":
            return self.social_collection.count()
        else:
            return (self.blog_collection.count() + 
                    self.research_collection.count() + 
                    self.social_collection.count())
    
    def delete_by_id(self, doc_id: str, content_type: str):
        """Delete content by ID"""
        
        if content_type == "blog":
            self.blog_collection.delete(ids=[doc_id])
        elif content_type == "research":
            self.research_collection.delete(ids=[doc_id])
        elif content_type == "linkedin":
            self.social_collection.delete(ids=[doc_id])
    
    def reset_collections(self):
        """Reset all collections (use with caution!)"""
        self.client.reset()
        self.__init__()
    
    async def get_related_content(self, topic: str, content_type: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Get related content for a specific topic"""
        return await self.search(topic, limit=limit, content_type=content_type)
    
    async def build_context_from_history(self, conversation_id: str, limit: int = 3) -> str:
        """Build context string from previous content in conversation"""
        
        results = await self.search(conversation_id, limit=limit)
        
        context_parts = []
        for result in results:
            content = result["content"]
            if isinstance(content, dict):
                # Extract relevant fields based on content type
                if "title" in content:
                    context_parts.append(f"Previous: {content['title']}")
                elif "summary" in content:
                    context_parts.append(f"Previous research: {content['summary']}")
        
        return "\n".join(context_parts) if context_parts else ""
