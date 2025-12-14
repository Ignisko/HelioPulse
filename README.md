# HelioPulse

**End-to-end data pipeline for synthetic solar-hinge telemetry**

HelioPulse demonstrates a complete data engineering pipeline: FastAPI simulator generates panel-orientation, light, voltage and temperature data. ETL worker ingests and cleans readings, stores them in PostgreSQL, and exposes analytics through a separate FastAPI service. Plotly dashboard visualizes trends and simple anomaly detection. Fully containerized with Docker for reproducible local development and demonstration of data-engineering fundamentals.

## 🎯 Project Overview

This project showcases:
- **FastAPI** web framework for REST APIs
- **ETL pipeline** with data cleaning and validation
- **PostgreSQL** database integration
- **Plotly** interactive data visualization
- **Docker** containerization
- **Python** OOP and data processing (pandas, numpy)
- **Bash** scripting for automation

## 🏗️ Architecture

```
┌─────────────┐      ┌──────┐      ┌──────────┐      ┌──────┐      ┌──────────┐
│  Simulator  │─────▶│ ETL  │─────▶│PostgreSQL│◀─────│  API │◀─────│ Dashboard│
│  (FastAPI)  │      │Worker│      │          │      │FastAPI│      │ (Plotly) │
└─────────────┘      └──────┘      └──────────┘      └──────┘      └──────────┘
   Port 8000                          Port 5432        Port 8001
```

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- Git

## 🚀 Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd HelioPulse
   ```

2. **Start all services**
   ```bash
   docker-compose up -d
   ```

3. **Check service status**
   ```bash
   docker-compose ps
   ```

4. **View logs**
   ```bash
   docker-compose logs -f
   ```

### Local Development

1. **Start PostgreSQL** (or use Docker)
   ```bash
   docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=heliopulse postgres:15-alpine
   ```

2. **Start Simulator**
   ```bash
   cd device-simulator
   pip install -r requirements.txt
   uvicorn app:app --reload --port 8000
   ```

3. **Start ETL Worker**
   ```bash
   cd etl
   pip install -r requirements.txt
   python etl.py
   ```

4. **Start API**
   ```bash
   cd api
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8001
   ```

5. **Open Dashboard**
   - Open `dashboard/dashboard.ipynb` in VS Code or Jupyter
   - Install dependencies: `pip install pandas plotly requests`
   - Run all cells

## 📁 Project Structure

```
HelioPulse/
├── device-simulator/     # FastAPI service generating telemetry
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── etl/                  # ETL worker (fetch, clean, store)
│   ├── etl.py
│   ├── Dockerfile
│   └── requirements.txt
├── api/                  # FastAPI analytics API
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── dashboard/            # Plotly dashboard
│   └── dashboard.ipynb
├── scripts/              # Bash automation scripts
│   ├── setup.sh
│   └── test.sh
├── docker-compose.yml    # Docker orchestration
└── README.md
```

## 🔌 API Endpoints

### Simulator (Port 8000)
- `GET /` - Root endpoint
- `GET /telemetry` - Get current telemetry data
- `GET /health` - Health check

### Analytics API (Port 8001)
- `GET /` - API information
- `GET /latest` - Get latest telemetry record
- `GET /history?hours=24&limit=1000` - Get telemetry history
- `GET /anomalies?hours=24` - Get detected anomalies
- `GET /health` - Health check

## 🧪 Testing

Run the test script:
```bash
bash scripts/test.sh
```

Or test manually:
```bash
# Test simulator
curl http://localhost:8000/telemetry

# Test API
curl http://localhost:8001/latest
curl http://localhost:8001/history?hours=1
curl http://localhost:8001/anomalies?hours=24
```

## 📊 Dashboard

The Plotly dashboard (`dashboard/dashboard.ipynb`) provides:
- Time series visualization of all metrics
- Anomaly detection highlights
- Summary statistics
- Interactive charts

## 🛠️ Technologies Used

- **Python 3.11** - Core language
- **FastAPI** - Web framework
- **PostgreSQL** - Relational database
- **pandas** - Data manipulation
- **numpy** - Numerical computing
- **Plotly** - Interactive visualization
- **Docker** - Containerization
- **Bash** - Automation scripts

## 📝 Environment Variables

### ETL Worker
- `SIMULATOR_URL` - Simulator endpoint (default: http://localhost:8000)
- `DB_HOST` - PostgreSQL host (default: localhost)
- `DB_PORT` - PostgreSQL port (default: 5432)
- `DB_NAME` - Database name (default: heliopulse)
- `DB_USER` - Database user (default: postgres)
- `DB_PASSWORD` - Database password (default: postgres)
- `ETL_INTERVAL` - Fetch interval in seconds (default: 5)

### API
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` - Database connection

## 🐳 Docker Services

- **postgres** - PostgreSQL database
- **simulator** - Telemetry generator
- **etl** - ETL worker
- **api** - Analytics API

## 📈 Features

- ✅ Real-time telemetry generation
- ✅ Data cleaning and validation
- ✅ Anomaly detection (statistical)
- ✅ RESTful API endpoints
- ✅ Interactive visualizations
- ✅ Docker containerization
- ✅ Health checks
- ✅ Error handling

## 🔧 Development

### Adding New Features

1. Make changes to relevant service
2. Rebuild Docker image: `docker-compose build <service>`
3. Restart service: `docker-compose restart <service>`

### Database Access

```bash
docker exec -it heliopulse-postgres psql -U postgres -d heliopulse
```

## 📄 License

MIT

## 👤 Author

Created as a portfolio project demonstrating data engineering skills.
