import React, { useState } from 'react';
import { Waves, Info, Clock, Activity } from 'lucide-react';
import { LocationInput, RiskCard, Recommendations, WeatherDetails } from '@/components';
import { usePrediction } from '@/hooks';
import type { Location } from '@/types';

export const HomePage: React.FC = () => {
  const [latitude, setLatitude] = useState<string>('');
  const [longitude, setLongitude] = useState<string>('');
  const { prediction, loading, error, getPrediction, clearPrediction } = usePrediction();

  const handleSubmit = async () => {
    const location: Location = {
      latitude: parseFloat(latitude),
      longitude: parseFloat(longitude),
    };
    await getPrediction(location);
  };

  const handleGetCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLatitude(position.coords.latitude.toFixed(6));
          setLongitude(position.coords.longitude.toFixed(6));
        },
        (err) => {
          console.error('Geolocation error:', err);
        }
      );
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      <header className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-blue-600 to-blue-700 rounded-xl shadow-lg shadow-blue-500/25">
                <Waves className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                  FloodGuard
                </h1>
                <p className="text-xs text-gray-500">AI-Powered Flood Risk Prediction</p>
              </div>
            </div>
            <div className="flex items-center gap-4 text-sm text-gray-600">
              <div className="flex items-center gap-1">
                <Activity className="w-4 h-4 text-green-500" />
                <span>System Active</span>
              </div>
              <div className="flex items-center gap-1">
                <Clock className="w-4 h-4" />
                <span>{new Date().toLocaleDateString()}</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          <div className="lg:col-span-1">
            <div className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100">
              <LocationInput
                latitude={latitude}
                longitude={longitude}
                onLatitudeChange={setLatitude}
                onLongitudeChange={setLongitude}
                onSubmit={handleSubmit}
                loading={loading}
              />
              
              <button
                onClick={handleGetCurrentLocation}
                className="w-full mt-4 py-2 px-4 bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium rounded-xl transition-all flex items-center justify-center gap-2"
              >
                <Info className="w-4 h-4" />
                Use My Current Location
              </button>
            </div>

            {error && (
              <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-xl">
                <p className="text-red-600 text-sm">{error}</p>
              </div>
            )}
          </div>

          <div className="lg:col-span-2 space-y-6">
            {loading && (
              <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100 text-center">
                <div className="animate-pulse">
                  <Waves className="w-16 h-16 mx-auto text-blue-500 mb-4" />
                  <p className="text-gray-600">Analyzing weather data and risk factors...</p>
                </div>
              </div>
            )}

            {prediction && (
              <>
                <RiskCard prediction={prediction} />
                
                <div className="grid md:grid-cols-2 gap-6">
                  <Recommendations 
                    recommendations={prediction.recommendations} 
                    riskLevel={prediction.risk_level}
                  />
                  <WeatherDetails 
                    weather={prediction.weather_data} 
                    location={prediction.location}
                  />
                </div>
              </>
            )}

            {!loading && !prediction && !error && (
              <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100 text-center">
                <div className="max-w-md mx-auto">
                  <div className="w-20 h-20 mx-auto mb-6 bg-blue-100 rounded-full flex items-center justify-center">
                    <Waves className="w-10 h-10 text-blue-600" />
                  </div>
                  <h2 className="text-2xl font-bold text-gray-800 mb-2">
                    Real-time Flood Risk Assessment
                  </h2>
                  <p className="text-gray-600 mb-6">
                    Enter your location coordinates to get an instant AI-powered flood risk prediction based on current weather conditions.
                  </p>
                  <div className="flex flex-wrap justify-center gap-3">
                    <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                      Real-time Weather
                    </span>
                    <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                      ML-Powered
                    </span>
                    <span className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm">
                      Instant Results
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>

      <footer className="bg-white/80 backdrop-blur-md border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-sm text-gray-600">
              FloodGuard - Real-time Flood Risk Prediction System
            </p>
            <p className="text-sm text-gray-500">
              Powered by Open-Meteo Weather API
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};
