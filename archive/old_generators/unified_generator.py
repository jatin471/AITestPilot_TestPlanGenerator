from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.config import OPENAI_API_KEY
from langsmith_setup import get_project_name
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
        lines.append(f"TEST PLAN: {feature}")
        lines.append("=" * 80)
    else:
        lines.append(f"# TEST PLAN: {feature}")
        lines.append("=" * 80)
    lines.append("")
    
    # Roles and Responsibilities
    if "RolesAndResponsibilities" in plan_obj:
        if plain_text:
            lines.append("ROLES AND RESPONSIBILITIES")
        else:
            lines.append("## ROLES AND RESPONSIBILITIES")
        roles = plan_obj["RolesAndResponsibilities"]
        for role, desc in roles.items():
            if plain_text:
                lines.append(f"- {role}: {desc}")
            else:
                lines.append(f"- **{role}**: {desc}")
        lines.append("")
    
    # Introduction
    if "Introduction" in plan_obj:
        if plain_text:
            lines.append("INTRODUCTION")
        else:
            lines.append("## INTRODUCTION")
        intro = plan_obj["Introduction"]
        if "Background" in intro:
            if plain_text:
                lines.append(f"Background: {intro['Background']}")
            else:
                lines.append(f"**Background**: {intro['Background']}")
        if "Purpose" in intro:
            if plain_text:
                lines.append(f"Purpose: {intro['Purpose']}")
            else:
                lines.append(f"**Purpose**: {intro['Purpose']}")
        if "References" in intro and intro["References"]:
            if plain_text:
                lines.append("References:")
            else:
                lines.append("**References**:")
            for ref in intro["References"]:
                lines.append(f"  - {ref}")
        lines.append("")
    
    # Objectives
    if "Objectives" in plan_obj:
        if plain_text:
            lines.append("OBJECTIVES")
        else:
            lines.append("## OBJECTIVES")
        obj = plan_obj["Objectives"]
        if "FunctionalObjectives" in obj and obj["FunctionalObjectives"]:
            if plain_text:
                lines.append("Functional Objectives:")
            else:
                lines.append("**Functional Objectives**:")
            for item in obj["FunctionalObjectives"]:
                lines.append(f"  - {item}")
        if "NonFunctionalObjectives" in obj and obj["NonFunctionalObjectives"]:
            if plain_text:
                lines.append("Non-Functional Objectives:")
            else:
                lines.append("**Non-Functional Objectives**:")
            for item in obj["NonFunctionalObjectives"]:
                lines.append(f"  - {item}")
        if "AcceptanceCriteria" in obj and obj["AcceptanceCriteria"]:
            if plain_text:
                lines.append("Acceptance Criteria:")
            else:
                lines.append("**Acceptance Criteria**:")
            for item in obj["AcceptanceCriteria"]:
                lines.append(f"  - {item}")
        lines.append("")
    
    # Scope
    if "Scope" in plan_obj:
        if plain_text:
            lines.append("SCOPE")
        else:
            lines.append("## SCOPE")
        scope = plan_obj["Scope"]
        if "InScope" in scope and scope["InScope"]:
            if plain_text:
                lines.append("In Scope:")
            else:
                lines.append("**In Scope**:")
            for item in scope["InScope"]:
                lines.append(f"  - {item}")
        if "OutOfScope" in scope and scope["OutOfScope"]:
            if plain_text:
                lines.append("Out of Scope:")
            else:
                lines.append("**Out of Scope**:")
            for item in scope["OutOfScope"]:
                lines.append(f"  - {item}")
        lines.append("")
    
    # Environment
    if "Environment" in plan_obj:
        if plain_text:
            lines.append("TEST ENVIRONMENT")
        else:
            lines.append("## TEST ENVIRONMENT")
        env = plan_obj["Environment"]
        if "TestEnvironmentDetails" in env:
            if plain_text:
                lines.append(f"Details: {env['TestEnvironmentDetails']}")
            else:
                lines.append(f"**Details**: {env['TestEnvironmentDetails']}")
        if "ToolsAndFrameworks" in env and env["ToolsAndFrameworks"]:
            if plain_text:
                lines.append("Tools & Frameworks: " + ", ".join(env["ToolsAndFrameworks"]))
            else:
                lines.append("**Tools & Frameworks**: " + ", ".join(env["ToolsAndFrameworks"]))
        if "TestDataRequirements" in env:
            if plain_text:
                lines.append(f"Test Data: {env['TestDataRequirements']}")
            else:
                lines.append(f"**Test Data**: {env['TestDataRequirements']}")
        lines.append("")
    
    # Schedule and Milestones
    if "ScheduleAndMilestones" in plan_obj:
        if plain_text:
            lines.append("SCHEDULE AND MILESTONES")
        else:
            lines.append("## SCHEDULE AND MILESTONES")
        schedule = plan_obj["ScheduleAndMilestones"]
        if "StartDate" in schedule:
            if plain_text:
                lines.append(f"Start Date: {schedule['StartDate']}")
            else:
                lines.append(f"**Start Date**: {schedule['StartDate']}")
        if "EndDate" in schedule:
            if plain_text:
                lines.append(f"End Date: {schedule['EndDate']}")
            else:
                lines.append(f"**End Date**: {schedule['EndDate']}")
        if "Milestones" in schedule and schedule["Milestones"]:
            if plain_text:
                lines.append("Milestones:")
            else:
                lines.append("**Milestones**:")
            for milestone in schedule["Milestones"]:
                lines.append(f"  - {milestone}")
        lines.append("")
    
    # Risk and Mitigation
    if "RiskAndMitigation" in plan_obj and plan_obj["RiskAndMitigation"]:
        if plain_text:
            lines.append("RISK AND MITIGATION")
        else:
            lines.append("## RISK AND MITIGATION")
        for risk in plan_obj["RiskAndMitigation"]:
            if plain_text:
                lines.append(f"{risk.get('RiskID', 'N/A')}: {risk.get('Description', '')}")
            else:
                lines.append(f"**{risk.get('RiskID', 'N/A')}**: {risk.get('Description', '')}")
            lines.append(f"  - Impact: {risk.get('Impact', 'N/A')}")
            lines.append(f"  - Probability: {risk.get('Probability', 'N/A')}")
            lines.append(f"  - Mitigation: {risk.get('MitigationPlan', '')}")
            lines.append(f"  - Owner: {risk.get('Owner', 'N/A')}")
            lines.append("")
    
    # Deliverables
    if "Deliverables" in plan_obj:
        if plain_text:
            lines.append("DELIVERABLES")
        else:
            lines.append("## DELIVERABLES")
        deliv = plan_obj["Deliverables"]
        for key, value in deliv.items():
            if plain_text:
                lines.append(f"{key}: {value}")
            else:
                lines.append(f"**{key}**: {value}")
        lines.append("")
    
    # Test Case Summary
    if "TestCaseSummary" in plan_obj:
        if plain_text:
            lines.append("TEST CASE SUMMARY")
        else:
            lines.append("## TEST CASE SUMMARY")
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
            lines.append("## APPROVAL")
        approval = plan_obj["Approval"]
        if plain_text:
            lines.append(f"Prepared By: {approval.get('PreparedBy', 'N/A')}")
            lines.append(f"Reviewed By: {approval.get('ReviewedBy', 'N/A')}")
            lines.append(f"Approved By: {approval.get('ApprovedBy', 'N/A')}")
            lines.append(f"Date of Approval: {approval.get('DateOfApproval', 'N/A')}")
        else:
            lines.append(f"**Prepared By**: {approval.get('PreparedBy', 'N/A')}")
            lines.append(f"**Reviewed By**: {approval.get('ReviewedBy', 'N/A')}")
            lines.append(f"**Approved By**: {approval.get('ApprovedBy', 'N/A')}")
            lines.append(f"**Date of Approval**: {approval.get('DateOfApproval', 'N/A')}")
        lines.append("")
    
    lines.append("=" * 80)
    return "\n".join(lines)

