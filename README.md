# ShopMate - Your AI Business Partner

Local-first AI business intelligence for small shops.
No paid LLM API keys required.

## Tech Stack
- Backend: FastAPI, Python
- Database: PostgreSQL
- ML: scikit-learn
- Local AI: Ollama
- Vector Search: FAISS
- Frontend: React, TypeScript, Vite
- Migrations: Alembic
- Deployment: Docker, Nginx

## Quick Start

### 1. Clone the Repository
    git clone <your-repository-url>
    cd ShopAI

### 2. Configure Environment
    cp .env.example .env
Update .env with your database and application settings.

### 3. Setup Backend
    cd backend
    python -m venv .venv

Windows:
    .venv\Scripts\Activate.ps1

Linux/Mac:
    source .venv/bin/activate

    pip install -r requirements.txt
    uvicorn app.main:app --reload

Backend: http://localhost:8000
Swagger: http://localhost:8000/docs

### 4. Setup Frontend
    cd frontend
    npm install
    npm run dev

Frontend: http://localhost:5173

### 5. Docker Setup (Optional)
    cd infra
    docker compose up --build

## Features

### 1. CSV Upload & Data Cleaning
- Flexible CSV headers (multiple naming conventions)
- Automatic duplicate detection
- Row-level validation and error reporting
- Automatic product ID generation (P-{hash}) when only product names provided
- Upload statistics: rows_total, rows_inserted, rows_skipped, rows_duplicate

### 2. Business Analytics
- Revenue analysis
- Profit analysis
- Top-selling products
- Low-stock products
- Monthly sales trends

### 3. Machine Learning Forecasting
- Sales forecasting using ML
- Recursive sales prediction
- Configurable forecast periods

### 4. AI Business Chat
- Local AI-powered business assistant (Ollama)
- No paid LLM API key required

### 5. RAG (Retrieval-Augmented Generation)
- PDF document upload
- Text extraction and chunking
- Semantic embeddings
- FAISS vector indexing
- Semantic document search

### 6. Full-Stack Dashboard
- React + TypeScript frontend
- Analytics, Upload, Forecast, Chat, Documents pages

## Project Status

### Completed
- [x] Repository and folder structure
- [x] CSV upload and data cleaning
- [x] PostgreSQL schema + Alembic
- [x] Business analytics engine
- [x] ML forecasting
- [x] Local AI chat
- [x] RAG pipeline
- [x] Full-stack UI
- [x] Docker compose

### Remaining
- [ ] GitHub Actions CI/CD pipeline
- [ ] AWS deployment

## Project Structure

    ShopAI/
      backend/          FastAPI app
        app/api/        data, analytics, forecast, chat, documents
        app/core/       config, logging
        app/db/         session, base
        app/ml/         forecasting models
        app/models/     SQLAlchemy models
        app/rag/        PDF extract, chunk, embed, index, retrieve
        app/schemas/    Pydantic schemas
        alembic/        DB migrations
        scripts/        CSV import and cleanup
      frontend/         React + TypeScript + Vite
        src/pages/      Dashboard, Upload, Forecast, Chat, Documents
        src/services/   API client
        src/types/      TypeScript types
      data/samples/     products.csv, sales.csv, expenses.csv
      infra/            Docker Compose, Dockerfile, nginx config
      docs/             Deployment docs

## CSV Upload Format

### Accepted Headers

| Field | Accepted Column Names |
|---|---|
| Sale / Invoice ID | sale_id, order_id, invoice_no |
| Date | date, order_date, sale_date |
| Product ID | product_id, product, product_name, sku, item_code |
| Quantity | quantity, qty |
| Unit Price | selling_price, unit_price |
| Cost | cost_price, unit_cost |
| Discount | discount |
| Customer | customer_id |
| Category | category, region |

### Duplicate Detection
ShopMate checks duplicates using (sale_id, product_id). If the same combination is uploaded again, the duplicate is skipped.

Upload response includes rows_total, rows_inserted, rows_skipped, rows_duplicate, and row-level errors.

### Automatic Product ID Generation
If CSV has only a product name (no ID), ShopMate generates P-{hash}. The ID stays consistent for the same product name, so dedup works across re-uploads.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /data/upload | Upload and process CSV |
| GET | /analytics/revenue?start=...&end=... | Revenue summary |
| GET | /analytics/profit?start=...&end=... | Profit summary |
| GET | /analytics/top-products?limit=5 | Top-selling products |
| GET | /analytics/low-stock?threshold=50 | Low-stock products |
| GET | /analytics/monthly-trend?start=...&end=... | Monthly trends |
| GET | /forecast?days=7 | Sales forecasting |
| POST | /chat | AI business chat |
| POST | /documents/upload | Upload PDF |
| GET | /documents | List documents |
| POST | /documents/search | Semantic search |
| DELETE | /documents/{id} | Delete document |

Swagger: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

## Docker

    cd infra
    docker compose up --build

Background:
    docker compose up --build -d

Check status:
    docker compose ps

Logs :
    docker compose logs -f

Stop:
    docker compose down

## Future Improvements
- GitHub Actions automated testing and CI/CD
- AWS cloud deployment
- Production-grade monitoring and logging
- Improved forecasting models
- Multi-store business support
- Role-based authentication

## License

MIT License