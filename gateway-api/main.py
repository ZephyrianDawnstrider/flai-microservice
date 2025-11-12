from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain.agents import AgentType, initialize_agent
from langchain.llms import Ollama
from langchain.tools import BaseTool
import httpx
import json
import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EXPENSE_SERVICE_URL = os.getenv("EXPENSE_SERVICE_URL", "http://localhost:8001")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://flai_user:flai_password@localhost:5432/flai_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    user_input = Column(Text)
    agent_response = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI()

llm = Ollama(base_url=OLLAMA_URL, model="llama3")
tools = []

class RecordExpenseTool(BaseTool):
    name = "RecordExpense"
    description = "Records a user expense. Input should be a JSON string with user_id, category, amount, description."

    def _run(self, query: str) -> str:
        try:
            data = json.loads(query)
            with httpx.Client() as client:
                response = client.post(f"{EXPENSE_SERVICE_URL}/record_expense", json=data)
                return response.text
        except Exception as e:
            return str(e)

    async def _arun(self, query: str) -> str:
        try:
            data = json.loads(query)
            async with httpx.AsyncClient() as client:
                response = await client.post(f"{EXPENSE_SERVICE_URL}/record_expense", json=data)
                return response.text
        except Exception as e:
            return str(e)

class BookTripTool(BaseTool):
    name = "BookTrip"
    description = "Books a trip for the user. Input should be a JSON string with user_id, destination, date."

    def _run(self, query: str) -> str:
        try:
            data = json.loads(query)
            with httpx.Client() as client:
                response = client.post(f"{EXPENSE_SERVICE_URL}/book_trip", json=data)
                return response.text
        except Exception as e:
            return str(e)

    async def _arun(self, query: str) -> str:
        try:
            data = json.loads(query)
            async with httpx.AsyncClient() as client:
                response = await client.post(f"{EXPENSE_SERVICE_URL}/book_trip", json=data)
                return response.text
        except Exception as e:
            return str(e)

tools = [RecordExpenseTool(), BookTripTool()]

agent = initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)

class ChatRequest(BaseModel):
    user_id: str
    message: str

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        response = await agent.arun(request.message)
        db = SessionLocal()
        chat_entry = ChatHistory(user_id=request.user_id, user_input=request.message, agent_response=response)
        db.add(chat_entry)
        db.commit()
        db.close()
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("startup")
async def startup_event():
    # Check connectivity to Ollama and Expense Service
    async with httpx.AsyncClient() as client:
        try:
            await client.get(f"{OLLAMA_URL}/api/tags")
            print("Ollama connected")
        except:
            print("Ollama not reachable")
        try:
            await client.get(f"{EXPENSE_SERVICE_URL}/analyze_expenses?user_id=test")
            print("Expense Service connected")
        except:
            print("Expense Service not reachable")
