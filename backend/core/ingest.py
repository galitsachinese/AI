"""
PDF/TXT loading and chunking logic
Handles document ingestion into the vector store
"""

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from pathlib import Path
from typing import List
import shutil

from core.chain import create_vectorstore_from_documents, load_vectorstore, get_embeddings
from core.agent import get_llm

# Simple text splitter function
def split_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Split text into chunks"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - chunk_overlap
        if start >= len(text):
            break
    return chunks

def load_document(file_path: str) -> List[Document]:
    """
    Load a document from file path
    
    Args:
        file_path: Path to the document file
        
    Returns:
        List of Document objects
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Choose loader based on file extension
    if file_path.suffix.lower() == ".pdf":
        loader = PyPDFLoader(str(file_path))
    elif file_path.suffix.lower() == ".txt":
        loader = TextLoader(str(file_path))
    else:
        raise ValueError(f"Unsupported file type: {file_path.suffix}")
    
    # Load documents
    documents = loader.load()
    
    # Add metadata
    for doc in documents:
        doc.metadata["source"] = file_path.name
        doc.metadata["file_path"] = str(file_path)
    
    return documents

def chunk_documents(documents: List[Document]) -> List[Document]:
    """
    Split documents into chunks
    
    Args:
        documents: List of Document objects to chunk
        
    Returns:
        List of chunked Document objects
    """
    chunks = []
    for doc in documents:
        text_chunks = split_text(doc.page_content)
        for i, chunk in enumerate(text_chunks):
            chunk_doc = Document(
                page_content=chunk,
                metadata={
                    **doc.metadata,
                    "chunk": i,
                    "source": doc.metadata.get("source", "Unknown")
                }
            )
            chunks.append(chunk_doc)
    return chunks

def ingest_document(file_path: str) -> dict:
    """
    Ingest a document into the vector store
    
    Args:
        file_path: Path to the document file
        
    Returns:
        Dictionary with ingestion status and details
    """
    try:
        # Load document
        documents = load_document(file_path)
        
        # Chunk documents
        chunks = chunk_documents(documents)
        
        # Load existing vector store or create new one
        vectorstore = load_vectorstore()
        embeddings = get_embeddings()
        
        if vectorstore:
            # Add to existing vector store
            vectorstore.add_documents(chunks)
            vectorstore.save_local("vectorstore/faiss_index")
        else:
            # Create new vector store
            create_vectorstore_from_documents(chunks)
        
        return {
            "status": "success",
            "message": f"Successfully ingested {file_path}",
            "chunks_created": len(chunks)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error ingesting document: {str(e)}",
            "chunks_created": 0
        }

def ingest_directory(directory_path: str) -> dict:
    """
    Ingest all documents from a directory
    
    Args:
        directory_path: Path to the directory containing documents
        
    Returns:
        Dictionary with ingestion status and details
    """
    directory = Path(directory_path)
    
    if not directory.exists() or not directory.is_dir():
        raise ValueError(f"Invalid directory: {directory_path}")
    
    total_chunks = 0
    successful_files = 0
    errors = []
    
    # Find all PDF and TXT files
    for file_path in directory.glob("**/*"):
        if file_path.suffix.lower() in [".pdf", ".txt"]:
            result = ingest_document(str(file_path))
            if result["status"] == "success":
                total_chunks += result["chunks_created"]
                successful_files += 1
            else:
                errors.append({
                    "file": str(file_path),
                    "error": result["message"]
                })
    
    return {
        "status": "success",
        "message": f"Ingested {successful_files} files with {total_chunks} chunks",
        "successful_files": successful_files,
        "total_chunks": total_chunks,
        "errors": errors
    }

def clear_vectorstore():
    """
    Clear the vector store by deleting the index files
    """
    import shutil
    vectorstore_path = Path("vectorstore/faiss_index")
    
    if vectorstore_path.exists():
        shutil.rmtree(vectorstore_path)
        vectorstore_path.mkdir(parents=True, exist_ok=True)
        return True
    
    return False

def get_vectorstore_info() -> dict:
    """
    Get information about the current vector store
    
    Returns:
        Dictionary with vector store information
    """
    vectorstore = load_vectorstore()
    
    if vectorstore is None:
        return {
            "exists": False,
            "document_count": 0
        }
    
    # Get document count (approximate)
    try:
        # FAISS doesn't provide direct count, but we can estimate
        return {
            "exists": True,
            "document_count": len(vectorstore.docstore._dict)
        }
    except:
        return {
            "exists": True,
            "document_count": "unknown"
        }
