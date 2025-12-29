"""
Enhanced unified generator with external documentation context.
Uses RAG to retrieve relevant product documentation for better test generation.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.config import OPENAI_API_KEY
from langsmith_setup import get_project_name
from services.doc_context_retriever import get_retriever
from services.chroma_module_manager import get_module_manager, HarnessModule
import json
import logging

logger = logging.getLogger(__name__)


def format_test_plan(plan_obj: dict, feature: str, plain_text: bool = False) -> str:
    """
    Format a structured test plan object into a readable string.
    
    Args:
        plan_obj: Dictionary containing test plan structure
        feature: Feature name/description
        plain_text: If True, format without markdown (for CSV export)
        
    Returns:
        Formatted test plan as string
    """
    lines = []
    
    # Title formatting
    if plain_text:
        lines.append(f"Test Plan: {feature}")
        lines.append("=" * 80)
    else:
        lines.append(f"# Test Plan: {feature}")
        lines.append("=" * 80)
    lines.append("")
    
    # Team Roles
    if "TeamRoles" in plan_obj:
        roles = plan_obj["TeamRoles"]
        if "PM" in roles:
            pm_value = roles['PM'] if roles['PM'] else ""
            lines.append(f"**PM** → {pm_value}  ")
        if "DEV" in roles:
            dev_value = roles['DEV'] if roles['DEV'] else ""
            lines.append(f"**DEV** → {dev_value}  ")
        if "QE" in roles:
            qe_value = roles['QE'] if roles['QE'] else ""
            lines.append(f"**QE** → {qe_value}  ")
        lines.append("")
    
    # References
    if "References" in plan_obj:
        refs = plan_obj["References"]
        if "PRD" in refs:
            prd_value = refs['PRD'] if refs['PRD'] else ""
            if plain_text:
                lines.append(f"PRD → {prd_value}")
            else:
                lines.append(f"**PRD** → {prd_value}  ")
        if "Epic" in refs:
            epic_value = refs['Epic'] if refs['Epic'] else ""
            if plain_text:
                lines.append(f"Epic → {epic_value}")
            else:
                lines.append(f"**Epic** → {epic_value}  ")
        lines.append("")
    
    # Objective
    if "Objective" in plan_obj:
        if plain_text:
            lines.append("1. OBJECTIVE")
        else:
            lines.append("## 1. Objective")
        lines.append(plan_obj["Objective"])
        lines.append("")
    
    # Scope
    if "Scope" in plan_obj:
        if plain_text:
            lines.append("2. SCOPE")
        else:
            lines.append("## 2. Scope")
        scope = plan_obj["Scope"]
        if "InScope" in scope and scope["InScope"]:
            if plain_text:
                lines.append("In Scope:")
            else:
                lines.append("**✅ In Scope:**")
            for item in scope["InScope"]:
                lines.append(f"- {item}")
            lines.append("")
        if "OutOfScope" in scope and scope["OutOfScope"]:
            if plain_text:
                lines.append("Out of Scope:")
            else:
                lines.append("**❌ Out of Scope:**")
            for item in scope["OutOfScope"]:
                lines.append(f"- {item}")
        lines.append("")
    
    # Test Environment
    if "TestEnvironment" in plan_obj:
        if plain_text:
            lines.append("3. TEST ENVIRONMENT")
        else:
            lines.append("## 3. Test Environment")
        lines.append(plan_obj["TestEnvironment"])
        lines.append("")
    
    # Test Scenarios
    if "TestScenarios" in plan_obj and plan_obj["TestScenarios"]:
        if plain_text:
            lines.append("4. TEST SCENARIOS")
        else:
            lines.append("## 4. Test Scenarios")
        lines.append("")
        
        if not plain_text:
            # Table header
            lines.append("| Sr No. | Scenario | Test Steps | Expected Result |")
            lines.append("|--------|----------|------------|-----------------|")
            for scenario in plan_obj["TestScenarios"]:
                sr_no = scenario.get("SrNo", "")
                scen = scenario.get("Scenario", "").replace("|", "\\|")
                steps = scenario.get("TestSteps", "").replace("|", "\\|").replace("\n", "<br>")
                result = scenario.get("ExpectedResult", "").replace("|", "\\|").replace("\n", "<br>")
                lines.append(f"| {sr_no} | {scen} | {steps} | {result} |")
        else:
            for scenario in plan_obj["TestScenarios"]:
                lines.append(f"Sr No: {scenario.get('SrNo', 'N/A')}")
                lines.append(f"Scenario: {scenario.get('Scenario', '')}")
                lines.append(f"Test Steps: {scenario.get('TestSteps', '')}")
                lines.append(f"Expected Result: {scenario.get('ExpectedResult', '')}")
                lines.append("")
        lines.append("")
    
    # Test Data
    if "TestData" in plan_obj:
        if plain_text:
            lines.append("5. TEST DATA")
        else:
            lines.append("## 5. Test Data")
        lines.append(plan_obj["TestData"])
        lines.append("")
    
    # Acceptance Criteria
    if "AcceptanceCriteria" in plan_obj and plan_obj["AcceptanceCriteria"]:
        if plain_text:
            lines.append("6. ACCEPTANCE CRITERIA")
        else:
            lines.append("## 6. Acceptance Criteria")
        for item in plan_obj["AcceptanceCriteria"]:
            lines.append(f"- {item}")
        lines.append("")
    
    # Risks
    if "Risks" in plan_obj and plan_obj["Risks"]:
        if plain_text:
            lines.append("7. RISKS")
        else:
            lines.append("## 7. Risks")
        for risk in plan_obj["Risks"]:
            risk_desc = risk.get("Risk", "")
            mitigation = risk.get("Mitigation", "")
            if plain_text:
                lines.append(f"- {risk_desc} -> {mitigation}")
            else:
                lines.append(f"- **{risk_desc}** → {mitigation}")
        lines.append("")
    
    # Reporting
    if "Reporting" in plan_obj:
        if plain_text:
            lines.append("8. REPORTING")
        else:
            lines.append("## 8. Reporting")
        lines.append(plan_obj["Reporting"])
        lines.append("")
    
    # Test Case Summary
    if "TestCaseSummary" in plan_obj:
        if plain_text:
            lines.append("TEST CASE SUMMARY")
        else:
            lines.append("## Test Case Summary")
        summary = plan_obj["TestCaseSummary"]
        lines.append(f"- Total Test Cases: {summary.get('TotalTestCases', 0)}")
        lines.append(f"- Passed: {summary.get('Passed', 0)}")
        lines.append(f"- Failed: {summary.get('Failed', 0)}")
        lines.append(f"- Blocked: {summary.get('Blocked', 0)}")
        lines.append(f"- Pending: {summary.get('Pending', 0)}")
        lines.append("")
    
    # Approval
    if "Approval" in plan_obj:
        if plain_text:
            lines.append("APPROVAL")
        else:
            lines.append("## Approval")
        approval = plan_obj["Approval"]
        approved_by = approval.get('ApprovedBy', '')
        
        if plain_text:
            lines.append(f"Approved By → {approved_by}")
        else:
            lines.append(f"**Approved By** → {approved_by}  ")
        lines.append("")
    
    lines.append("=" * 80)
    return "\n".join(lines)


def generate_complete_test_suite_with_context(text_content: str, product_name: str = ""):
    """
    Generate features, test plans, and test cases with external documentation context.
    
    Args:
        text_content: The complete PRD text content
        product_name: Name of the product (e.g., "Harness", "Traceable")
        
    Returns:
        Dictionary containing features, plans, and cases
    """
    # Retrieve relevant documentation context
    retriever = get_retriever()
    doc_context = ""
    
    try:
        # Load existing index if available
        if retriever.load_existing_index():
            logger.info("Retrieving relevant product documentation context...")
            doc_context = retriever.get_product_context(text_content, product_name)
            logger.info(f"Retrieved {len(doc_context)} characters of context")
        else:
            logger.warning("No documentation index found. Proceeding without external context.")
    except Exception as e:
        logger.error(f"Error retrieving documentation context: {e}")
        doc_context = ""
    
    llm = ChatOpenAI(
        model="gpt-4.1",
        temperature=0,
        max_tokens=8000,
        openai_api_key=OPENAI_API_KEY,
        tags=["test_pilot", "unified_generation_with_context"]
    )
    
    prompt = ChatPromptTemplate.from_template("""
