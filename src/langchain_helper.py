"""
LangChain integration utilities.
"""
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from typing import List


class LangChainHelper:
    """Class for LangChain integration."""
    
    def __init__(self):
        """Initialize LangChain helper."""
        self.conversation_history: List = []
    
    def create_system_message(self, content: str) -> SystemMessage:
        """
        Create a system message.
        
        Args:
            content: The system message content
            
        Returns:
            SystemMessage object
        """
        return SystemMessage(content=content)
    
    def create_human_message(self, content: str) -> HumanMessage:
        """
        Create a human message.
        
        Args:
            content: The human message content
            
        Returns:
            HumanMessage object
        """
        return HumanMessage(content=content)
    
    def create_ai_message(self, content: str) -> AIMessage:
        """
        Create an AI message.
        
        Args:
            content: The AI message content
            
        Returns:
            AIMessage object
        """
        return AIMessage(content=content)
    
    def add_to_history(self, message):
        """
        Add a message to conversation history.
        
        Args:
            message: The message to add
        """
        self.conversation_history.append(message)
    
    def get_history(self) -> List:
        """
        Get the conversation history.
        
        Returns:
            List of messages
        """
        return self.conversation_history
    
    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
    
    def build_prompt(self, user_input: str, system_context: str = None) -> List:
        """
        Build a prompt for LangChain.
        
        Args:
            user_input: The user's input
            system_context: Optional system context
            
        Returns:
            List of messages
        """
        messages = []
        
        if system_context:
            messages.append(self.create_system_message(system_context))
        
        messages.append(self.create_human_message(user_input))
        
        return messages
