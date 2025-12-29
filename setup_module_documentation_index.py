"""
Setup script to index Harness module documentation into separate ChromaDB collections.
This script allows indexing documentation for specific Harness modules.
"""

import logging
from services.chroma_module_manager import get_module_manager, HarnessModule
import argparse
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Sample documentation sources for each SCS module
# In a real implementation, you would have actual URLs for each module's documentation
MODULE_DOCUMENTATION_SOURCES = {
    # Core Platform Modules
    HarnessModule.CD_GITOPS: [
        {
            "name": "Harness CD & GitOps Documentation",
            "urls": [
                "https://developer.harness.io/docs/continuous-delivery/",
                "https://developer.harness.io/docs/continuous-delivery/get-started/",
                "https://developer.harness.io/docs/continuous-delivery/gitops/",
            ]
        }
    ],
    HarnessModule.CI: [
        {
            "name": "Harness CI Documentation",
            "urls": [
                "https://developer.harness.io/docs/continuous-integration/",
                "https://developer.harness.io/docs/continuous-integration/use-ci/",
                "https://developer.harness.io/docs/continuous-integration/get-started/",
            ]
        }
    ],
    HarnessModule.IDP: [
        {
            "name": "Harness Internal Developer Portal Documentation",
            "urls": [
                "https://developer.harness.io/docs/internal-developer-portal/",
                "https://developer.harness.io/docs/internal-developer-portal/get-started/",
                "https://developer.harness.io/docs/internal-developer-portal/catalog/",
            ]
        }
    ],
    HarnessModule.IACM: [
        {
            "name": "Harness IaCM Documentation",
            "urls": [
                "https://developer.harness.io/docs/infrastructure-as-code-management/",
                "https://developer.harness.io/docs/infrastructure-as-code-management/get-started/",
                "https://developer.harness.io/docs/infrastructure-as-code-management/workspaces/",
            ]
        }
    ],
    HarnessModule.DATABASE_DEVOPS: [
        {
            "name": "Harness Database DevOps Documentation",
            "urls": [
                "https://developer.harness.io/docs/database-devops/",
                "https://developer.harness.io/docs/database-devops/get-started/",
            ]
        }
    ],
    HarnessModule.ARTIFACT_REGISTRY: [
        {
            "name": "Harness Artifact Registry Documentation",
            "urls": [
                "https://developer.harness.io/docs/artifact-registry/",
                "https://developer.harness.io/docs/artifact-registry/get-started/",
            ]
        }
    ],
    HarnessModule.CLOUD_DEV_ENVIRONMENTS: [
        {
            "name": "Harness Cloud Development Environments Documentation",
            "urls": [
                "https://developer.harness.io/docs/cloud-development-environments/",
                "https://developer.harness.io/docs/cloud-development-environments/get-started/",
            ]
        }
    ],
    
    # Feature & Testing Modules
    HarnessModule.FEATURE_MANAGEMENT: [
        {
            "name": "Harness Feature Management & Experimentation Documentation",
            "urls": [
                "https://developer.harness.io/docs/feature-flags/",
                "https://developer.harness.io/docs/feature-flags/get-started/",
                "https://developer.harness.io/docs/feature-flags/ff-using-flags/",
            ]
        }
    ],
    HarnessModule.CHAOS_ENGINEERING: [
        {
            "name": "Harness Chaos Engineering Documentation",
            "urls": [
                "https://developer.harness.io/docs/chaos-engineering/",
                "https://developer.harness.io/docs/chaos-engineering/get-started/",
                "https://developer.harness.io/docs/chaos-engineering/chaos-faults/",
            ]
        }
    ],
    HarnessModule.AI_TEST_AUTOMATION: [
        {
            "name": "Harness AI Test Automation Documentation",
            "urls": [
                "https://developer.harness.io/docs/ai-test-automation/",
                "https://developer.harness.io/docs/ai-test-automation/get-started/",
            ]
        }
    ],
    HarnessModule.AI_SRE: [
        {
            "name": "Harness AI SRE Documentation",
            "urls": [
                "https://developer.harness.io/docs/ai-sre/",
                "https://developer.harness.io/docs/ai-sre/get-started/",
            ]
        }
    ],
    
    # Security Modules
    HarnessModule.APP_API_SECURITY_POSTURE: [
        {
            "name": "Harness Application & API Security Posture Documentation",
            "urls": [
                "https://developer.harness.io/docs/application-security/",
                "https://developer.harness.io/docs/application-security/get-started/",
                "https://developer.harness.io/docs/application-security/security-posture/",
            ]
        }
    ],
    HarnessModule.APP_API_RUNTIME_PROTECTION: [
        {
            "name": "Harness Application & API Runtime Protection Documentation",
            "urls": [
                "https://developer.harness.io/docs/application-security/runtime-protection/",
                "https://developer.harness.io/docs/application-security/runtime-protection/get-started/",
            ]
        }
    ],
    HarnessModule.APP_API_SECURITY_TESTING: [
        {
            "name": "Harness Application & API Security Testing Documentation",
            "urls": [
                "https://developer.harness.io/docs/application-security/security-testing/",
                "https://developer.harness.io/docs/application-security/security-testing/get-started/",
            ]
        }
    ],
    HarnessModule.SECURITY_TESTING_ORCHESTRATION: [
        {
            "name": "Harness Security Testing Orchestration Documentation",
            "urls": [
                "https://developer.harness.io/docs/security-testing-orchestration/",
                "https://developer.harness.io/docs/security-testing-orchestration/get-started/",
                "https://developer.harness.io/docs/security-testing-orchestration/sto-techref-category/",
            ]
        }
    ],
    HarnessModule.SUPPLY_CHAIN_SECURITY: [
        {
            "name": "Harness Supply Chain Security Documentation",
            "urls": [
                "https://developer.harness.io/docs/software-supply-chain-assurance/",
                "https://developer.harness.io/docs/software-supply-chain-assurance/get-started/",
                "https://developer.harness.io/docs/software-supply-chain-assurance/ssca-policies/",
            ]
        }
    ]
}