You are a QA expert analyzing a Product Requirements Document (PRD) with access to official product documentation. Your task is to extract features and generate ONE comprehensive test plan covering all features, along with test cases for each user story.

**Product Documentation Context:**
{doc_context}

**PRD Content:**
{prd_content}

**Instructions:**
1. Extract the EXACT main document title/heading from the PRD (the primary title at the very top, NOT section headings like "Background", "Objective", etc.) to use as the test plan title
2. Extract 3-5 key features from the PRD (identify the main functional areas)
3. Use the product documentation context to understand technical details, APIs, and best practices
4. Generate ONE comprehensive test plan that covers ALL features identified
5. For each user story in the PRD, generate 1-2 detailed test cases (analyze the PRD to count user stories)
6. Incorporate product-specific testing considerations from the documentation

**Test Plan Schema:**
The single comprehensive test plan must include these sections covering all features:
- TeamRoles: PM (Product Manager), DEV (Developer), QE (Quality Engineer) with names/mentions
- References: PRD link, Epic/Jira links
- Objective: Single clear objective statement for what this test plan validates
- Scope: InScope (✅) and OutOfScope (❌) items with clear lists
- TestEnvironment: Environment details, tools, APIs, test data setup
- TestScenarios: Table format with Sr No., Scenario, Test Steps, Expected Result
- TestData: Description of test data needed
- AcceptanceCriteria: Clear criteria that must be met for completion
- Risks: Identified risks with mitigation strategies
- Reporting: How test results will be captured and reported
- TestCaseSummary: Total test cases breakdown (Passed/Failed/Blocked/Pending)
- Approval: Prepared by, Reviewed by, Approved by, Date

