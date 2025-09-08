from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from autogen_ext.auth.azure import AzureTokenProvider
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
import requests
import os
import asyncio

#---------------- Load Environment ---------------- #

load_dotenv()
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

# async def web_search(query: str) -> str:
#     """Find information on the web"""
#     return "AutoGen is a programming framework for building multi-agent applications."

#--------------------Tool with API call W/O API KEY--------------------########

# async def web_search(query: str) -> str:
#     """Search the web using DuckDuckGo API"""
#     url = "https://api.duckduckgo.com/"
#     params = {"q": query, "format": "json"}
#     response = requests.get(url, params=params)
#     data = response.json()

#     # Get abstract or related topics
#     if data.get("AbstractText"):
#         return data["AbstractText"]
#     elif data.get("RelatedTopics"):
#         return data["RelatedTopics"][0].get("Text", "No results found.")
#     return "No information found."

#--------------------Tool with Web Search API with Key--------------------#
async def web_search(query: str) -> str:
    """Search the web using Tavily API"""
    url = "https://api.tavily.com/search"
    headers = {"Authorization": f"Bearer {TAVILY_API_KEY}"}
    payload = {"query": query, "max_results": 3}
    response = requests.post(url, json=payload, headers=headers)
    data = response.json()

    if "results" in data and len(data["results"]) > 0:
        first_result = data["results"][0]
        return f"{first_result['title']}: {first_result['content']}\n{first_result['url']}"
    return "No results found."

#--------------------Agent--------------------#
agent = AssistantAgent(
    name="assistant",
    model_client=model_client,
    tools=[web_search],
    system_message="Use tools to solve tasks. If user asks about real-world info, use the web_search tool.",
    # system_message="Use tools to solve tasks.",
)

# ---------------- Final Call ---------------- #
async def run_agent(user_input: str):
    result = await agent.run(task=user_input)
    if result.messages:
        return result.messages[-1].content
    return "No response from agent."
