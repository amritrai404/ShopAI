ShopMate — Your AI Business Partner

Local-first AI business intelligence for small shops.
No paid LLM API keys required.

Tech Stack
Backend: FastAPI, Python
Database: PostgreSQL
ML: scikit-learn
Local AI: Ollama
Vector Search: FAISS
Frontend: React, TypeScript, Vite
Migrations: Alembic
Deployment: Docker, Nginx
Quick Start
1. Clone the Repository
bash
git clone <your-repository-url>
cd ShopAI

2. Configure Environment
bash
cp .env.example .env


Update the .env file with your database and application settings.

3. Setup Backend
bash
cd backend

python -m venv .venv


Activate the virtual environment.

Windows PowerShell:

powershell
.venv\Scripts\Activate.ps1


Linux / macOS:

bash
source .venv/bin/activate


Install dependencies:

bash
pip install -r requirements.txt


Start the backend:

bash
uvicorn app.main:app --reload


Backend API: http://localhost:8000

Swagger documentation: http://localhost:8000/docs

4. Setup Frontend

Open another terminal:

bash
cd frontend
npm install
npm run dev


Frontend: http://localhost:5173

5. Docker Setup (Optional)

From the project root, run:

bash
cd infra
docker compose up --build


Make sure the Docker Compose filename matches the actual file in the infra directory.

Features
1. CSV Upload & Data Cleaning
Upload sales, products, and business data through CSV files.
Flexible CSV headers.
Supports multiple column naming conventions.
Automatic duplicate detection.
Row-level validation and error reporting.
Automatic product ID generation when only product names are provided.
Upload statistics, including successful, failed, and duplicate rows.
2. Business Analytics
Revenue analysis.
Profit analysis.
Top-selling products.
Low-stock product identification.
Monthly sales trends.
Business performance insights.
3. Machine Learning Forecasting
Sales forecasting using machine learning.
Recursive sales prediction.
Configurable forecast periods.
Future sales trend estimation.
4. AI Business Chat
Local AI-powered business assistant.
Ollama integration.
No paid LLM API key required for local AI mode.
Ask questions about business performance.
Get AI-assisted business insights.
5. RAG (Retrieval-Augmented Generation)
PDF document upload.
Text extraction and processing.
Document chunking.
Semantic embeddings.
FAISS vector indexing.
Semantic document search.
Retrieve relevant information from uploaded documents.
6. Full-Stack Dashboard
React + TypeScript frontend.
Business analytics dashboard.
CSV upload interface.
Sales forecasting interface.
AI chat interface.
Document management interface.
Project Status
Core Development — Completed
Repository and folder structure.
CSV upload and data cleaning.
Flexible CSV header mapping.
Duplicate detection and row-level error reporting.
PostgreSQL database schema.
Alembic database migrations.
Business analytics engine.
Machine learning forecasting.
Local AI chat integration.
RAG pipeline.
PDF upload and semantic search.
React + TypeScript frontend.
Dashboard and application pages.
Docker Compose configuration.
Remaining Work
GitHub Actions CI/CD pipeline.
AWS deployment.
Production deployment and testing.
Project Structure
text
ShopAI/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── data.py
│   │   │   ├── analytics.py
│   │   │   ├── forecast.py
│   │   │   ├── chat.py
│   │   │   └── documents.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   │
│   │   ├── db/
│   │   │   ├── session.py
│   │   │   └── base.py
│   │   │
│   │   ├── ml/
│   │   │   └── forecasting models
│   │   │
│   │   ├── models/
│   │   │   └── SQLAlchemy models
│   │   │
│   │   ├── rag/
│   │   │   ├── PDF extraction
│   │   │   ├── chunking
│   │   │   ├── embeddings
│   │   │   ├── indexing
│   │   │   └── retrieval
│   │   │
│   │   └── schemas/
│   │       └── Pydantic schemas
│   │
│   ├── alembic/
│   │   └── Database migrations
│   │
│   ├── scripts/
│   │   └── CSV import and cleanup scripts
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard
│   │   │   ├── Upload
│   │   │   ├── Forecast
│   │   │   ├── Chat
│   │   │   └── Documents
│   │   │
│   │   ├── services/
│   │   │   └── API client
│   │   │
│   │   └── types/
│   │       └── TypeScript types
│   │
│   └── package.json
│
├── data/
│   └── samples/
│       ├── products.csv
│       ├── sales.csv
│       └── expenses.csv
│
├── infra/
│   ├── Docker Compose configuration
│   ├── Dockerfile
│   └── nginx configuration
│
├── docs/
│   └── Deployment documentation
│
├── .env.example
├── .gitignore
└── README.md

CSV Upload Format

ShopMate supports flexible CSV column names.

Accepted Headers
Field	Accepted Column Names
Sale / Invoice ID	sale_id, order_id, invoice_no
Date	date, order_date, sale_date
Product ID	product_id, product, product_name, sku, item_code
Quantity	quantity, qty
Unit Price	selling_price, unit_price
Cost	cost_price, unit_cost
Discount	discount
Customer	customer_id
Category	category, region
Duplicate Detection

ShopMate checks duplicate records using the following combination:

text
(sale_id, product_id)


If the same combination is uploaded again, the duplicate record is skipped.

The upload response includes:

rows_duplicate
Successful row count.
Failed row count.
Row-level validation errors.
Automatic Product ID Generation

If the CSV contains only a product name instead of a product ID, ShopMate generates an ID using the following format:

text
P-{hash}


The generated ID remains consistent for the same product name, helping duplicate detection work across repeated uploads.

API Endpoints

ShopMate provides REST APIs through FastAPI.

Method	Endpoint	Description
GET	/health	Application health check
POST	/data/upload	Upload and process CSV data
GET	/analytics/revenue?start=...&end=...	Revenue summary
GET	/analytics/profit?start=...&end=...	Profit summary
GET	/analytics/top-products?limit=5	Top-selling products
GET	/analytics/low-stock?threshold=50	Low-stock products
GET	/analytics/monthly-trend?start=...&end=...	Monthly sales trends
GET	/forecast?days=7	Sales forecasting
POST	/chat	AI business chat
POST	/documents/upload	Upload PDF documents
GET	/documents	List uploaded documents
POST	/documents/search	Semantic document search
DELETE	/documents/{id}	Delete a document
API Documentation

FastAPI automatically generates interactive API documentation.

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc
Docker

Docker Compose can be used to run the application services together.

From the infrastructure directory:

bash
cd infra
docker compose up --build


To run services in the background:

bash
docker compose up --build -d


To check running containers:

bash
docker compose ps


To view logs:

bash
docker compose logs -f


To stop services:

bash
docker compose down

Future Improvements
GitHub Actions automated testing and CI/CD.
AWS cloud deployment.
Production-grade monitoring and logging.
Improved forecasting models.
Advanced business intelligence.
More local AI model support.
Multi-store business support.
Role-based authentication and authorization.
License

MIT License

ShopMate — Your AI Business Partner

Built to help small businesses understand their data, forecast sales, and make smarter business decisions using AI.