**Output Format (JSON):**
Return a valid JSON object with this exact structure:
{{
  "features": [
    "Feature 1 description",
    "Feature 2 description",
    "Feature 3 description"
  ],
  "test_plan": {{
    "title": "EXACT main document title from PRD (primary title at top, NOT section headings)",
    "plan": {{
      "TeamRoles": {{
        "PM": "",
        "DEV": "",
        "QE": ""
      }},
      "References": {{
        "PRD": "",
        "Epic": ""
      }},
      "Objective": "Clear statement of what this test plan validates (covering all features)",
      "Scope": {{
        "InScope": ["Feature 1 to be tested", "Feature 2 to be tested", "Feature 3 to be tested"],
        "OutOfScope": ["Items not covered in this test cycle"]
      }},
      "TestEnvironment": "Detailed environment setup, tools, APIs, test repositories/data",
      "TestScenarios": [
        {{
          "SrNo": 1,
          "Scenario": "Scenario description",
          "TestSteps": "Step-by-step test execution instructions",
          "ExpectedResult": "Expected outcome with specific criteria"
        }}
      ],
      "TestData": "Description of test data samples, repositories, components needed",
      "AcceptanceCriteria": [
        "Criteria 1 that must be met",
        "Criteria 2 that must be met",
        "Criteria 3 that must be met"
      ],
      "Risks": [
        {{
          "Risk": "Risk description",
          "Mitigation": "Mitigation strategy (e.g., implement retries, monitor APIs)"
        }}
      ],
      "Reporting": "How test results will be captured (e.g., table format, defect tracking, screenshots)",
      "TestCaseSummary": {{
        "TotalTestCases": 0,
        "Passed": 0,
        "Failed": 0,
        "Blocked": 0,
        "Pending": 0
      }},
      "Approval": {{
        "ApprovedBy": ""
      }}
    }}
  }},
  "test_cases": [
    {{
      "user_story": "User story description from PRD",
      "cases": [
        {{
          "title": "Test case title (use product-specific terminology)",
          "steps": ["Step 1 (reference APIs/features from docs)", "Step 2", "Step 3"],
          "expected_result": "Expected outcome (based on product behavior from docs)"
        }}
      ]
    }}
  ]
}}

