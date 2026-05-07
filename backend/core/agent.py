"""
Simple AI Agent implementation using Ollama directly
"""

import os
from langchain_ollama import ChatOllama

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

def get_llm():
    """Get Ollama LLM instance"""
    return ChatOllama(base_url=OLLAMA_BASE_URL, model="llama3", temperature=0.7)

def get_response(query: str) -> str:
    """Get a response from the LLM"""
    llm = get_llm()
    response = llm.invoke(query)
    return response.content

# Global agent instance
agent_instance = None

def get_agent():
    """Get or create the global agent instance"""
    global agent_instance
    if agent_instance is None:
        agent_instance = ChatbotAgent()
    return agent_instance
