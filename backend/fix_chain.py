content = '''"""
LangChain orchestration pipeline
Handles the retrieval-augmented generation (RAG) chain
"""

from langchain_community.llms import Ollama
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from typing import List, Tuple
import os
from pathlib import Path

# Constants
VECTORSTORE_PATH = Path("vectorstore/faiss_index")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Initialize embeddings
def get_embeddings():
    """Initialize and return Ollama embeddings"""
    return OllamaEmbeddings(
        base_url=OLLAMA_BASE_URL,
        model="llama3"
    )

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
    if VECTORSTORE_PATH.exists():
        try:
            embeddings = get_embeddings()
            vectorstore = FAISS.load_local(
                str(VECTORSTORE_PATH),
                embeddings,
                allow_dangerous_deserialization=True
            )
            return vectorstore
        except Exception as e:
            print(f"Error loading vector store: {e}")
            return None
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
    
    if retriever is None:
        # Fallback to direct LLM if no vector store
        llm = Ollama(base_url=OLLAMA_BASE_URL, model="llama3")
        response = llm.invoke(query)
        return response, []
    
    # Simple RAG implementation
    llm = Ollama(base_url=OLLAMA_BASE_URL, model="llama3")
    
    # Retrieve relevant documents
    docs = retriever.invoke(query)
    
    if docs:
        context = "\\n\\n".join([doc.page_content for doc in docs])
        sources = [doc.metadata.get("source", "Unknown") for doc in docs]
    else:
        context = ""
        sources = []
    
    # Create prompt with context
    prompt = RAG_PROMPT.format(context=context, question=query)
    
    # Get response from LLM
    response = llm.invoke(prompt)
    
    return response, sources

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
'''

with open('core/chain.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('File rewritten successfully')
