import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from database import maintenance_db
from failure_predictor import failure_predictor
from rul_estimator import estimate_rul
from maintenance_scheduler import (
    prioritize_maintenance, recommend_maintenance_type,
    calculate_cost_benefit, schedule_maintenance_window
)

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

@tool
def predict_failure(asset_id: int) -> str:
    """
    Predict failure probability for an asset.
    Args:
        asset_id: Asset ID
    Returns:
        JSON string with failure prediction
    """
    try:
        asset = maintenance_db.get_asset(asset_id)
        if not asset:
            return json.dumps({"error": f"Asset {asset_id} not found"})
        
        # Predict failure
        prob, risk_level = failure_predictor.predict_failure(asset)
        
        # Estimate RUL
        rul_data = estimate_rul(asset)
        
        # Log prediction
        maintenance_db.log_prediction({
            'asset_id': asset_id,
            'failure_probability': prob,
            'risk_level': risk_level,
            'rul_days': rul_data['rul_days'],
            'health_percentage': rul_data['health_percentage']
        })
        
        return json.dumps({
            "asset_id": asset_id,
            "asset_name": asset['name'],
            "failure_probability": round(prob, 3),
            "risk_level": risk_level,
            **rul_data
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def estimate_asset_rul(asset_id: int) -> str:
    """
    Estimate Remaining Useful Life for an asset.
    Args:
        asset_id: Asset ID
    Returns:
        JSON string with RUL estimate
    """
    try:
        asset = maintenance_db.get_asset(asset_id)
        if not asset:
            return json.dumps({"error": f"Asset {asset_id} not found"})
        
        rul_data = estimate_rul(asset)
        
        return json.dumps({
            "asset_id": asset_id,
            "asset_name": asset['name'],
            **rul_data
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def recommend_maintenance(asset_id: int) -> str:
    """
    Get maintenance recommendations for an asset.
    Args:
        asset_id: Asset ID
    Returns:
        JSON string with maintenance recommendations
    """
    try:
        asset = maintenance_db.get_asset(asset_id)
        if not asset:
            return json.dumps({"error": f"Asset {asset_id} not found"})
        
        # Get predictions
        prob, risk_level = failure_predictor.predict_failure(asset)
        rul_data = estimate_rul(asset)
        
        # Recommend maintenance type
        maintenance_type = recommend_maintenance_type(prob, rul_data['rul_days'])
        
        # Calculate cost-benefit
        cost_benefit = calculate_cost_benefit(prob)
        
        # Schedule window
        schedule = schedule_maintenance_window(asset['name'], 1, rul_data['rul_days'])
        
        return json.dumps({
            "asset_id": asset_id,
            "asset_name": asset['name'],
            "maintenance_type": maintenance_type,
            "cost_benefit": cost_benefit,
            "recommended_schedule": schedule,
            "failure_probability": round(prob, 3),
            "rul_days": rul_data['rul_days']
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

# Define Tools
tools = [predict_failure, estimate_asset_rul, recommend_maintenance]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a Predictive Maintenance AI Assistant for manufacturing operations.

Your role is to help maintenance teams prevent equipment failures and optimize maintenance schedules.

When analyzing assets:
- Use predict_failure to assess failure risk
- Use estimate_asset_rul for Remaining Useful Life estimates
- Use recommend_maintenance for maintenance planning
- Explain predictions in business terms
- Prioritize by risk and cost impact
- Provide concrete maintenance actions

Risk Levels:
- Critical (>75%): Immediate action required
- High (50-75%): Schedule within 2 weeks
- Medium (25-50%): Schedule within 1 month
- Low (<25%): Continue monitoring

Focus on preventing downtime and reducing total cost of ownership."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the predictive maintenance agent."""
    print("\nPredictive Maintenance Agent")
    print("=" * 50)
    
    test_input = "Analyze asset ID 1 and provide maintenance recommendations"
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()
