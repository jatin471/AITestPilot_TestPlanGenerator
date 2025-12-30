"""
ChromaDB Module Manager for Harness Modules
Manages separate ChromaDB collections for each Harness module with module-specific data storage and retrieval.
"""

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
from utils.config import OPENAI_API_KEY
import logging
import os
from typing import List, Dict, Optional
from enum import Enum

logger = logging.getLogger(__name__)

class HarnessModule(Enum):
    """Enumeration of Harness SCS (Software Delivery Platform) modules."""
    # Core Platform Modules
    CD_GITOPS = "Continuous Delivery & GitOps"
    CI = "Continuous Integration"
    IDP = "Internal Developer Portal"
    IACM = "Infrastructure as Code Management"
    DATABASE_DEVOPS = "Database DevOps"
    ARTIFACT_REGISTRY = "Artifact Registry"
    CLOUD_DEV_ENVIRONMENTS = "Cloud Development Environments"
    
    # Feature & Testing Modules
    FEATURE_MANAGEMENT = "Feature Management & Experimentation"
    CHAOS_ENGINEERING = "Chaos Engineering"
    AI_TEST_AUTOMATION = "AI Test Automation"
    AI_SRE = "AI SRE"
    
    # Security Modules
    APP_API_SECURITY_POSTURE = "Application & API Security Posture"
    APP_API_RUNTIME_PROTECTION = "Application & API Runtime Protection"
    APP_API_SECURITY_TESTING = "Application & API Security Testing"
    SECURITY_TESTING_ORCHESTRATION = "Security Testing Orchestration"
    SUPPLY_CHAIN_SECURITY = "Supply Chain Security"

