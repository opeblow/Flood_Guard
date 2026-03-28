import { useState, useCallback } from 'react';
import { apiService } from '@/services';
import type { Location, PredictionResponse, FloodRiskPrediction } from '@/types';

interface UsePredictionResult {
  prediction: FloodRiskPrediction | null;
  loading: boolean;
  error: string | null;
  getPrediction: (location: Location) => Promise<void>;
  clearPrediction: () => void;
}

export function usePrediction(): UsePredictionResult {
  const [prediction, setPrediction] = useState<FloodRiskPrediction | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const getPrediction = useCallback(async (location: Location): Promise<void> => {
    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const response: PredictionResponse = await apiService.getPrediction(location);
      
      if (response.success && response.data) {
        setPrediction(response.data);
      } else {
        setError(response.error || 'Failed to get prediction');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, []);

  const clearPrediction = useCallback(() => {
    setPrediction(null);
    setError(null);
  }, []);

  return {
    prediction,
    loading,
    error,
    getPrediction,
    clearPrediction,
  };
}
