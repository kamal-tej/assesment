# Data Pipeline Assessment

This project implements a three-service data pipeline using Docker, Flask, FastAPI, and PostgreSQL.

## Services

1.  **Flask Mock Server** (Port 5000): Serves customer data from a JSON file.
2.  **FastAPI Pipeline** (Port 8000): Ingests data from the Flask server into PostgreSQL and provides endpoints to query the data.
3.  **PostgreSQL** (Port 5432): Stores the ingested customer data.

## Getting Started

### Prerequisites

*   Docker and Docker Compose
*   Python 3.10+ (for local development)

### Running the Project

To start all services, run:

```bash
docker-compose up -d --build
```

### Testing

#### 1. Test Flask Mock Server

Retrieve a paginated list of customers:

```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
```

Retrieve a single customer:

```bash
curl "http://localhost:5000/api/customers/CUST001"
```

#### 2. Ingest Data via FastAPI

Trigger the ingestion process (Flask -> FastAPI -> PostgreSQL):

```bash
curl -X POST http://localhost:8000/api/ingest
```

#### 3. Query Data from FastAPI

Retrieve paginated results from the database:

```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
```

Retrieve a single customer from the database:

```bash
curl "http://localhost:8000/api/customers/CUST001"
```

## Project Structure

*   `mock-server/`: Flask application and mock data.
*   `pipeline-service/`: FastAPI application, database models, and ingestion logic using `dlt`.
*   `docker-compose.yml`: Orchestrates the three services.
