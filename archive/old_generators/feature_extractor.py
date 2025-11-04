from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough
from utils.config import OPENAI_API_KEY
from langsmith_setup import get_project_name

def extract_features(chunks):
    features = []
    
    llm = ChatOpenAI(
        model="gpt-4.1", 
        temperature=0,
        max_tokens=10,
        openai_api_key=OPENAI_API_KEY,
        tags=["test_pilot", "feature_extraction"]
    )
    
    prompt = PromptTemplate.from_template(
        "Extract key features or testable flows from this PRD. Format each feature as a brief title without any markdown formatting (no asterisks or special characters). Focus on the main functionality:\n\n{doc_chunk}"
    )
    
    chain = (
        {"doc_chunk": RunnablePassthrough()} 
        | prompt 
        | llm
    ).with_config(
        run_name="extract_features",
        tags=["test_pilot", "prd_analysis"]
    )
    
    for chunk in chunks:
        response = chain.invoke(chunk)
        content = response.content.strip()
        feature_lines = [line.strip() for line in content.split('\n') if line.strip()]
        features.extend(feature_lines)
    
    return features
