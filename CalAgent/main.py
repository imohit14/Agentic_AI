from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from autogen_ext.auth.azure import AzureTokenProvider
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
import requests
import os
import asyncio

#---------------- Load Environment ---------------- #

# load_dotenv()
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
api_key = os.getenv('API_KEY')
azure_endpoint = os.getenv('AZURE_ENDPOINT')
azure_deployment = os.getenv('AZURE_DEPLOYMENT')
model = os.getenv('MODEL')
api_version = os.getenv('API_VERSION')
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
token_provider = AzureTokenProvider(
    DefaultAzureCredential(),
    "https://cognitiveservices.azure.com/.default",
)

#---------------- Brain ---------------- #

model_client = AzureOpenAIChatCompletionClient(
    azure_deployment=azure_deployment,
    model=model,
    api_version=api_version,
    azure_endpoint=azure_endpoint,
    api_key=api_key,     
)
#--------------------Simple Tool function--------------------#

def calculator(expression: str) -> str:
    """Evaluate a math expression like '2+2*5'"""
    try:
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception:
        return "Invalid math expression."

#--------------------Agent--------------------#
agent = AssistantAgent(
    name="assistant",
    model_client=model_client,
    tools=[calculator],
    system_message="Use tools to solve tasks. If user asks anything else than calculation, respond that you can only help with calculations.",
    # system_message="Use tools to solve tasks.",
)

# ---------------- Final Call ---------------- #
async def run_agent(user_input: str):
    result = await agent.run(task=user_input)
    if result.messages:
        return result.messages[-1].content
    return "No response from agent."
