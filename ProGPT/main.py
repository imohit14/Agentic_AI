
from autogen_core.models import UserMessage
from autogen_ext.auth.azure import AzureTokenProvider
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
import os

#---------------- Load Environment ---------------- #

load_dotenv()
api_key = os.getenv('API_KEY')
azure_endpoint = os.getenv('AZURE_ENDPOINT')
azure_deployment = os.getenv('AZURE_DEPLOYMENT')
model = os.getenv('MODEL')
api_version = os.getenv('API_VERSION')
token_provider = AzureTokenProvider(
    DefaultAzureCredential(),
    "https://cognitiveservices.azure.com/.default",
)

#---------------- Brain with Trained Data only---------------- #
model_client = AzureOpenAIChatCompletionClient(
    azure_deployment=azure_deployment,
    model=model,
    api_version=api_version,
    azure_endpoint=azure_endpoint,
    api_key=api_key,     
)

# ---------------- Final Call ---------------- #

async def get_assistant_response(prompt):
    result = await model_client.create([UserMessage(content=prompt, source="user")])
    return result.content

