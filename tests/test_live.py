import sys
import os
from dotenv import load_dotenv
import time

# 1. Load environment variables immediately
# This searches for a .env file in the current or parent directories
load_dotenv()

# 2. Setup path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# 3. Import backend modules (now that env vars are loaded)
from backend.chatbot import chat
from backend.config import PROJECT_ID

print(f"🚀 Starting Test Suite for Project: {PROJECT_ID}")
print("-" * 50)

def run_test(test_name, user_query):
    print(f"\n🧪 TEST: {test_name}")
    print(f"👤 User: {user_query}")
    
    try:
        response = chat(user_message=user_query, chat_history=[])
        print(f"🤖 Bot: {response}")
        print("✅ Status: PASS")
    except Exception as e:
        print(f"❌ Status: FAIL - {e}")

# ---------------------------------------------------------
# Test Cases
# ---------------------------------------------------------

# 1. Basic Greeting (No Tools)
run_test("Greeting", "Hello, who are you?")
time.sleep(3)

# 2. Schema Awareness (Tool: list_tables)
run_test("List Tables", "What tables are in the database?")
time.sleep(3)

# 3. Simple Query (Tool: execute_sql_query)
run_test("Simple Query", "List all countries and their currencies.")

# 4. Complex JOIN (Museums in Paris)
run_test("Complex JOIN", "What museums are in Paris? Please show their ratings.")

# 5. Aggregation
run_test("Aggregation", "What is the average rating of attractions in Rome?")

print("\n" + "-" * 50)
print("🏁 Test Suite Completed")

"""🚀 Starting Test Suite for Project: aichatbot-486218
--------------------------------------------------

🧪 TEST: Greeting
👤 User: Hello, who are you?
C:\Users\Andrey_Daragenski\AppData\Local\Programs\Python\Python312\Lib\site-packages\vertexai\generative_models\_generative_models.py:433: UserWarning: This feature is deprecated as of June 24, 2025 and will be removed on June 24, 2026. For details, see https://cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk.
  warning_logs.show_deprecation_warning()
🤖 Bot: Hello! I am a Tourist Attractions Information Assistant. I can provide information about tourist attractions, cities, countries, categories, and ticket prices, all sourced from a BigQuery database. How can I help you today?
✅ Status: PASS

🧪 TEST: List Tables
👤 User: What tables are in the database?
C:\Users\Andrey_Daragenski\AppData\Local\Programs\Python\Python312\Lib\site-packages\vertexai\generative_models\_generative_models.py:433: UserWarning: This feature is deprecated as of June 24, 2025 and will be removed on June 24, 2026. For details, see https://cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk.
  warning_logs.show_deprecation_warning()
🤖 Model requests tool: list_tables
🤖 Bot: The tables in the database are: attraction, attraction_category, category, city, country, and ticket_price.
✅ Status: PASS

🧪 TEST: Simple Query
👤 User: List all countries and their currencies.
C:\Users\Andrey_Daragenski\AppData\Local\Programs\Python\Python312\Lib\site-packages\vertexai\generative_models\_generative_models.py:433: UserWarning: This feature is deprecated as of June 24, 2025 and will be removed on June 24, 2026. For details, see https://cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk.
  warning_logs.show_deprecation_warning()
🤖 Model requests tool: execute_sql_query
🤖 Bot: Here are the countries and their currencies:
* France (EUR)
* Germany (EUR)
* Spain (EUR)
* Italy (EUR)
✅ Status: PASS

🧪 TEST: Complex JOIN
👤 User: What museums are in Paris? Please show their ratings.
C:\Users\Andrey_Daragenski\AppData\Local\Programs\Python\Python312\Lib\site-packages\vertexai\generative_models\_generative_models.py:433: UserWarning: This feature is deprecated as of June 24, 2025 and will be removed on June 24, 2026. For details, see https://cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk.
  warning_logs.show_deprecation_warning()
🤖 Model requests tool: execute_sql_query
🤖 Bot: The Louvre Museum is in Paris and has a rating of 4.8.
✅ Status: PASS

🧪 TEST: Aggregation
👤 User: What is the average rating of attractions in Rome?
C:\Users\Andrey_Daragenski\AppData\Local\Programs\Python\Python312\Lib\site-packages\vertexai\generative_models\_generative_models.py:433: UserWarning: This feature is deprecated as of June 24, 2025 and will be removed on June 24, 2026. For details, see https://cloud.google.com/vertex-ai/generative-ai/docs/deprecations/genai-vertexai-sdk.
  warning_logs.show_deprecation_warning()
🤖 Model requests tool: execute_sql_query
🤖 Bot: The average rating of attractions in Rome is 4.7.
✅ Status: PASS

--------------------------------------------------
🏁 Test Suite Completed"""
