"""
Documentation Context Retriever using RAG (Retrieval Augmented Generation)
Integrates external documentation (Harness, Traceable) for enhanced test generation.
"""

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader, SitemapLoader
from utils.config import OPENAI_API_KEY
import logging
import os
from typing import List, Dict

logger = logging.getLogger(__name__)

class DocContextRetriever:
    """Retrieves relevant context from external documentation sources."""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize the documentation context retriever.
        
        Args:
            persist_directory: Directory to persist the vector database
        """
        self.persist_directory = persist_directory
        # Use text-embedding-3-small - newer, cheaper, and more widely available
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=OPENAI_API_KEY
        )
        self.vectorstore = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
    def index_documentation(self, doc_sources: List[Dict[str, str]]):
        """
        Index documentation from multiple sources.
        
        Args:
            doc_sources: List of documentation sources with 'name' and 'urls' (list of URLs)
                        Example: [
                            {"name": "Harness", "urls": ["https://developer.harness.io/docs/page1", ...]},
                            {"name": "Traceable", "urls": ["https://docs.traceable.ai/page1", ...]}
                        ]
        """
        logger.info("Starting documentation indexing...")
        all_documents = []
        
        for source in doc_sources:
            try:
                logger.info(f"Loading {source['name']} documentation...")
                urls = source.get('urls', [])
                
                if not urls:
                    logger.warning(f"No URLs provided for {source['name']}, skipping...")
                    continue
                
                logger.info(f"Loading {len(urls)} pages from {source['name']}")
                
                # Load from multiple URLs
                loader = WebBaseLoader(urls)
                loader.requests_per_second = 2  # Be respectful to servers
                
                documents = loader.load()
                
                # Add metadata
                for doc in documents:
                    doc.metadata['source_name'] = source['name']
                
                all_documents.extend(documents)
                logger.info(f"Loaded {len(documents)} documents from {source['name']}")
                
            except Exception as e:
                logger.error(f"Error loading {source['name']} documentation: {e}")
                logger.error(f"Details: {str(e)}")
                continue
        
        if not all_documents:
            raise ValueError("No documents were successfully loaded")
        
        # Split documents into chunks
        logger.info("Splitting documents into chunks...")
        splits = self.text_splitter.split_documents(all_documents)
        logger.info(f"Created {len(splits)} document chunks")
        
        # Create vector store
        logger.info("Creating vector store...")
        self.vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        logger.info("Documentation indexing complete!")
        
    def load_existing_index(self):
        """Load existing vector store from disk."""
        if os.path.exists(self.persist_directory):
            logger.info("Loading existing vector store...")
            self.vectorstore = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            logger.info("Vector store loaded successfully")
            return True
        return False
    
    def retrieve_relevant_context(self, query: str, k: int = 5) -> str:
        """
        Retrieve relevant documentation context for a query.
        
        Args:
            query: The query to search for relevant documentation
            k: Number of relevant chunks to retrieve
            
        Returns:
            Formatted string with relevant documentation context
        """
        if not self.vectorstore:
            logger.warning("Vector store not initialized. Loading existing index...")
            if not self.load_existing_index():
                logger.error("No vector store available. Please index documentation first.")
                return ""
        
        try:
            # Retrieve relevant documents
            docs = self.vectorstore.similarity_search(query, k=k)
            
            # Format context
            context_parts = []
            for i, doc in enumerate(docs, 1):
                source_name = doc.metadata.get('source_name', 'Unknown')
                source_url = doc.metadata.get('source', 'N/A')
                context_parts.append(
                    f"[Context {i} from {source_name}]\n"
                    f"Source: {source_url}\n"
                    f"{doc.page_content}\n"
                )
            
            return "\n---\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return ""
    
    def get_product_context(self, prd_content: str, product_name: str = "") -> str:
        """
        Get relevant product documentation context based on PRD content.
        
        Args:
            prd_content: The PRD text content
            product_name: Name of the product (e.g., "Harness", "Traceable")
            
        Returns:
            Relevant documentation context
        """
        # Create a query from PRD content (extract key terms)
        query = f"{product_name} {prd_content[:500]}"  # Use first 500 chars as query
        
        logger.info(f"Retrieving product context for: {product_name}")
        context = self.retrieve_relevant_context(query, k=5)
        
        return context


# Singleton instance
_retriever_instance = None

def get_retriever() -> DocContextRetriever:
    """Get or create the global retriever instance."""
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = DocContextRetriever()
    return _retriever_instance


if __name__ == "__main__":
    # Example usage: Test retrieval
    logging.basicConfig(level=logging.INFO)
    retriever = get_retriever()
    
    # Try to load existing index
    if retriever.load_existing_index():
        logger.info("Testing retrieval...")
        context = retriever.retrieve_relevant_context("Harness pipeline deployment", k=3)
        logger.info(f"Retrieved context:\n{context[:500]}...")
    else:
        logger.warning("No index found. Run setup_documentation_index.py first.")
