# FloodGuard - AI-Powered Flood Risk Prediction System

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![React](https://img.shields.io/badge/React-18.2+-61dafb.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-5.2+-3178c6.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

A production-ready real-time flood risk prediction system that uses machine learning and live weather data to assess flood risk levels for any location worldwide.

![FloodGuard Logo](flood-risk-frontend/public/logo.svg)

## Features

- **Real-time Weather Integration** - Fetches live weather data from Open-Meteo API
- **ML-Powered Predictions** - PyTorch neural network trained on comprehensive flood datasets
- **Modern React UI** - Clean, responsive interface with risk visualization
- **Automatic Feature Selection** - Intelligent feature engineering using statistical methods
- **Three-tier Architecture** - Scalable ML, API, and frontend components
- **Comprehensive Logging** - Full observability with structured logging
- **Type Safety** - Complete type hints throughout the codebase

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           FLOODGUARD SYSTEM                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐ │
│  │   React UI      │     │   FastAPI Server  │     │   Open-Meteo    │ │
│  │   (Frontend)    │◄───►│   (Backend)      │◄───►│   Weather API   │ │
│  │   Port: 3000    │     │   Port: 8000     │     │   Real-time     │ │
│  └─────────────────┘     └──────────────────┘     └─────────────────┘ │
│           │                       │                                        │
│           │                       ▼                                        │
│           │              ┌──────────────────┐                            │
│           │              │   ML Model       │                            │
│           │              │   (PyTorch NN)   │                            │
│           │              │   predictions    │                            │
│           │              └──────────────────┘                            │
│           │                       │                                        │
│           │                       ▼                                        │
│           │              ┌──────────────────┐                            │
│           │              │   Preprocessor  │                            │
│           │              │   (Scaler/Features)│                          │
│           │              └──────────────────┘                            │
│           │                                                               │
│           ▼                                                               │
│  ┌─────────────────┐                                                      │
│  │   ML Pipeline   │                                                      │
│  │   (Training)    │                                                      │
│  └─────────────────┘                                                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
flood-risk/
├── flood-risk-ml/                    # Machine Learning Module
│   ├── configs/                      # Configuration files
│   │   ├── __init__.py
│   │   └── config.py                # Data, Model, Training configs
│   ├── data/                        # Dataset directory
│   │   └── flood_dataset_classification.csv
│   ├── models/                      # Trained model files
│   │   ├── best_model.pt           # PyTorch model checkpoint
│   │   ├── scaler.pkl              # Feature scaler
│   │   └── selected_features.pkl    # Selected features list
│   ├── src/                        # Source code
│   │   ├── __init__.py
│   │   ├── preprocessing.py        # EDA, Feature selection, Preprocessing
│   │   ├── model.py                # PyTorch neural network architecture
│   │   ├── training.py             # Training loop and evaluation
│   │   └── logger.py               # Logging setup
│   ├── logs/                       # Training logs and visualizations
│   ├── train.py                    # Main training script
│   └── requirements.txt            # ML dependencies
│
├── flood-risk-api/                  # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py           # API endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # Settings management
│   │   │   └── logging.py          # API logging setup
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── neural_network.py   # Model architecture (for inference)
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── flood.py           # Pydantic schemas
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── weather.py          # Open-Meteo API integration
│   │       └── prediction.py       # ML prediction service
│   ├── models/                     # Model files (symlinked or copied)
│   ├── requirements.txt            # API dependencies
│   └── .env                        # Environment variables
│
├── flood-risk-frontend/             # React Frontend
│   ├── public/
│   │   └── logo.svg               # Application logo
│   ├── src/
│   │   ├── components/
│   │   │   ├── index.ts
│   │   │   ├── LocationInput.tsx
│   │   │   └── RiskCard.tsx
│   │   ├── hooks/
│   │   │   ├── index.ts
│   │   │   └── usePrediction.ts
│   │   ├── pages/
│   │   │   ├── index.ts
│   │   │   └── HomePage.tsx
│   │   ├── services/
│   │   │   ├── index.ts
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   ├── index.ts
│   │   │   └── flood.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── docs/
│   └── architecture.png           # Architecture diagram
├── README.md
└── SETUP.md                       # Detailed setup instructions
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/` | Health check and API info |
| GET | `/api/v1/health` | Detailed health status with model load status |
| GET | `/api/v1/predict?latitude=&longitude=` | Get flood risk prediction |
| POST | `/api/v1/predict` | Get flood risk prediction (POST body) |

### Example Response

```json
{
  "success": true,
  "data": {
    "risk_level": "medium",
    "risk_score": 0.45,
    "risk_percentage": 45.0,
    "location": {
      "latitude": 40.7128,
      "longitude": -74.0060
    },
    "weather_data": {
      "temperature": 22.5,
      "humidity": 78.0,
      "rainfall": 5.2,
      "timestamp": "2026-03-28T10:30:00"
    },
    "confidence": "high",
    "recommendations": [
      "Monitor local weather updates",
      "Prepare emergency kit"
    ]
  }
}
```

## Risk Levels

| Level | Score Range | Color | Action |
|-------|-------------|-------|--------|
| **Low** | 0-33% | Green | Normal activities |
| **Medium** | 34-66% | Amber/Orange | Stay alert, monitor updates |
| **High** | 67-100% | Red | Take immediate action |

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn
- CUDA-capable GPU (optional, for training)

### 1. ML Training (One-time setup)

```bash
cd flood-risk-ml
pip install -r requirements.txt
python train.py
```

This will:
- Perform EDA and generate visualizations
- Select best features automatically
- Train the neural network with early stopping
- Save model to `models/` directory

### 2. Backend API

```bash
cd flood-risk-api
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Frontend

```bash
cd flood-risk-frontend
npm install
npm run dev
```

Frontend will be available at `http://localhost:3000`

### Using Docker

```bash
# Build and run all services
docker-compose up --build
```

## Configuration

### Environment Variables (Backend)

```env
MODEL_PATH=models/best_model.pt
SCALER_PATH=models/scaler.pkl
FEATURES_PATH=models/selected_features.pkl
OPEN_METEO_BASE_URL=https://api.open-meteo.com/v1
LOG_LEVEL=INFO
```

### Frontend

```env
VITE_API_URL=http://localhost:8000/api/v1
```

## Deployment & Model Integration
This project bridges **Geomatics Engineering** with **AI**.The API is decoupled from the ML training environment to ensure portability.
### Model Synchronization
Whenever the model is retrained in  the 'flood-risk-ml' module,use the provided sync script to update the API's brain:
'''bash
python sync_model.py

## Model Details

### Neural Network Architecture

```
FloodRiskClassifier(
  feature_extractor: Sequential(
    Linear(5, 64) -> BatchNorm1d -> ReLU -> Dropout(0.3)
    Linear(64, 32) -> BatchNorm1d -> ReLU -> Dropout(0.3)
    Linear(32, 16) -> BatchNorm1d -> ReLU -> Dropout(0.3)
  )
  classifier: Sequential(
    Linear(16, 1) -> Sigmoid
  )
)
```

### Selected Features

1. **Rainfall** - Precipitation amount (mm)
2. **Humidity** - Relative humidity (%)
3. **Elevation** - Geographic elevation (m)
4. **Slope** - Terrain slope angle
5. **Distance** - Distance to water bodies

### Training Configuration

- **Optimizer**: Adam (lr=0.001)
- **Loss**: Focal Loss (α=1.0, γ=2.0)
- **Batch Size**: 32
- **Early Stopping**: Patience=10 epochs
- **Scheduler**: ReduceLROnPlateau

## Testing

```bash
# Backend tests
cd flood-risk-api
pytest

# Frontend tests
cd flood-risk-frontend
npm test
```

## Performance

- API response time: < 500ms
- Weather fetch: ~200ms
- Model inference: < 10ms

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Open-Meteo](https://open-meteo.com/) for free weather API
- [PyTorch](https://pytorch.org/) for deep learning framework
- [FastAPI](https://fastapi.tiangolo.com/) for modern API framework
- [React](https://react.dev/) for UI library

---

**Built with safety in mind. Stay prepared, stay safe.**
