import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.abspath('.'))

try:
    # Try to import the chatbot_agent module
    from langchain_service.services.chatbot_agent import CryptoChatbotAgent
    print("✅ Successfully imported CryptoChatbotAgent")
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Other error: {e}")