**Important:**
- **Use the EXACT main document title from the PRD (the primary title at the top, NOT section headings like "Background", "Objective", "Introduction") - do not paraphrase, reword, or modify it**
- Extract exactly 3-5 features from the PRD
- Generate ONLY ONE comprehensive test plan covering all features
- Count the user stories in the PRD and generate 1-2 test cases per user story
- Use the product documentation context to make test cases more accurate and product-specific
- Return ONLY valid JSON, no markdown formatting or code blocks
- Ensure all JSON strings are properly escaped
- Fill in realistic values based on the PRD content AND product documentation
- **CRITICAL: Leave TeamRoles (PM, DEV, QE), References (PRD, Epic), and Approval field (ApprovedBy) as empty strings "" - do not fill in any names, links, or dates**
- Be comprehensive and professional
""")
    
    chain = (
        prompt 
        | llm
    ).with_config(
        run_name="unified_test_generation_with_context",
        tags=["test_pilot", "complete_generation", "with_context"]
    )
    
    try:
        logger.info("Generating complete test suite with documentation context...")
        response = chain.invoke({
            "prd_content": text_content,
            "doc_context": doc_context if doc_context else "No external documentation context available."
        })
        content = response.content.strip()
        
        # Remove markdown code blocks if present
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        # Parse JSON response
        result = json.loads(content)
        
        # Transform to match existing API format
        features = result.get("features", [])
        
        # Format single comprehensive test plan (both markdown and plain text)
        plans = []
        plans_plain = []
        test_plan_data = result.get("test_plan", {})
        if test_plan_data:
            plan_obj = test_plan_data.get("plan", {})
            plan_title = test_plan_data.get("title", "Comprehensive Test Plan")
            # Markdown version for display
            plan_text = format_test_plan(plan_obj, plan_title, plain_text=False)
            plans.append(plan_text)
            # Plain text version for CSV export
            plan_text_plain = format_test_plan(plan_obj, plan_title, plain_text=True)
            plans_plain.append(plan_text_plain)
        
        # Format test cases as strings (both markdown and plain text)
        cases = []
        cases_plain = []
        for tc_group in result.get("test_cases", []):
            user_story = tc_group.get("user_story", "")
            for case in tc_group.get("cases", []):
                # Markdown version for display
                case_text = f"**{case['title']}**\n\n"
                if user_story:
                    case_text += f"User Story: {user_story}\n\n"
                case_text += "Steps:\n"
                for i, step in enumerate(case['steps'], 1):
                    case_text += f"{i}. {step}\n"
                case_text += f"\nExpected Result: {case['expected_result']}"
                cases.append(case_text)
                
                # Plain text version for CSV export
                case_text_plain = f"{case['title']}\n\n"
                if user_story:
                    case_text_plain += f"User Story: {user_story}\n\n"
                case_text_plain += "Steps:\n"
                for i, step in enumerate(case['steps'], 1):
                    case_text_plain += f"{i}. {step}\n"
                case_text_plain += f"\nExpected Result: {case['expected_result']}"
                cases_plain.append(case_text_plain)
        
        logger.info(f"Successfully generated {len(features)} features, {len(plans)} plan(s), {len(cases)} test cases with context")
        
        return {
            "features": features,
            "plans": plans,
            "plans_plain": plans_plain,
            "cases": cases,
            "cases_plain": cases_plain
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON response: {e}")
        logger.error(f"Response content: {content[:500]}")
        
        # Fallback: Return basic structure
        return {
            "features": ["Error parsing response - please try again"],
            "plans": ["Unable to generate test plan due to parsing error"],
            "plans_plain": ["Unable to generate test plan due to parsing error"],
            "cases": ["Unable to generate test cases due to parsing error"],
            "cases_plain": ["Unable to generate test cases due to parsing error"]
        }
    
    except Exception as e:
        logger.error(f"Error in unified generation with context: {e}")
        raise


def generate_complete_test_suite_with_module_context(text_content: str, harness_module: HarnessModule, confluence_id: str = ""):
    """
    Generate features, test plans, and test cases with module-specific documentation context.
    
    Args:
        text_content: The complete PRD text content
        harness_module: The specific Harness module for context retrieval
        confluence_id: Optional Confluence page ID for additional context
        
    Returns:
        Dictionary containing features, plans, and cases
    """
    # Retrieve module-specific documentation context
    module_manager = get_module_manager()
    doc_context = ""
    
    try:
        logger.info(f"Retrieving {harness_module.value} documentation context...")
        doc_context = module_manager.get_module_context_for_prd(
            harness_module, 
            text_content, 
            confluence_id
        )
        logger.info(f"Retrieved {len(doc_context)} characters of {harness_module.value} context")
    except Exception as e:
        logger.error(f"Error retrieving {harness_module.value} documentation context: {e}")
        doc_context = ""
    
    llm = ChatOpenAI(
        model="gpt-4.1",
        temperature=0,
        max_tokens=8000,
        openai_api_key=OPENAI_API_KEY,
        tags=["test_pilot", "unified_generation_with_module_context", harness_module.name.lower()]
    )
    
    prompt = ChatPromptTemplate.from_template("""
