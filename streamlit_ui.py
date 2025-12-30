import streamlit as st
import requests
import time
from langsmith import Client
from langsmith_setup import get_langsmith_client, get_project_name
import os
from datetime import datetime, timedelta
import pandas as pd
from services.chroma_module_manager import get_module_manager, HarnessModule

# Initialize session state
if "data" not in st.session_state:
    st.session_state.data = None
if "request_id" not in st.session_state:
    st.session_state.request_id = None
if "generation_time" not in st.session_state:
    st.session_state.generation_time = None
if "langsmith_metrics" not in st.session_state:
    st.session_state.langsmith_metrics = None
if "selected_module" not in st.session_state:
    st.session_state.selected_module = None

st.set_page_config(page_title="Test Plan Generator", layout="wide")

st.title("🧪 AI Test Pilot – Test Plan Generator")

# Initialize module manager
try:
    module_manager = get_module_manager()
    available_modules = module_manager.get_available_modules()
    indexed_modules = module_manager.get_indexed_modules()
except Exception as e:
    st.error(f"Error initializing module manager: {e}")
    available_modules = []
    indexed_modules = []

# Initialize LangSmith client
try:
    client = get_langsmith_client()
    project_name = get_project_name()
    langsmith_available = True
except Exception as e:
    langsmith_available = False
    st.warning(f"⚠️ LangSmith integration not available: {str(e)}")

backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")

# Module Selection
st.subheader("🎯 Select Harness Module")

if indexed_modules:
    # Show dropdown with indexed modules
    module_options = {mod["display_name"]: mod["name"] for mod in indexed_modules}
    
    # Create a narrower column for the dropdown
    col1, col2 = st.columns([1, 2])  # Make first column smaller
    with col1:
        selected_module_display = st.selectbox(
            "Choose Module:",
            options=list(module_options.keys()),
            help="Select the Harness module that matches your PRD content."
        )
    
    st.session_state.selected_module = module_options[selected_module_display]
else:
    st.warning("⚠️ No modules have been indexed yet. Please run the documentation indexing process first.")
    st.info("Available modules to index: " + ", ".join([mod["display_name"] for mod in available_modules]))
    st.session_state.selected_module = None

st.markdown("---")

# Create input method tabs
st.subheader("📥 Select Input Method")
input_tab1, input_tab2 = st.tabs(["📄 Confluence Page", "📎 Upload File"])

with input_tab1:
    page_ids = st.text_area(
        "Enter Confluence Page ID(s)",
        key="confluence_page_ids",
        placeholder="Enter single page ID or multiple IDs separated by commas (e.g., 123456 or 123456, 789012, 345678)",
        help="Enter one or more Confluence page IDs. For multiple pages, separate them with commas.",
        height=100
    )
    
    # Disable button if no module is selected
    module_selected = st.session_state.selected_module is not None
    generate_from_confluence = st.button(
        "🚀 Generate Test Plan", 
        key="confluence_btn",
        disabled=not module_selected,
        help="Select a Harness module first" if not module_selected else "Generate test plan using the selected module's context"
    )

with input_tab2:
    uploaded_files = st.file_uploader(
        "Upload PRD Document(s)",
        type=["pdf", "docx"],
        help="Upload one or more PDF or DOCX files containing your PRDs",
        accept_multiple_files=True,
        key="uploaded_files"
    )
    
    # Disable button if no module is selected or no files uploaded
    module_selected = st.session_state.selected_module is not None
    files_uploaded = uploaded_files is not None and len(uploaded_files) > 0
    
    generate_from_file = st.button(
        "🚀 Generate Test Plan", 
        key="file_btn", 
        disabled=not (module_selected and files_uploaded),
        help="Select a Harness module and upload file(s) first" if not (module_selected and files_uploaded) else "Generate test plan using the selected module's context"
    )

# Results section
st.markdown("---")
st.subheader("📊 Results")

