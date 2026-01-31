from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db, engine, Base
from models.customer import Customer
from services.ingestion import run_ingestion
import uvicorn

# Create tables
# Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/api/ingest")
async def ingest_data(db: Session = Depends(get_db)):
    try:
        run_ingestion()
        # Count records in DB after ingestion
        # We use a raw query if the table might not be in SQLAlchemy's knowledge yet or if columns differ
        result = db.execute(text("SELECT count(*) FROM customers"))
        count = result.scalar()
        return {"status": "success", "records_processed": count}
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customers")
async def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * limit
    total = db.query(Customer).count()
    customers = db.query(Customer).offset(offset).limit(limit).all()
    
    return {
        "data": customers,
        "total": total,
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/{id}")
async def get_customer(id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
