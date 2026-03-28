import axios, { AxiosInstance } from 'axios';
import type { Location, PredictionResponse, HealthCheck } from '@/types';

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: import.meta.env.VITE_API_URL || '/api/v1',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        console.error('API Error:', error);
        return Promise.reject(error);
      }
    );
  }

  async checkHealth(): Promise<HealthCheck> {
    const response = await this.client.get<HealthCheck>('/health');
    return response.data;
  }

  async getPrediction(location: Location): Promise<PredictionResponse> {
    const params = new URLSearchParams({
      latitude: location.latitude.toString(),
      longitude: location.longitude.toString(),
    });
    
    const response = await this.client.get<PredictionResponse>(`/predict?${params}`);
    return response.data;
  }

  async getPredictionPost(location: Location): Promise<PredictionResponse> {
    const response = await this.client.post<PredictionResponse>('/predict', location);
    return response.data;
  }
}

export const apiService = new ApiService();
