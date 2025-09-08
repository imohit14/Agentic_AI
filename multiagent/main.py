from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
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
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
EXCHANGE_API_KEY = os.getenv("EXCHANGE_API_KEY")

token_provider = AzureTokenProvider(
    DefaultAzureCredential(),
    "https://cognitiveservices.azure.com/.default",
)

print("API_KEY:", api_key)
print("weather_API_KEY:", WEATHER_API_KEY)

#---------------- Brain ---------------- #

model_client = AzureOpenAIChatCompletionClient(
    azure_deployment=azure_deployment,
    model=model,
    api_version=api_version,
    azure_endpoint=azure_endpoint,
    api_key=api_key,
)

# ---------------- Tools ---------------- #

async def get_weather(city: str) -> str:
    """Get current weather using WeatherAPI.com"""
    url = f"http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}&q={city}"
    response = requests.get(url).json()

    if "current" in response:
        temp = response["current"]["temp_c"]
        condition = response["current"]["condition"]["text"]
        feels_like = response["current"]["feelslike_c"]
        return f"Weather in {city}: {temp}°C, {condition} (feels like {feels_like}°C)"
    elif "error" in response:
        return f"Error: {response['error']['message']}"
    return "Weather data not available."


CURRENCY_MAP = {
    "usd": "USD", "dollar": "USD",
    "inr": "INR", "rupee": "INR",
    "eur": "EUR", "euro": "EUR",
    "gbp": "GBP", "pound": "GBP",
    "jpy": "JPY", "yen": "JPY",
    "aud": "AUD", "australian dollar": "AUD",
    "cad": "CAD", "canadian dollar": "CAD",
    "cny": "CNY", "yuan": "CNY"
}


async def get_exchange_rate(query: str) -> str:
    try:
        words = query.lower().split()
        found = [CURRENCY_MAP[w] for w in words if w in CURRENCY_MAP]

        if len(found) < 2:
            return "Please specify two currencies, e.g., 'USD to INR'."

        from_currency, to_currency = found[0], found[1]

        url = f"https://v6.exchangerate-api.com/v6/{EXCHANGE_API_KEY}/pair/{from_currency}/{to_currency}"
        response = requests.get(url).json()

        if response.get("result") == "success":
            rate = response["conversion_rate"]
            return f"1 {from_currency} = {rate} {to_currency} (real-time rate)"
        else:
            return f"Error: {response.get('error-type', 'Unknown error')}"

    except Exception as e:
        return f"Could not fetch exchange rate. Error: {str(e)}"


# ---------------- Agents ---------------- #
orchestrator_agent = AssistantAgent(
    name="orchestrator_agent",
    model_client=model_client,
    system_message="""
    You are an orchestrator. 
    Your job is to decide which agent should handle the user's request:
    - Use 'weather_agent' for weather-related queries.
    - Use 'currency_agent' for currency or money conversion queries.
    - Use 'greeting_agent' for casual greetings.
    If query doesn’t match, politely reply that you only handle weather or currency.
    Do NOT answer directly, only decide routing.
    """
)

greeting_agent = AssistantAgent(
    name="greeting_agent",
    model_client=model_client,
    system_message="You are a friendly assistant. Reply politely to greetings like hi, hello, hey, good morning, etc."
)


weather_agent = AssistantAgent(
    name="weather_agent",
    model_client=model_client,
    tools=[get_weather],
    system_message="You are a weather expert. Use get_weather to answer weather-related queries."
)

currency_agent = AssistantAgent(
    name="currency_agent",
    model_client=model_client,
    # tools=[currency_convert],
    tools=[get_exchange_rate],
    system_message="You are a currency expert. Use currency_convert to handle currency conversion queries."
)

# ---------------- Final Call ---------------- #
async def run_multi_agent(user_input: str):
    """
    Router: decide which agent should handle the input.
    """

    decision = await orchestrator_agent.run(task=user_input)

    # Extract orchestrator's response
    if not decision.messages:
        return "No response from orchestrator."
    decision_text = decision.messages[-1].content.lower()
    if "weather_agent" in decision_text:
        result = await weather_agent.run(task=user_input)
    elif "currency_agent" in decision_text:
        result = await currency_agent.run(task=user_input)
    elif "greeting_agent" in decision_text:
        result = await greeting_agent.run(task=user_input)
    else:
        return "I can only assist you with weather-related or currency-related questions."

    if result.messages:
        return result.messages[-1].content
    return "No response from agents."

