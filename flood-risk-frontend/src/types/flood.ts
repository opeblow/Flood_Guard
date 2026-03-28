export interface Location {
  latitude: number;
  longitude: number;
}

export interface WeatherData {
  latitude: number;
  longitude: number;
  temperature: number;
  humidity: number;
  rainfall: number;
  timestamp: string;
}

export type FloodRiskLevel = 'low' | 'medium' | 'high';

export interface FloodRiskPrediction {
  risk_level: FloodRiskLevel;
  risk_score: number;
  risk_percentage: number;
  location: Location;
  weather_data: WeatherData;
  model_version: string;
  prediction_timestamp: string;
  confidence: string;
  recommendations: string[];
}

export interface PredictionResponse {
  success: boolean;
  data?: FloodRiskPrediction;
  error?: string;
  timestamp: string;
}

export interface HealthCheck {
  status: string;
  version: string;
  model_loaded: boolean;
  timestamp: string;
}