def index_module_documentation(module_name: str):
    """Index documentation for a specific module."""
    try:
        # Get module enum
        module = HarnessModule[module_name.upper()]
        logger.info(f"Starting indexing for {module.value}...")
        
        # Get module manager
        manager = get_module_manager()
        
        # Get documentation sources for the module
        doc_sources = MODULE_DOCUMENTATION_SOURCES.get(module, [])
        
        if not doc_sources:
            logger.warning(f"No documentation sources configured for {module.value}")
            return False
        
        # Index the documentation
        manager.index_module_documentation(module, doc_sources)
        
        # Get stats
        stats = manager.get_module_stats(module)
        logger.info(f"Successfully indexed {module.value}: {stats['documents']} documents")
        
        return True
        
    except KeyError:
        logger.error(f"Invalid module name: {module_name}")
        logger.info(f"Available modules: {[m.name for m in HarnessModule]}")
        return False
    except Exception as e:
        logger.error(f"Error indexing {module_name}: {e}")
        return False

def index_all_modules():
    """Index documentation for all available modules."""
    logger.info("Starting indexing for all modules...")
    success_count = 0
    total_count = len(HarnessModule)
    
    for module in HarnessModule:
        try:
            logger.info(f"Indexing {module.value}...")
            manager = get_module_manager()
            doc_sources = MODULE_DOCUMENTATION_SOURCES.get(module, [])
            
            if not doc_sources:
                logger.warning(f"No documentation sources configured for {module.value}, skipping...")
                continue
            
            manager.index_module_documentation(module, doc_sources)
            stats = manager.get_module_stats(module)
            logger.info(f"✅ Successfully indexed {module.value}: {stats['documents']} documents")
            success_count += 1
            
        except Exception as e:
            logger.error(f"❌ Error indexing {module.value}: {e}")
    
    logger.info(f"Indexing complete: {success_count}/{total_count} modules indexed successfully")
    return success_count == total_count

def list_modules():
    """List all available modules and their indexing status."""
    manager = get_module_manager()
    available_modules = manager.get_available_modules()
    indexed_modules = {mod["name"]: mod for mod in manager.get_indexed_modules()}
    
    print("\n📋 Harness Modules Status:")
    print("=" * 60)
    
    for module in available_modules:
        module_name = module["name"]
        display_name = module["display_name"]
        
        if module_name in indexed_modules:
            # Get stats for indexed modules
            try:
                module_enum = HarnessModule[module_name]
                stats = manager.get_module_stats(module_enum)
                status = f"✅ Indexed ({stats['documents']} docs)"
            except:
                status = "✅ Indexed"
        else:
            status = "❌ Not indexed"
        
        print(f"{display_name:<40} {status}")
    
    print("=" * 60)
    print(f"Total modules: {len(available_modules)}")
    print(f"Indexed modules: {len(indexed_modules)}")

def main():
    parser = argparse.ArgumentParser(description="Setup Harness module documentation indexing")
    parser.add_argument(
        "--module", 
        type=str, 
        help="Index specific module (e.g., CI, CD, FEATURE_FLAGS)"
    )
    parser.add_argument(
        "--all", 
        action="store_true", 
        help="Index all available modules"
    )
    parser.add_argument(
        "--list", 
        action="store_true", 
        help="List all modules and their indexing status"
    )
    
    args = parser.parse_args()
    
    if args.list:
        list_modules()
    elif args.all:
        success = index_all_modules()
        sys.exit(0 if success else 1)
    elif args.module:
        success = index_module_documentation(args.module)
        sys.exit(0 if success else 1)
    else:
        # Default: show help and list modules
        parser.print_help()
        print()
        list_modules()

if __name__ == "__main__":
    main()