# Handle Confluence generation
if generate_from_confluence and page_ids:
    start_time = time.time()
    request_id = datetime.now().strftime("%Y%m%d%H%M%S")
    st.session_state.request_id = request_id
    
    # Processing status in Results section
    status_placeholder = st.empty()
    progress_bar = st.progress(0)
    progress_text = st.empty()
    
    try:
        # Step 1: Initializing
        with status_placeholder:
            st.info("🔄 Initializing...")
        progress_text.markdown("**Step 1/4:** Initializing connection")
        progress_bar.progress(10)
        time.sleep(0.5)
        
        # Step 2: Fetching from Confluence
        with status_placeholder:
            st.info("📥 Fetching PRD from Confluence...")
        progress_text.markdown("**Step 2/4:** Fetching document from Confluence")
        progress_bar.progress(25)
        time.sleep(0.3)
        
        # Determine if single or multiple pages
        page_id_list = [pid.strip() for pid in page_ids.split(',') if pid.strip()]
        
        if len(page_id_list) == 1:
            # Single page
            res = requests.get(f"{backend_url}/prd/parse_prd/?page_id={page_id_list[0]}&module={st.session_state.selected_module}")
        else:
            # Multiple pages
            res = requests.get(f"{backend_url}/prd/parse_multiple_prds/?page_ids={page_ids}&module={st.session_state.selected_module}")
        res.raise_for_status()
        
        # Step 3: Processing with AI
        with status_placeholder:
            st.info("🤖 Generating test suite with AI...")
        progress_text.markdown("**Step 3/4:** AI is analyzing PRD and generating features, test plans, and test cases")
        progress_bar.progress(50)
        time.sleep(0.8)
        
        # Parse response
        data = res.json()
        
        # Simulate AI processing progress
        progress_bar.progress(70)
        time.sleep(0.5)
        
        # Step 4: Finalizing
        with status_placeholder:
            st.info("✨ Finalizing results...")
        progress_text.markdown("**Step 4/4:** Preparing results for display")
        progress_bar.progress(90)
        time.sleep(0.5)
        
        progress_bar.progress(100)
        time.sleep(0.2)
        
        st.session_state.data = data
        st.session_state.generation_time = time.time() - start_time
        
        # Clear processing indicators
        status_placeholder.empty()
        progress_text.empty()
        progress_bar.empty()
        
        # Show success message with metrics
        page_count = data.get('page_count', 1)
        page_info = f"Processed {page_count} page{'s' if page_count > 1 else ''}. " if page_count > 1 else ""
        st.success(f"✅ Processing complete in {st.session_state.generation_time:.2f} seconds! {page_info}Generated {len(data.get('plans', []))} test plans and {len(data.get('cases', []))} test cases.")

    except Exception as e:
        progress_bar.empty()
        status_placeholder.empty()
        progress_text.empty()
        st.error(f"❌ Error: {str(e)}")

# Handle File upload generation
if generate_from_file and uploaded_files:
    start_time = time.time()
    request_id = datetime.now().strftime("%Y%m%d%H%M%S")
    st.session_state.request_id = request_id
    
    # Processing status in Results section
    status_placeholder = st.empty()
    progress_bar = st.progress(0)
    progress_text = st.empty()
    
    try:
        file_count = len(uploaded_files)
        
        # Step 1: Uploading file(s)
        with status_placeholder:
            st.info(f"📤 Uploading {file_count} file{'s' if file_count > 1 else ''}...")
        progress_text.markdown(f"**Step 1/5:** Uploading file{'s' if file_count > 1 else ''} to server")
        progress_bar.progress(10)
        time.sleep(0.5)
        
        # Step 2: Parsing file(s)
        with status_placeholder:
            st.info(f"📄 Parsing document{'s' if file_count > 1 else ''}...")
        progress_text.markdown(f"**Step 2/5:** Extracting text from {file_count} file{'s' if file_count > 1 else ''}")
        progress_bar.progress(25)
        time.sleep(0.4)
        
        # Prepare files for upload and make API call with module parameter
        if file_count == 1:
            # Single file
            files = {"file": (uploaded_files[0].name, uploaded_files[0].getvalue(), uploaded_files[0].type)}
            data_payload = {"module": st.session_state.selected_module}
            res = requests.post(f"{backend_url}/file/parse_file/", files=files, data=data_payload)
        else:
            # Multiple files
            files = [("files", (f.name, f.getvalue(), f.type)) for f in uploaded_files]
            data_payload = {"module": st.session_state.selected_module}
            res = requests.post(f"{backend_url}/file/parse_multiple_files/", files=files, data=data_payload)
        res.raise_for_status()
        
        # Step 3: Processing content
        with status_placeholder:
            st.info("🔍 Processing document content...")
        progress_text.markdown("**Step 3/5:** Analyzing document structure")
        progress_bar.progress(45)
        time.sleep(0.6)
        
        # Step 4: Generating test suite
        with status_placeholder:
            st.info("🤖 Generating test suite with AI...")
        progress_text.markdown("**Step 4/5:** AI is analyzing content and generating features, test plans, and test cases")
        progress_bar.progress(60)
        time.sleep(0.8)
        
        # Parse response
        data = res.json()
        
        # Simulate AI processing progress
        progress_bar.progress(80)
        time.sleep(0.5)
        
        # Step 5: Finalizing
        with status_placeholder:
            st.info("✨ Finalizing results...")
        progress_text.markdown("**Step 5/5:** Preparing results for display")
        progress_bar.progress(90)
        time.sleep(0.5)
        
        progress_bar.progress(100)
        time.sleep(0.2)
        
        st.session_state.data = data
        st.session_state.generation_time = time.time() - start_time
        
        # Clear processing indicators
        status_placeholder.empty()
        progress_text.empty()
        progress_bar.empty()
        
        # Show success message with metrics
        file_count = data.get('file_count', len(uploaded_files))
        file_info = f"Processed {file_count} file{'s' if file_count > 1 else ''}. " if file_count > 1 else ""
        st.success(f"✅ Processing complete in {st.session_state.generation_time:.2f} seconds! {file_info}Generated {len(data.get('plans', []))} test plans and {len(data.get('cases', []))} test cases.")

    except Exception as e:
        progress_bar.empty()
        status_placeholder.empty()
        progress_text.empty()
        st.error(f"❌ Error: {str(e)}")

