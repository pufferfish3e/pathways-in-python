"""Test Azure OpenAI setup"""
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

print("=" * 50)
print("Testing Azure OpenAI Setup")
print("=" * 50)

# Check env vars
endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
api_key = os.getenv('AZURE_OPENAI_API_KEY')
api_version = os.getenv('AZURE_OPENAI_API_VERSION')
deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT')

print(f"Endpoint: {endpoint}")
print(f"API Key: {'SET' if api_key else 'NOT SET'}")
print(f"API Version: {api_version}")
print(f"Deployment: {deployment}")
print()

# Try to initialize Azure OpenAI
try:
    from langchain_openai import AzureChatOpenAI
    
    llm = AzureChatOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version=api_version,
        deployment_name=deployment
        # Note: Not setting temperature - gpt-5-nano only supports default
    )
    
    print("✅ Azure OpenAI initialized successfully!")
    
    # Try a simple test
    from langchain_core.messages import HumanMessage
    print("\nTesting with a simple message...")
    response = llm.invoke([HumanMessage(content="Say 'Hello from Azure!'")])
    print(f"Response: {response.content}")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Run: pip install langchain-openai")
except Exception as e:
    print(f"❌ Error initializing Azure OpenAI: {e}")
    print(f"Error type: {type(e).__name__}")
