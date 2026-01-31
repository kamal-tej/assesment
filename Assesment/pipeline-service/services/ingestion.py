from datetime import datetime
import dlt
import requests
import os

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://mock-server:5000/api/customers")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@postgres:5432/customer_db")

@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
def fetch_customers():
    # Trigger full sync by using write_disposition replace if needed, 
    # but here we just want it to create the table if missing.
    # dlt should do this automatically.
    page = 1
    limit = 10
    while True:
        response = requests.get(f"{MOCK_SERVER_URL}?page={page}&limit={limit}")
        response.raise_for_status()
        data = response.json()
        customers = data.get("data", [])
        
        if not customers:
            break
            
        for c in customers:
            if "date_of_birth" in c and c["date_of_birth"] and isinstance(c["date_of_birth"], str):
                c["date_of_birth"] = datetime.strptime(c["date_of_birth"], "%Y-%m-%d").date()
            if "created_at" in c and c["created_at"] and isinstance(c["created_at"], str):
                # Handle "2023-01-10T10:00:00Z"
                c["created_at"] = datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
            
            # Print for debugging
            print(f"DEBUG: customer_id={c['customer_id']} dob={c['date_of_birth']} type_dob={type(c['date_of_birth'])} created_at={c['created_at']} type_ca={type(c['created_at'])}", flush=True)
        
        yield customers
        
        if len(customers) < limit:
            break
        page += 1

def run_ingestion():
    pipeline = dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination="postgres",
        dataset_name="public",
        credentials=DATABASE_URL
    )
    
    # Force full load if it's the first time or if we want to ensure table creation
    load_info = pipeline.run(fetch_customers(), table_name="customers", write_disposition="replace")
    return load_info
