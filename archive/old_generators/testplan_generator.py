from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from utils.config import OPENAI_API_KEY
from langsmith_setup import get_project_name

def generate_test_plan(features):
    plans = []
    
    llm = ChatOpenAI(
        model="gpt-4.1", 
        max_tokens=10,
        openai_api_key=OPENAI_API_KEY,
        tags=["test_pilot", "test_plan_generation"]
    )
    
    prompt = ChatPromptTemplate.from_template(
        "Generate a simple, brief test plan for this feature. Don't use any formatting like markdown, asterisks, headers, or section titles. Use plain text only:\n{feature}"
    )
    
    chain = (
        {"feature": RunnablePassthrough()} 
        | prompt 
        | llm
    ).with_config(
        run_name="generate_test_plan",
        tags=["test_pilot", "planning"]
    )
    
    for feature in features:
        plan = chain.invoke(feature).content
        plans.append(plan)
    
    return plans
