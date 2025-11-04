"""
Setup script to index Harness and Traceable documentation.
Run this once to build the vector database for RAG.

Usage:
    python setup_documentation_index.py
"""

import logging
from services.doc_context_retriever import DocContextRetriever

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Index Harness and Traceable documentation."""
    logger.info("=" * 80)
    logger.info("Documentation Indexing Setup")
    logger.info("=" * 80)
    
    retriever = DocContextRetriever(persist_directory="./chroma_db")
    
    # Define documentation sources with specific URLs
    # Note: Add more URLs as needed for comprehensive coverage
    doc_sources = [
        {
            "name": "Harness",
            "urls": [
                # Platform & Core Concepts
                # "https://developer.harness.io/docs/platform/get-started/key-concepts",
                # "https://developer.harness.io/docs/continuous-integration/get-started/overview",
                # "https://developer.harness.io/docs/continuous-delivery/get-started/key-concepts",
                # "https://developer.harness.io/docs/platform/pipelines/pipeline-basics",
                # "https://developer.harness.io/docs/platform/triggers/triggers-overview",
                # "https://developer.harness.io/docs/continuous-integration/use-ci/set-up-build-infrastructure/ci-stage-settings",
                # "https://developer.harness.io/docs/continuous-delivery/deploy-srv-diff-platforms/kubernetes/kubernetes-deployments-overview",
                # "https://developer.harness.io/docs/platform/variables-and-expressions/runtime-inputs",
                # "https://developer.harness.io/docs/continuous-delivery/x-platform-cd-features/advanced/deployment-concepts",
                
                "https://developer.harness.io/docs/software-supply-chain-assurance/artifact-security/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/artifact-security/slsa/create-slsa-policies",
                "https://developer.harness.io/docs/software-supply-chain-assurance/artifact-security/slsa/generate-slsa",
                "https://developer.harness.io/docs/software-supply-chain-assurance/artifact-security/slsa/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/artifact-security/slsa/verify-slsa",
                "https://developer.harness.io/docs/software-supply-chain-assurance/dashboards-and-reports/compliance",
                "https://developer.harness.io/docs/software-supply-chain-assurance/dashboards-and-reports/component-summary",
                "https://developer.harness.io/docs/software-supply-chain-assurance/dashboards-and-reports/component-violations",
                "https://developer.harness.io/docs/software-supply-chain-assurance/dashboards-and-reports/view-licenses",
                "https://developer.harness.io/docs/software-supply-chain-assurance/faq",
                "https://developer.harness.io/docs/software-supply-chain-assurance/get-started/",
                "https://developer.harness.io/docs/software-supply-chain-assurance/get-started/key-concepts",
                "https://developer.harness.io/docs/software-supply-chain-assurance/get-started/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/how-to-guides/eol-scoring-system",
                "https://developer.harness.io/docs/software-supply-chain-assurance/how-to-guides/label-components-from-image",
                "https://developer.harness.io/docs/software-supply-chain-assurance/how-to-guides/spdx-vs-cyclonedx",
                "https://developer.harness.io/docs/software-supply-chain-assurance/manage-risk-and-compliance/cicd-security-posture-management-cicdspm",
                "https://developer.harness.io/docs/software-supply-chain-assurance/manage-risk-and-compliance/manage-compliance-posture",
                "https://developer.harness.io/docs/software-supply-chain-assurance/manage-risk-and-compliance/opensource-security-risk-management",
                "https://developer.harness.io/docs/software-supply-chain-assurance/manage-risk-and-compliance/repository-security-posture-management-rspm",
                "https://developer.harness.io/docs/software-supply-chain-assurance/manage-risk-and-compliance/standards-and-rule-definitions",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/create-sbom-policies",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/define-sbom-policies",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/enforce-sbom-policies",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/generate-sbom-for-artifacts",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/generate-sbom-for-repositories",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/ingest-sbom-data",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/ingest-sbom-from-sto-scanners",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/create-remediation-tracker",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/track-remediation-progress",
                "https://developer.harness.io/docs/software-supply-chain-assurance/slsa/generate-slsa",
                "https://developer.harness.io/docs/software-supply-chain-assurance/slsa/overview",
                "https://developer.harness.io/docs/software-supply-chain-assurance/slsa/verify-slsa",
                "https://developer.harness.io/docs/software-supply-chain-assurance/ssca-supported",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/artifact-security/overview.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/artifact-security/slsa/create-slsa-policies.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/artifact-security/slsa/generate-slsa.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/artifact-security/slsa/overview.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/artifact-security/slsa/verify-slsa.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/dashboards-and-reports/compliance.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/dashboards-and-reports/component-summary.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/dashboards-and-reports/component-violations.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/dashboards-and-reports/view-licenses.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/faq.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/get-started/get-started.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/get-started/key-concepts.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/get-started/overview.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/how-to-guides/eol-scoring-system.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/how-to-guides/label-components-from-image.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/how-to-guides/spdx-vs-cyclonedx.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/manage-risk-and-compliance/cicd-security-posture-management-cicdspm.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/manage-risk-and-compliance/manage-compliance-posture.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/manage-risk-and-compliance/opensource-security-risk-management.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/manage-risk-and-compliance/repository-security-posture-management-rspm.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/manage-risk-and-compliance/standards-and-rule-definitions.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/create-sbom-policies.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/define-sbom-policies.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/enforce-sbom-policies.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/generate-sbom-for-artifacts.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/generate-sbom-for-repositories.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/ingest-sbom-data.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/ingest-sbom-from-sto-scanners.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/overview.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/create-remediation-tracker.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/overview.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/open-source-management/remediation-tracker/track-remediation-progress.md",
                "https://github.com/harness/developer-hub/tree/main/docs/software-supply-chain-assurance/ssca-supported.md",
            ]
        },
        # {
        #     "name": "Traceable",
        #     "urls": [
        #         "https://docs.traceable.ai/docs/introduction",
        #         "https://docs.traceable.ai/docs/getting-started",
        #         "https://docs.traceable.ai/docs/api-catalog",
        #         "https://docs.traceable.ai/docs/api-security-testing",
        #         "https://docs.traceable.ai/docs/threat-detection",
        #         "https://docs.traceable.ai/docs/api-discovery",
        #         "https://docs.traceable.ai/docs/integrations",
        #     ]
        # }
    ]
    
    logger.info("\nDocumentation sources to index:")
    for source in doc_sources:
        logger.info(f"  - {source['name']}: {len(source['urls'])} pages")
    
    logger.info("\nStarting indexing process...")
    logger.info("This may take several minutes depending on documentation size.")
    logger.info("-" * 80)
    
    try:
        retriever.index_documentation(doc_sources)
        
        logger.info("-" * 80)
        logger.info("✅ Documentation indexing completed successfully!")
        logger.info(f"Vector database saved to: {retriever.persist_directory}")
        logger.info("\nYou can now use the context-aware test generation.")
        logger.info("\n💡 Tip: To add more documentation pages, edit setup_documentation_index.py")
        logger.info("   and add URLs to the doc_sources list, then re-run this script.")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"❌ Error during indexing: {e}")
        logger.error("Please check your internet connection and try again.")
        raise


if __name__ == "__main__":
    main()