def generate_complete_test_suite(text_content: str):
    """
    Generate features, test plans, and test cases in a single API call.
    
    Args:
        text_content: The complete PRD text content
        
    Returns:
        Dictionary containing features, plans, and cases
    """
    llm = ChatOpenAI(
        model="gpt-4.1",
        temperature=0,
        max_tokens=8000,  # Increased for comprehensive structured test plans
        openai_api_key=OPENAI_API_KEY,
        tags=["test_pilot", "unified_generation"]
    )
    
    prompt = ChatPromptTemplate.from_template("""
You are a QA expert analyzing a Product Requirements Document (PRD). Your task is to extract features and generate ONE comprehensive test plan covering all features, along with test cases for each user story.

**PRD Content:**
{prd_content}

**Instructions:**
1. Extract 3-5 key features from the PRD (identify the main functional areas)
2. Generate ONE comprehensive test plan that covers ALL features identified
3. For each user story in the PRD, generate 1-2 detailed test cases (analyze the PRD to count user stories)

**Test Plan Schema:**
The single comprehensive test plan must include these sections covering all features:
- RolesAndResponsibilities: QA Engineer, Developer, Product Manager, Reviewer
- Introduction: Background (mention all features), Purpose, References
- Objectives: Functional and Non-Functional objectives for all features, Acceptance Criteria
- Scope: InScope (list all features) and OutOfScope items
- Environment: Test environment details, tools/frameworks, test data requirements
- ScheduleAndMilestones: Start/End dates, key milestones
- RiskAndMitigation: Identified risks with impact, probability, and mitigation plans
- Deliverables: Test cases, test data, results, bug reports, summary reports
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
    "title": "Comprehensive Test Plan for [Project Name from PRD]",
    "plan": {{
      "RolesAndResponsibilities": {{
        "QAEngineer": "Role description",
        "Developer": "Role description",
        "ProductManager": "Role description",
        "Reviewer": "Role description"
      }},
      "Introduction": {{
        "Background": "Context covering all features identified",
        "Purpose": "Purpose of testing all features",
        "References": ["PRD link", "Jira link", "Design doc link"]
      }},
      "Objectives": {{
        "FunctionalObjectives": ["Objective covering all features"],
        "NonFunctionalObjectives": ["Performance", "Security", "Usability"],
        "AcceptanceCriteria": ["Criteria for all features"]
      }},
      "Scope": {{
        "InScope": ["All features listed"],
        "OutOfScope": ["Items not covered"]
      }},
      "Environment": {{
        "TestEnvironmentDetails": "OS, Browser, API endpoints, Data setup details",
        "ToolsAndFrameworks": ["Selenium", "Postman", "PyTest"],
        "TestDataRequirements": "Description of test data needed"
      }},
      "ScheduleAndMilestones": {{
        "StartDate": "YYYY-MM-DD",
        "EndDate": "YYYY-MM-DD",
        "Milestones": ["Milestone 1", "Milestone 2"]
      }},
      "RiskAndMitigation": [
        {{
          "RiskID": "R001",
          "Description": "Risk description",
          "Impact": "High/Medium/Low",
          "Probability": "High/Medium/Low",
          "MitigationPlan": "Mitigation strategy",
          "Owner": "Team/Person responsible"
        }}
      ],
      "Deliverables": {{
        "TestCases": "Number and description",
        "TestData": "Test data deliverables",
        "TestResults": "Expected test results format",
        "BugReports": "Bug reporting process",
        "SummaryReports": "Summary report format"
      }},
      "TestCaseSummary": {{
        "TotalTestCases": 0,
        "Passed": 0,
        "Failed": 0,
        "Blocked": 0,
        "Pending": 0
      }},
      "Approval": {{
        "PreparedBy": "QA Engineer name",
        "ReviewedBy": "Reviewer name",
        "ApprovedBy": "Approver name",
        "DateOfApproval": "YYYY-MM-DD"
      }}
    }}
  }},
  "test_cases": [
    {{
      "user_story": "User story description from PRD",
      "cases": [
        {{
          "title": "Test case title",
          "steps": ["Step 1", "Step 2", "Step 3"],
          "expected_result": "Expected outcome"
        }}
      ]
    }}
  ]
}}

**Important:**
- Extract exactly 3-5 features from the PRD
- Generate ONLY ONE comprehensive test plan covering all features
- Count the user stories in the PRD and generate 1-2 test cases per user story
- Return ONLY valid JSON, no markdown formatting or code blocks
- Ensure all JSON strings are properly escaped
- Fill in realistic values based on the PRD content
- Be comprehensive and professional
""")
    
    chain = (
        prompt 
        | llm
    ).with_config(
        run_name="unified_test_generation",
        tags=["test_pilot", "complete_generation"]
    )
    
    try:
        logger.info("Generating complete test suite with single API call...")
        response = chain.invoke({"prd_content": text_content})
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
        
        logger.info(f"Successfully generated {len(features)} features, {len(plans)} plan(s), {len(cases)} test cases")
        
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
        logger.error(f"Error in unified generation: {e}")
        raise
