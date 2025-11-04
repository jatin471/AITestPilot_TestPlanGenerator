# Test Plan Schema Implementation

## Overview

The test plan generator now produces comprehensive, industry-standard test plans following a structured schema with all essential sections.

## Test Plan Structure

Each generated test plan includes the following sections:

### Team Roles
- PM: Product Manager names/mentions
- DEV: Developer names/mentions
- QE: Quality Engineer names/mentions

### References
- PRD: Link to Product Requirements Document
- Epic: Jira/Epic ticket links

### 1. **Objective**
Clear statement of what this test plan validates

### 2. **Scope**
- **✅ In Scope**: Features and functionalities to be tested
- **❌ Out of Scope**: What will not be covered in this test cycle

### 3. **Test Environment**
Detailed environment setup, tools, APIs, test repositories/data

### 4. **Test Scenarios**
Table format with:
- Sr No.
- Scenario
- Test Steps
- Expected Result

### 5. **Test Data**
Description of test data samples, repositories, components needed

### 6. **Acceptance Criteria**
List of criteria that must be met for completion

### 7. **Risks**
Identified risks with mitigation strategies

### 8. **Reporting**
How test results will be captured (table format, defect tracking, screenshots)

### **Test Case Summary**
- Total Test Cases
- Passed
- Failed
- Blocked
- Pending

### **Approval**
- Prepared By
- Reviewed By
- Approved By
- Date of Approval

## Example Output Format

```
# Test Plan: EOL Status Enrichment for SBOM Components
================================================================================

PM → @Pranay Shah @lavakush.biyani
DEV → @Humanshu Arora @Shashwat Sachan
QE → @amol.thakurdware @Shreyansh Gupta

**PRD** → EOL - End of Life Status for SBOM components
**Epic** → SSCA-4121: OSS Top 10 - EOL detection for components

## 1. Objective
To validate that the SBOM generation process correctly fetches and enriches End-of-Life (EOL) status information for supported components (Maven, PyPI, NPM, Go) from public APIs and displays the EOL status as per the defined behavior.

## 2. Scope
**✅ In Scope:**
- Automatic EOL enrichment during SBOM generation
- Supported registries: Maven, PyPI, NPM, Go
- Visual indicators for EOL components in the UI
- Tooltips and highlighting of EOL components
- Direct dependencies enrichment
- API integration with endoflife.date, Deps.Dev, NPM Registry

**❌ Out of Scope:**
- Manual override of EOL status
- Prediction of future EOL dates
- Non-versioned components (e.g., latest)
- Transitive dependencies

## 3. Test Environment
SBOM Orchestration step on artifact or repo containing EOL Component. Access to configured APIs. Test components repository with known EOL and supported components:
- Example EOL components: log4j:log4j:1.2.17, @sanity/scheduled-publishing:1.4.1
- Example supported non-EOL components

## 4. Test Scenarios

| Sr No. | Scenario | Test Steps | Expected Result |
|--------|----------|------------|-----------------|
| 1 | EOL enrichment for Maven component | Generate SBOM for project with log4j:1.2.17. Observe API call to endoflife.date | Component is marked EOL in SBOM UI with icon and red row. Tooltip on hover shows EOL message. |
| 2 | EOL enrichment for PyPI component | Generate SBOM for project with known EOL PyPI package | Component is marked EOL similarly with visual indicators. |
| 3 | EOL enrichment for NPM component | Generate SBOM for @sanity/scheduled-publishing:1.4.1. Check NPM API response | Component shows EOL status and expected icon. |
| 4 | Performance Check | SBOM generation with 100 components | Enrichment completes in reasonable time (< expected SLA). |

## 5. Test Data
Sample repositories containing:
- EOL components
- Supported non-EOL components
- Latest version components
- Proprietary packages

## 6. Acceptance Criteria
- EOL enrichment happens automatically without manual intervention
- Visual indicators (red row, EOL icon, tooltip) appear correctly for flagged components
- No errors or crashes occur during API failure or invalid data
- Only direct dependencies are enriched
- Proper handling of non-versioned components
- Performance remains acceptable

## 7. Risks
- **API rate limits may throttle requests** → Implement retries/backoff strategy
- **Outdated API schema changes** → Monitor and update integration regularly
- **Incorrect false positives if version detection fails** → Add validation checks

## 8. Reporting
Test results captured in structured format:
| Component | Expected EOL | Actual EOL | API Response | Status (Pass/Fail) |
Defects filed for failures with logs, screenshots, and API responses.

## Test Case Summary
- Total Test Cases: 10
- Passed: 0
- Failed: 0
- Blocked: 0
- Pending: 10

## Approval
**Prepared By**: QA Engineer Name
**Reviewed By**: QA Lead Name
**Approved By**: Product Manager Name
**Date of Approval**: 2025-01-30

================================================================================
```

## Benefits

1. **Professional**: Industry-standard format
2. **Comprehensive**: All essential sections included
3. **Structured**: Easy to read and navigate
4. **Actionable**: Clear roles, risks, and deliverables
5. **Traceable**: References and approval workflow

## API Usage

The test plan generation still uses a **single API call** - the structured format is generated by the AI and then formatted for display.

## Integration

No changes needed to existing API endpoints:
- `GET /prd/parse_prd/?page_id=<id>`
- `POST /file/parse_file/`

The structured test plans are automatically generated and formatted.
