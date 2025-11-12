# FLAI (Financial & Logistics AI Assistant) - Python Microservice Blueprint

This is a pure Python backend microservice architecture for FLAI, eliminating the Node.js layer for simplicity while maintaining a robust microservice structure using FastAPI and LangChain.

## Architecture Overview

- **Frontend**: React/TypeScript chat interface
- **Main API Gateway**: FastAPI with LangChain Agent orchestration
- **Expense & Tool Service**: FastAPI for CRUD operations on expenses
- **External LLM**: Ollama running Llama 3 locally
- **Data**: PostgreSQL for persistence

## Services

### 1. Main API Gateway (FastAPI & LangChain)
- Orchestrates all routing (/chat, /expenses)
- Manages chat history
- Runs the core LangChain Agent logic
- Uses async Ollama client for LLM inference

### 2. Expense & Tool Service (FastAPI)
- Handles all CRUD operations for user expenses
- Exposes APIs that serve as Tools for the LangChain Agent
- Database schema: expenses (id, user_id, category, amount, date, description)

### 3. Frontend (React)
- Simple chat interface to interact with the API Gateway

## Setup and Running

1. Ensure Docker and Docker Compose are installed.

2. Clone or navigate to the project directory.

3. Build and run the services:
   ```bash
   docker-compose up --build
   ```

4. The services will be available at:
   - Frontend: http://localhost:3000
   - API Gateway: http://localhost:8000
   - Expense Service: http://localhost:8001
   - Ollama: http://localhost:11434
   - PostgreSQL: localhost:5432

## Key Features

- **LangChain Agent**: Uses custom tools to record expenses and book trips
- **Async Operations**: Non-blocking agent execution
- **State Management**: Chat history persisted in PostgreSQL
- **Microservice Communication**: Services communicate via HTTP APIs
- **Local LLM**: Ollama provides offline LLM capabilities

## API Endpoints

### Main API Gateway
- `POST /api/chat`: Send a message to the AI assistant

### Expense Service
- `POST /record_expense`: Record a new expense
- `GET /analyze_expenses`: Get expense summary
- `POST /book_trip`: Mock trip booking

## Development Notes

- The LangChain Agent is initialized on startup for performance
- Tools are defined as Python classes with clear descriptions for the LLM
- Database schemas are auto-created using SQLAlchemy
- Connectivity checks are performed on startup

## Next Steps

- Implement proper authentication
- Add more sophisticated expense analysis
- Integrate real logistics APIs for trip booking
- Add unit tests and CI/CD pipeline
- Implement rate limiting and error handling
