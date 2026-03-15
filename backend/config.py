# backend/config.py

import os

# NOTE: load_dotenv() is handled by the entry point (app.py or test script)

def get_env_variable(var_name: str, required: bool = True) -> str:
    """
    Retrieves an environment variable, ensures it exists if required.
    """
    value = os.getenv(var_name)
    if required and not value:
        raise RuntimeError(f"Missing required environment variable: {var_name}")
    return value

# ---------------------------------------------------------
# Dynamic Path Resolution
# ---------------------------------------------------------
# 1. Determine the Project Root (Assuming config.py is in graduate_project/backend/)
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

# 2. Fix Google Credentials Path
# If the .env contains a relative path like "credentials/service_account.json",
# we convert it to an absolute path: "C:/.../graduate_project/credentials/..."
creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
if creds_path:
    if not os.path.isabs(creds_path):
        # Join Project Root with the relative path
        abs_path = os.path.join(PROJECT_ROOT, creds_path)
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = abs_path
    
    # 3. Verify it exists (Debugging aid)
    final_path = os.environ["GOOGLE_APPLICATION_CREDENTIALS"]
    if not os.path.exists(final_path):
        # We don't raise error here, we let Google Auth raise it, but we print a hint.
        print(f"⚠️ Config Warning: Credentials file not found at calculated path: {final_path}")

# ---------------------------------------------------------
# Load Variables
# ---------------------------------------------------------
PROJECT_ID = get_env_variable("PROJECT_ID")
REGION = get_env_variable("REGION")
BQ_DATASET = get_env_variable("BQ_DATASET")