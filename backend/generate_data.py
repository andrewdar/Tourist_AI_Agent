import sys
import os
import json
import uuid
from datetime import datetime
from dotenv import load_dotenv # <--- ADDED THIS

# ---------------------------------------------------------
# 1. Load Environment Variables FIRST
# ---------------------------------------------------------
# Calculate Project Root (Assuming this script is in /backend/)
# We go up one level from 'backend' to the root folder
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Load .env explicitly from the root
env_path = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(env_path)

# ---------------------------------------------------------
# 2. Setup Path for Backend Imports
# ---------------------------------------------------------
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# ---------------------------------------------------------
# 3. Import Dependencies (After Env is loaded)
# ---------------------------------------------------------
import pandas as pd
from google.cloud import bigquery
import vertexai
from vertexai.generative_models import GenerativeModel

# Now safe to import from config because .env is loaded
from backend.config import PROJECT_ID, REGION, BQ_DATASET

# ---------------------------------------------------------
# Initialization
# ---------------------------------------------------------
print(f"🔧 Configuring for Project: {PROJECT_ID}, Dataset: {BQ_DATASET}")

try:
    bq_client = bigquery.Client(project=PROJECT_ID)
    vertexai.init(project=PROJECT_ID, location=REGION)
except Exception as e:
    print(f"❌ Client Init Failed. Check credentials. Error: {e}")
    sys.exit(1)

model = GenerativeModel("gemini-2.5-flash") 

def fetch_existing_attractions():
    """
    Fetches attraction IDs, names, and their cities to enrich.
    """
    query = f"""
        SELECT 
            t1.attraction_id, 
            t1.attraction_name, 
            t2.city_name
        FROM `{PROJECT_ID}.{BQ_DATASET}.attraction` t1
        JOIN `{PROJECT_ID}.{BQ_DATASET}.city` t2 
        ON t1.city_id = t2.city_id
    """
    try:
        return bq_client.query(query).to_dataframe()
    except Exception as e:
        print(f"❌ Error fetching attractions: {e}")
        # Helpful hint for common error
        if "404" in str(e):
            print(f"Check if table `{PROJECT_ID}.{BQ_DATASET}.attraction` actually exists.")
        sys.exit(1)

def generate_synthetic_content(attraction_name, city_name):
    """
    Prompts Gemini to create rich text data for an attraction.
    """
    prompt = f"""
    You are a travel data generator. 
    Generate synthetic data for the tourist attraction: "{attraction_name}" located in "{city_name}".
    
    Return ONLY a raw JSON object (no markdown, no backticks) with the following keys:
    1. "detailed_description": A 3-sentence factual description of the place, its history, and significance.
    2. "vibe_tags": A list of 3-5 adjectives describing the atmosphere (e.g., "romantic", "bustling", "educational", "gothic").
    3. "user_reviews": A list of 3 distinct user reviews (1-2 sentences each). 
       - Review 1: Focus on family experience.
       - Review 2: Focus on value/price.
       - Review 3: Focus on atmosphere/vibes.
    """
    
    try:
        response = model.generate_content(prompt)
        raw_text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(raw_text)
    except Exception as e:
        print(f"⚠️ Error generating for {attraction_name}: {e}")
        return None

def main():
    print("🚀 Starting Data Enrichment Pipeline...")
    
    # 1. Get List of Attractions
    df_attractions = fetch_existing_attractions()
    
    if df_attractions.empty:
        print("❌ No attractions found. Please check database.")
        return

    print(f"Found {len(df_attractions)} attractions to enrich.")
    
    new_rows = []

    # 2. Loop and Generate
    for index, row in df_attractions.iterrows():
        att_id = row['attraction_id']
        att_name = row['attraction_name']
        city_name = row['city_name']
        
        print(f"✨ Generating data for: {att_name} ({city_name})...")
        
        content = generate_synthetic_content(att_name, city_name)
        
        if content:
            new_rows.append({
                "review_id": str(uuid.uuid4()),
                "attraction_id": int(att_id),
                "attraction_name": att_name,
                "detailed_description": content.get("detailed_description"),
                "vibe_tags": content.get("vibe_tags"),
                "user_reviews": content.get("user_reviews"),
                "generated_at": datetime.now()
            })

    # 3. Upload to BigQuery using Pandas
    if new_rows:
        df_upload = pd.DataFrame(new_rows)
        table_id = f"{PROJECT_ID}.{BQ_DATASET}.attraction_reviews"
        
        job_config = bigquery.LoadJobConfig(
            schema=[
                bigquery.SchemaField("review_id", "STRING"),
                bigquery.SchemaField("attraction_id", "INTEGER"),
                bigquery.SchemaField("attraction_name", "STRING"),
                bigquery.SchemaField("detailed_description", "STRING"),
                bigquery.SchemaField("vibe_tags", "STRING", mode="REPEATED"),
                bigquery.SchemaField("user_reviews", "STRING", mode="REPEATED"),
                bigquery.SchemaField("generated_at", "TIMESTAMP"),
            ],
            write_disposition="WRITE_APPEND"
        )
        
        try:
            job = bq_client.load_table_from_dataframe(df_upload, table_id, job_config=job_config)
            job.result()
            print(f"✅ Successfully loaded {len(df_upload)} rows into {table_id}")
        except Exception as e:
            print(f"❌ Upload failed: {e}")
    else:
        print("❌ No data generated.")

if __name__ == "__main__":
    main()