# Display results
if st.session_state.data is not None:
    data = st.session_state.data
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    st.markdown("---")
    
    # Display source information if available
    if "source" in data:
        st.info(f"📄 Source: {data['source']}")
    
    st.markdown("---")
    st.subheader("📤 Export Data")
    
    try:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Use plain text version for CSV if available, otherwise fallback to markdown version
            plans_data = data.get("plans_plain", data["plans"])
            plans_df = pd.DataFrame({"Test_Plan": plans_data})
            plans_csv = plans_df.to_csv(index=True)
            
            st.download_button(
                label="📥 Download Test Plans (CSV)",
                data=plans_csv,
                file_name=f"test_plans_{timestamp}.csv",
                mime="text/csv",
                key="download_plans",
                width='stretch'
            )
        
        with col2:
            # Use plain text version for CSV if available, otherwise fallback to markdown version
            cases_data = data.get("cases_plain", data["cases"])
            cases_df = pd.DataFrame({"Test_Case": cases_data})
            cases_csv = cases_df.to_csv(index=True)
            
            st.download_button(
                label="📥 Download Test Cases (CSV)",
                data=cases_csv,
                file_name=f"test_cases_{timestamp}.csv",
                mime="text/csv",
                key="download_cases",
                width='stretch'
            )
        
        with col3:
            combined_data = []
            cases_for_matrix = data.get("cases_plain", data["cases"])
            max_length = max(len(data["features"]), len(cases_for_matrix))
            
            for i in range(max_length):
                row = {
                    "Feature": data["features"][i] if i < len(data["features"]) else "",
                    "Test_Case": cases_for_matrix[i] if i < len(cases_for_matrix) else ""
                }
                combined_data.append(row)
            
            combined_df = pd.DataFrame(combined_data)
            combined_csv = combined_df.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Complete Matrix (CSV)",
                data=combined_csv,
                file_name=f"qa_test_matrix_{timestamp}.csv",
                mime="text/csv",
                key="download_matrix",
                width='stretch'
            )
    except Exception as e:
        st.warning(f"Error generating export files: {str(e)}")
    
    st.markdown("---")
    
    # Add custom CSS to make tab headings larger
    st.markdown("""
        <style>
            .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
                font-size: 1.5rem !important;
                font-weight: 600 !important;
            }
            .stTabs [data-baseweb="tab-list"] {
                gap: 24px;
            }
            .stTabs [data-baseweb="tab-list"] button {
                padding: 12px 20px !important;
            }
        </style>
    """, unsafe_allow_html=True)
    
    # Tabbed view for results
    result_tab1, result_tab2 = st.tabs(["📝 Test Plan", "🧪 Test Cases"])
    
    with result_tab1:
        st.subheader("Test Plan")
        for plan in data["plans"]:
            st.markdown(plan)
    
    with result_tab2:
        st.subheader("Test Cases")
        
        # Parse test cases into tabular format
        test_cases_data = []
        for i, tc in enumerate(data["cases"], 1):
            # Extract title (first line with **)
            lines = tc.split('\n')
            title = lines[0].replace('**', '').strip() if lines else f"Test Case {i}"
            
            # Extract steps
            steps = []
            expected_result = ""
            in_steps = False
            
            for line in lines[1:]:
                line = line.strip()
                if line.startswith('Steps:'):
                    in_steps = True
                    continue
                elif line.startswith('Expected Result:'):
                    expected_result = line.replace('Expected Result:', '').strip()
                    in_steps = False
                    continue
                elif in_steps and line and not line.startswith('Expected'):
                    # Remove numbering if present
                    step_text = line.lstrip('0123456789. ')
                    if step_text:
                        steps.append(step_text)
            
            # Format steps as numbered list
            steps_text = '\n'.join([f"{idx}. {step}" for idx, step in enumerate(steps, 1)])
            
            test_cases_data.append({
                "ID": f"TC-{i:03d}",
                "Title": title,
                "Steps": steps_text if steps_text else "N/A",
                "Expected Result": expected_result if expected_result else "N/A"
            })
        
        # Display as dataframe
        if test_cases_data:
            df = pd.DataFrame(test_cases_data)
            
            # Display with custom styling
            st.dataframe(
                df,
                width='stretch',
                height=400,
                column_config={
                    "ID": st.column_config.TextColumn("Test Case ID", width="small"),
                    "Title": st.column_config.TextColumn("Title", width="medium"),
                    "Steps": st.column_config.TextColumn("Test Steps", width="large"),
                    "Expected Result": st.column_config.TextColumn("Expected Result", width="medium")
                },
                hide_index=True
            )
            
            # Option to view individual test cases in detail
            st.markdown("---")
            with st.expander("📋 View Individual Test Cases (Detailed)"):
                for i, tc in enumerate(data["cases"], 1):
                    st.markdown(f"### Test Case {i}")
                    st.markdown(tc)
                    if i < len(data["cases"]):
                        st.markdown("---")