class ChromaModuleManager:
    """Manages ChromaDB collections for different Harness modules."""
    
    def __init__(self, persist_directory: str = None):
        """
        Initialize the ChromaDB module manager.
        
        Args:
            persist_directory: Base directory to persist the vector databases.
                             If None, uses CHROMA_DB_PATH env var or defaults to "./chroma_db"
        """
        if persist_directory is None:
            persist_directory = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.persist_directory = persist_directory
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=OPENAI_API_KEY
        )
        self.vectorstores = {}  # Cache for loaded vectorstores
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # Ensure base directory exists
        os.makedirs(persist_directory, exist_ok=True)
    
    def _get_collection_name(self, module: HarnessModule) -> str:
        """Get collection name for a module."""
        return f"harness_{module.name.lower()}"
    
    def _get_module_directory(self, module: HarnessModule) -> str:
        """Get directory path for a module's ChromaDB collection."""
        return os.path.join(self.persist_directory, self._get_collection_name(module))
    
    def get_available_modules(self) -> List[Dict[str, str]]:
        """Get list of available Harness modules."""
        return [
            {"name": module.name, "display_name": module.value}
            for module in HarnessModule
        ]
    
    def get_indexed_modules(self) -> List[Dict[str, str]]:
        """Get list of modules that have been indexed (have data)."""
        indexed_modules = []
        for module in HarnessModule:
            module_dir = self._get_module_directory(module)
            if os.path.exists(module_dir) and os.listdir(module_dir):
                indexed_modules.append({
                    "name": module.name,
                    "display_name": module.value
                })
        return indexed_modules
    
    def index_module_documentation(self, module: HarnessModule, doc_sources: List[Dict[str, str]]):
        """
        Index documentation for a specific module.
        
        Args:
            module: The Harness module to index
            doc_sources: List of documentation sources with 'name' and 'urls'
        """
        logger.info(f"Starting documentation indexing for {module.value}...")
        all_documents = []
        
        for source in doc_sources:
            try:
                logger.info(f"Loading {source['name']} documentation for {module.value}...")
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
                    doc.metadata['harness_module'] = module.value
                    doc.metadata['module_key'] = module.name
                
                all_documents.extend(documents)
                logger.info(f"Loaded {len(documents)} documents from {source['name']}")
                
            except Exception as e:
                logger.error(f"Error loading {source['name']} documentation: {e}")
                continue
        
        if not all_documents:
            raise ValueError(f"No documents were successfully loaded for {module.value}")
        
        # Split documents into chunks
        logger.info("Splitting documents into chunks...")
        splits = self.text_splitter.split_documents(all_documents)
        logger.info(f"Created {len(splits)} document chunks")
        
        # Create module-specific vector store
        module_dir = self._get_module_directory(module)
        logger.info(f"Creating vector store for {module.value} at {module_dir}...")
        
        vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=self.embeddings,
            persist_directory=module_dir,
            collection_name=self._get_collection_name(module)
        )
        
        # Cache the vectorstore
        self.vectorstores[module.name] = vectorstore
        logger.info(f"Documentation indexing complete for {module.value}!")
    
    def load_module_vectorstore(self, module: HarnessModule) -> Optional[Chroma]:
        """Load existing vector store for a module."""
        module_dir = self._get_module_directory(module)
        
        if module.name in self.vectorstores:
            return self.vectorstores[module.name]
        
        if os.path.exists(module_dir):
            try:
                logger.info(f"Loading existing vector store for {module.value}...")
                vectorstore = Chroma(
                    persist_directory=module_dir,
                    embedding_function=self.embeddings,
                    collection_name=self._get_collection_name(module)
                )
                self.vectorstores[module.name] = vectorstore
                logger.info(f"Vector store loaded successfully for {module.value}")
                return vectorstore
            except Exception as e:
                logger.error(f"Error loading vector store for {module.value}: {e}")
                return None
        
        logger.warning(f"No vector store found for {module.value}")
        return None
    
    def retrieve_module_context(self, module: HarnessModule, query: str, k: int = 5) -> str:
        """
        Retrieve relevant documentation context for a query from a specific module.
        
        Args:
            module: The Harness module to search in
            query: The query to search for relevant documentation
            k: Number of relevant chunks to retrieve
            
        Returns:
            Formatted string with relevant documentation context
        """
        vectorstore = self.load_module_vectorstore(module)
        
        if not vectorstore:
            logger.error(f"No vector store available for {module.value}. Please index documentation first.")
            return ""
        
        try:
            # Retrieve relevant documents
            docs = vectorstore.similarity_search(query, k=k)
            
            # Format context
            context_parts = []
            for i, doc in enumerate(docs, 1):
                source_name = doc.metadata.get('source_name', 'Unknown')
                source_url = doc.metadata.get('source', 'N/A')
                harness_module = doc.metadata.get('harness_module', module.value)
                
                context_parts.append(
                    f"[Context {i} from {harness_module} - {source_name}]\n"
                    f"Source: {source_url}\n"
                    f"{doc.page_content}\n"
                )
            
            return "\n---\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error retrieving context from {module.value}: {e}")
            return ""
    
    def get_module_context_for_prd(self, module: HarnessModule, prd_content: str, confluence_id: str = "") -> str:
        """
        Get relevant module-specific documentation context based on PRD content.
        
        Args:
            module: The Harness module to search in
            prd_content: The PRD text content
            confluence_id: Optional Confluence page ID for additional context
            
        Returns:
            Relevant documentation context from the specified module
        """
        # Create a query from PRD content and module context
        query_parts = [module.value, prd_content[:500]]
        if confluence_id:
            query_parts.append(f"confluence:{confluence_id}")
        
        query = " ".join(query_parts)
        
        logger.info(f"Retrieving context for {module.value} with confluence ID: {confluence_id}")
        context = self.retrieve_module_context(module, query, k=5)
        
        return context
    
    def search_across_modules(self, query: str, modules: List[HarnessModule] = None, k: int = 3) -> Dict[str, str]:
        """
        Search across multiple modules and return results grouped by module.
        
        Args:
            query: The search query
            modules: List of modules to search in (if None, searches all indexed modules)
            k: Number of results per module
            
        Returns:
            Dictionary with module names as keys and context as values
        """
        if modules is None:
            modules = [HarnessModule[mod["name"]] for mod in self.get_indexed_modules()]
        
        results = {}
        for module in modules:
            context = self.retrieve_module_context(module, query, k=k)
            if context:
                results[module.value] = context
        
        return results
    
    def get_module_stats(self, module: HarnessModule) -> Dict[str, int]:
        """Get statistics for a module's vector store."""
        vectorstore = self.load_module_vectorstore(module)
        
        if not vectorstore:
            return {"documents": 0, "chunks": 0}
        
        try:
            # Get collection info
            collection = vectorstore._collection
            count = collection.count()
            
            return {
                "documents": count,
                "chunks": count  # In ChromaDB, each chunk is stored as a document
            }
        except Exception as e:
            logger.error(f"Error getting stats for {module.value}: {e}")
            return {"documents": 0, "chunks": 0}


# Singleton instance
_module_manager_instance = None

def get_module_manager() -> ChromaModuleManager:
    """Get or create the global module manager instance."""
    global _module_manager_instance
    if _module_manager_instance is None:
        _module_manager_instance = ChromaModuleManager()
    return _module_manager_instance


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    manager = get_module_manager()
    
    # List available modules
    logger.info("Available Harness modules:")
    for module in manager.get_available_modules():
        logger.info(f"  - {module['display_name']} ({module['name']})")
    
    # List indexed modules
    indexed = manager.get_indexed_modules()
    logger.info(f"Indexed modules: {len(indexed)}")
    for module in indexed:
        logger.info(f"  - {module['display_name']}")
