"""
LangChain orchestration pipeline
Handles the retrieval-augmented generation (RAG) chain
"""

from langchain_ollama import ChatOllama
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings
from typing import List, Tuple, Generator
import os
from pathlib import Path

# Constants
VECTORSTORE_PATH = Path("vectorstore/faiss_index")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Cached instances
_llm_instance = None
_vectorstore_available = None

# Initialize embeddings
def get_embeddings():
    """Initialize and return Ollama embeddings"""
    return OllamaEmbeddings(
        base_url=OLLAMA_BASE_URL,
        model="llama3"
    )

def get_llm():
    """Get cached LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = ChatOllama(base_url=OLLAMA_BASE_URL, model="llama3")
    return _llm_instance

# Custom prompt for RAG
RAG_PROMPT = """You are a helpful AI assistant for De La Salas. Use the following pieces of context to answer the question at the end. If you don't know the answer based on the context, just say that you don't know, don't try to make up an answer.

Context:
{context}

Question: {question}

Answer:"""

def load_vectorstore():
    """
    Load the FAISS vector store from disk
    
    Returns:
        FAISS vector store instance or None if not found
    """
    global _vectorstore_available
    if _vectorstore_available is False:
        return None
    if VECTORSTORE_PATH.exists():
        try:
            embeddings = get_embeddings()
            vectorstore = FAISS.load_local(
                str(VECTORSTORE_PATH),
                embeddings,
                allow_dangerous_deserialization=True
            )
            _vectorstore_available = True
            return vectorstore
        except Exception as e:
            print(f"Error loading vector store: {e}")
            _vectorstore_available = False
            return None
    _vectorstore_available = False
    return None

def create_retriever(k: int = 4):
    """
    Create a retriever from the vector store
    
    Args:
        k: Number of documents to retrieve
        
    Returns:
        Retriever instance or None if vector store doesn't exist
    """
    vectorstore = load_vectorstore()
    if vectorstore:
        return vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
    return None

def retrieve_documents(query: str, k: int = 4) -> List:
    """
    Retrieve relevant documents for a query
    
    Args:
        query: The search query
        k: Number of documents to retrieve
        
    Returns:
        List of retrieved documents
    """
    retriever = create_retriever(k)
    if retriever:
        docs = retriever.invoke(query)
        return docs
    return []

def get_chain_response(query: str, conversation_history: List[dict] = None) -> Tuple[str, List[str]]:
    """
    Get a response from the RAG chain
    
    Args:
        query: The user's query
        conversation_history: Optional conversation history for context
        
    Returns:
        Tuple of (response, sources)
    """
    retriever = create_retriever()
    llm = get_llm()
    
    if retriever is None:
        response = llm.invoke(query)
        return response.content, []
    
    # Retrieve relevant documents
    docs = retriever.invoke(query)
    
    if docs:
        context = "\n\n".join([doc.page_content for doc in docs])
        sources = [doc.metadata.get("source", "Unknown") for doc in docs]
    else:
        context = ""
        sources = []
    
    # Create prompt with context
    prompt = RAG_PROMPT.format(context=context, question=query)
    
    # Get response from LLM
    response = llm.invoke(prompt)
    
    return response.content, sources

def stream_chain_response(query: str, conversation_history: List[dict] = None) -> Generator[str, None, None]:
    """
    Stream a response from the RAG chain token by token
    
    Args:
        query: The user's query
        conversation_history: Optional conversation history for context
        
    Yields:
        Response tokens as they are generated
    """
    retriever = create_retriever()
    llm = get_llm()
    
    if retriever is None:
        for chunk in llm.stream(query):
            yield chunk.content
        return
    
    # Retrieve relevant documents
    docs = retriever.invoke(query)
    
    if docs:
        context = "\n\n".join([doc.page_content for doc in docs])
    else:
        context = ""
    
    # Create prompt with context
    prompt = RAG_PROMPT.format(context=context, question=query)
    
    # Stream response from LLM
    for chunk in llm.stream(prompt):
        yield chunk.content

def create_vectorstore_from_documents(documents):
    """
    Create a new vector store from documents
    
    Args:
        documents: List of Document objects
        
    Returns:
        FAISS vector store
    """
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(documents, embeddings)
    
    # Save to disk
    vectorstore.save_local(str(VECTORSTORE_PATH))
    
    return vectorstore
