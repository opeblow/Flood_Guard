# FloodGuard - Setup Instructions

## Quick Start

### Step 1: Train the ML Model

```bash
cd flood-risk-ml
pip install -r requirements.txt
python train.py
```

This will:
- Load and explore the flood dataset
- Perform automatic feature selection
- Train a PyTorch neural network
- Save the trained model to `models/`

### Step 2: Start the Backend

```bash
cd flood-risk-api
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### Step 3: Start the Frontend

```bash
cd flood-risk-frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Detailed Setup

### ML Module

#### Requirements
- Python 3.11+
- 8GB RAM minimum
- NVIDIA GPU (optional, for faster training)

#### Installation
```bash
cd flood-risk-ml
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

#### Training
```bash
python train.py
```

Output:
- Trained model: `models/best_model.pt`
- Scaler: `models/scaler.pkl`
- Features: `models/selected_features.pkl`
- Logs: `logs/`

### Backend API

#### Requirements
- Python 3.11+
- FastAPI
- PyTorch
- Trained model files

#### Installation
```bash
cd flood-risk-api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Running
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Copy Model Files
After training, copy model files to API directory:
```bash
cp flood-risk-ml/models/* flood-risk-api/models/
```

### Frontend

#### Requirements
- Node.js 18+
- npm or yarn

#### Installation
```bash
cd flood-risk-frontend
npm install
```

#### Development
```bash
npm run dev
```

#### Production Build
```bash
npm run build
npm run preview
```

## Docker Setup

### Using Docker Compose

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: ./flood-risk-api
    ports:
      - "8000:8000"
    volumes:
      - ./flood-risk-ml/models:/app/models
    environment:
      - MODEL_PATH=/app/models/best_model.pt

  frontend:
    build: ./flood-risk-frontend
    ports:
      - "3000:3000"
    depends_on:
      - api
```

```bash
docker-compose up --build
```

## Environment Configuration

### Backend (.env)
```
MODEL_PATH=models/best_model.pt
SCALER_PATH=models/scaler.pkl
FEATURES_PATH=models/selected_features.pkl
OPEN_METEO_BASE_URL=https://api.open-meteo.com/v1
LOG_LEVEL=INFO
DEBUG=false
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000/api/v1
```

## Verifying Installation

### Test API
```bash
curl "http://localhost:8000/api/v1/health"
```

### Test Prediction
```bash
curl "http://localhost:8000/api/v1/predict?latitude=40.7128&longitude=-74.0060"
```

Expected response:
```json
{
  "success": true,
  "data": {
    "risk_level": "low",
    "risk_score": 0.25,
    ...
  }
}
```

## Troubleshooting

### Model Not Loading
- Ensure model files exist in `flood-risk-api/models/`
- Check log files in `logs/` directory
- Verify Python path settings

### Weather API Errors
- Check internet connection
- Verify Open-Meteo API is accessible
- Check API rate limits

### Frontend Connection Issues
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify proxy configuration in vite.config.ts

## Production Deployment

### Backend
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Frontend
```bash
npm run build
# Deploy dist/ folder to nginx/apache
```

### Using PM2
```bash
pm2 start "uvicorn app.main:app" --name flood-api
pm2 start "npm run dev" --name flood-frontend
```