You are a QA expert analyzing a Product Requirements Document (PRD) with access to official {module_name} documentation. Your task is to extract features and generate ONE comprehensive test plan covering all features, along with test cases for each user story.

**{module_name} Documentation Context:**
{doc_context}

**PRD Content:**
{prd_content}

**Instructions:**
1. Extract the EXACT main document title/heading from the PRD (the primary title at the very top, NOT section headings like "Background", "Objective", etc.) to use as the test plan title
2. Extract 3-5 key features from the PRD (identify the main functional areas)
3. Use the {module_name} documentation context to understand technical details, APIs, workflows, and best practices specific to {module_name}
4. Generate ONE comprehensive test plan that covers ALL features identified
5. For each user story in the PRD, generate 1-2 detailed test cases (analyze the PRD to count user stories)
6. Incorporate {module_name}-specific testing considerations from the documentation
7. Focus on {module_name} workflows, integrations, and functionality

**Test Plan Schema:**
The single comprehensive test plan must include these sections covering all features:
- TeamRoles: PM (Product Manager), DEV (Developer), QE (Quality Engineer) with names/mentions
- References: PRD link, Epic/Jira links
- Objective: Single clear objective statement for what this test plan validates in the context of {module_name}
- Scope: InScope (✅) and OutOfScope (❌) items with clear lists specific to {module_name} functionality
- TestEnvironment: Environment details, tools, APIs, test data setup specific to {module_name}
- TestScenarios: Table format with Sr No., Scenario, Test Steps, Expected Result (focus on {module_name} workflows)
- TestData: Description of test data needed for {module_name} testing
- AcceptanceCriteria: Clear criteria that must be met for completion in {module_name} context
- Risks: Identified risks with mitigation strategies specific to {module_name}
- Reporting: How test results will be captured and reported
- TestCaseSummary: Total test cases breakdown (Passed/Failed/Blocked/Pending)
- Approval: Prepared by, Reviewed by, Approved by, Date

**Output Format (JSON):**
Return a valid JSON object with this exact structure:
{{
  "features": [
    "Feature 1 description (related to {module_name})",
    "Feature 2 description (related to {module_name})",
    "Feature 3 description (related to {module_name})"
  ],
  "test_plan": {{
    "title": "EXACT main document title from PRD (primary title at top, NOT section headings)",
    "plan": {{
      "TeamRoles": {{
        "PM": "",
        "DEV": "",
        "QE": ""
      }},
      "References": {{
        "PRD": "",
        "Epic": ""
      }},
      "Objective": "Clear statement of what this test plan validates in {module_name} (covering all features)",
      "Scope": {{
        "InScope": ["Feature 1 to be tested in {module_name}", "Feature 2 to be tested in {module_name}", "Feature 3 to be tested in {module_name}"],
        "OutOfScope": ["Items not covered in this {module_name} test cycle"]
      }},
      "TestEnvironment": "Detailed {module_name} environment setup, tools, APIs, test repositories/data",
      "TestScenarios": [
        {{
          "SrNo": 1,
          "Scenario": "{module_name} scenario description",
          "TestSteps": "Step-by-step {module_name} test execution instructions",
          "ExpectedResult": "Expected outcome with {module_name}-specific criteria"
        }}
      ],
      "TestData": "Description of {module_name} test data samples, repositories, components needed",
      "AcceptanceCriteria": [
        "Criteria 1 that must be met for {module_name}",
        "Criteria 2 that must be met for {module_name}",
        "Criteria 3 that must be met for {module_name}"
      ],
      "Risks": [
        {{
          "Risk": "{module_name} risk description",
          "Mitigation": "Mitigation strategy for {module_name} (e.g., implement retries, monitor APIs)"
        }}
      ],
      "Reporting": "How {module_name} test results will be captured (e.g., table format, defect tracking, screenshots)",
      "TestCaseSummary": {{
        "TotalTestCases": 0,
        "Passed": 0,
        "Failed": 0,
        "Blocked": 0,
        "Pending": 0
      }},
      "Approval": {{
        "ApprovedBy": ""
      }}
    }}
  }},
  "test_cases": [
    {{
      "user_story": "User story description from PRD (related to {module_name})",
      "cases": [
        {{
          "title": "Test case title (use {module_name}-specific terminology)",
          "steps": ["Step 1 (reference {module_name} APIs/features from docs)", "Step 2", "Step 3"],
          "expected_result": "Expected outcome (based on {module_name} behavior from docs)"
        }}
      ]
    }}
  ]
}}

