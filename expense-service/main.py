from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://flai_user:flai_password@localhost:5432/flai_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    category = Column(String)
    amount = Column(Float)
    date = Column(DateTime, default=datetime.utcnow)
    description = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI()

class ExpenseModel(BaseModel):
    user_id: str
    category: str
    amount: float
    description: str

class BookingRequestModel(BaseModel):
    user_id: str
    destination: str
    date: str

@app.post("/record_expense")
def record_expense(expense: ExpenseModel):
    db = SessionLocal()
    try:
        db_expense = Expense(**expense.dict())
        db.add(db_expense)
        db.commit()
        db.refresh(db_expense)
        return {"message": "Expense recorded", "id": db_expense.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.get("/analyze_expenses")
def analyze_expenses(user_id: str):
    db = SessionLocal()
    try:
        expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
        total = sum(e.amount for e in expenses)
        categories = {}
        for e in expenses:
            categories[e.category] = categories.get(e.category, 0) + e.amount
        return {"total": total, "categories": categories}
    finally:
        db.close()

@app.post("/book_trip")
def book_trip(booking: BookingRequestModel):
    # Mock logic for booking
    return {"message": f"Trip to {booking.destination} booked for {booking.date}"}
