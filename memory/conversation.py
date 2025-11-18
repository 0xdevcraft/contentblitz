# memory/conversation.py
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import defaultdict

class ConversationMemory:
    """
    Manages conversation history for multi-turn interactions
    Stores messages in memory with conversation threading
    """
    
    def __init__(self, max_history: int = 50):
        self.conversations = defaultdict(list)
        self.max_history = max_history
    
    def add_message(self, conversation_id: str, role: str, content: str, agent: Optional[str] = None) -> None:
        """
        Add a message to conversation history
        
        Args:
            conversation_id: Unique conversation identifier
            role: Message role (user/assistant)
            content: Message content
            agent: Agent that generated the response (optional)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "agent": agent
        }
        
        self.conversations[conversation_id].append(message)
        
        # Trim history if it exceeds max_history
        if len(self.conversations[conversation_id]) > self.max_history:
            self.conversations[conversation_id] = self.conversations[conversation_id][-self.max_history:]
    
    def get_history(self, conversation_id: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get conversation history
        
        Args:
            conversation_id: Unique conversation identifier
            limit: Maximum number of messages to return (most recent)
        
        Returns:
            List of messages in chronological order
        """
        history = self.conversations.get(conversation_id, [])
        
        if limit:
            return history[-limit:]
        
        return history
    
    def get_all_conversations(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all conversations
        
        Returns:
            Dictionary of conversation_id -> messages
        """
        return dict(self.conversations)
    
    def clear_conversation(self, conversation_id: str) -> None:
        """
        Clear a specific conversation
        
        Args:
            conversation_id: Unique conversation identifier
        """
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
    
    def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """
        Get summary statistics for a conversation
        
        Args:
            conversation_id: Unique conversation identifier
        
        Returns:
            Dictionary with conversation statistics
        """
        history = self.conversations.get(conversation_id, [])
        
        if not history:
            return {
                "conversation_id": conversation_id,
                "message_count": 0,
                "exists": False
            }
        
        user_messages = [m for m in history if m["role"] == "user"]
        assistant_messages = [m for m in history if m["role"] == "assistant"]
        
        # Count agents used
        agents_used = set(m.get("agent") for m in assistant_messages if m.get("agent"))
        
        return {
            "conversation_id": conversation_id,
            "message_count": len(history),
            "user_messages": len(user_messages),
            "assistant_messages": len(assistant_messages),
            "agents_used": list(agents_used),
            "first_message": history[0]["timestamp"] if history else None,
            "last_message": history[-1]["timestamp"] if history else None,
            "exists": True
        }
    
    def search_conversations(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search across all conversations for specific content
        
        Args:
            query: Search query
            limit: Maximum number of results
        
        Returns:
            List of matching messages with conversation context
        """
        results = []
        query_lower = query.lower()
        
        for conv_id, messages in self.conversations.items():
            for i, message in enumerate(messages):
                if query_lower in message["content"].lower():
                    results.append({
                        "conversation_id": conv_id,
                        "message": message,
                        "message_index": i,
                        "total_messages": len(messages)
                    })
                    
                    if len(results) >= limit:
                        return results
        
        return results