**Important:**
- **Use the EXACT main document title from the PRD (the primary title at the top, NOT section headings like "Background", "Objective", "Introduction") - do not paraphrase, reword, or modify it**
- Extract exactly 3-5 features from the PRD that are relevant to {module_name}
- Generate ONLY ONE comprehensive test plan covering all features in the context of {module_name}
- Count the user stories in the PRD and generate 1-2 test cases per user story, focusing on {module_name} functionality
- Use the {module_name} documentation context to make test cases more accurate and module-specific
- Return ONLY valid JSON, no markdown formatting or code blocks
- Ensure all JSON strings are properly escaped
- Fill in realistic values based on the PRD content AND {module_name} documentation
- **CRITICAL: Leave TeamRoles (PM, DEV, QE), References (PRD, Epic), and Approval field (ApprovedBy) as empty strings "" - do not fill in any names, links, or dates**
- Focus on {module_name} workflows, integrations, APIs, and specific functionality
""")
    
    try:
        # Create the chain and invoke
        chain = prompt | llm
        
        logger.info(f"Generating complete test suite with {harness_module.value} context...")
        response = chain.invoke({
            "prd_content": text_content,
            "doc_context": doc_context if doc_context else f"No {harness_module.value} documentation context available.",
            "module_name": harness_module.value
        })
        
        content = response.content
        logger.info(f"Generated response length: {len(content)} characters")
        
        # Parse JSON response
        result = json.loads(content)
        
        # Extract and format features
        features = result.get("features", [])
        
        # Format single comprehensive test plan (both markdown and plain text)
        plans = []
        plans_plain = []
        test_plan_data = result.get("test_plan", {})
        if test_plan_data:
            plan_obj = test_plan_data.get("plan", {})
            plan_title = test_plan_data.get("title", f"Comprehensive {harness_module.value} Test Plan")
            # Markdown version for display
            plan_text = format_test_plan(plan_obj, plan_title, plain_text=False)
            plans.append(plan_text)
            # Plain text version for CSV export
            plan_text_plain = format_test_plan(plan_obj, plan_title, plain_text=True)
            plans_plain.append(plan_text_plain)
        
        # Format test cases as strings (both markdown and plain text)
        cases = []
        cases_plain = []
        for tc_group in result.get("test_cases", []):
            user_story = tc_group.get("user_story", "")
            for case in tc_group.get("cases", []):
                # Markdown version for display
                case_text = f"**{case['title']}**\n\n"
                if user_story:
                    case_text += f"User Story: {user_story}\n\n"
                case_text += f"Module: {harness_module.value}\n\n"
                case_text += "Steps:\n"
                for i, step in enumerate(case['steps'], 1):
                    case_text += f"{i}. {step}\n"
                case_text += f"\nExpected Result: {case['expected_result']}"
                cases.append(case_text)
                
                # Plain text version for CSV export
                case_text_plain = f"{case['title']}\n\n"
                if user_story:
                    case_text_plain += f"User Story: {user_story}\n\n"
                case_text_plain += f"Module: {harness_module.value}\n\n"
                case_text_plain += "Steps:\n"
                for i, step in enumerate(case['steps'], 1):
                    case_text_plain += f"{i}. {step}\n"
                case_text_plain += f"\nExpected Result: {case['expected_result']}"
                cases_plain.append(case_text_plain)
        
        logger.info(f"Successfully generated {len(features)} features, {len(plans)} plan(s), {len(cases)} test cases with {harness_module.value} context")
        
        return {
            "features": features,
            "plans": plans,
            "plans_plain": plans_plain,
            "cases": cases,
            "cases_plain": cases_plain,
            "module": harness_module.value
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON response: {e}")
        logger.error(f"Response content: {content[:500]}")
        
        # Fallback: Return basic structure
        return {
            "features": ["Error parsing response - please try again"],
            "plans": ["Unable to generate test plan due to parsing error"],
            "plans_plain": ["Unable to generate test plan due to parsing error"],
            "cases": ["Unable to generate test cases due to parsing error"],
            "cases_plain": ["Unable to generate test cases due to parsing error"],
            "module": harness_module.value
        }
    
    except Exception as e:
        logger.error(f"Error in unified generation with {harness_module.value} context: {e}")
        raise
