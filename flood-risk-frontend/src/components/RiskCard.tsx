import React from 'react';
import { Shield, Droplets, Thermometer, Wind, AlertTriangle } from 'lucide-react';
import type { FloodRiskPrediction, FloodRiskLevel } from '@/types';

interface RiskCardProps {
  prediction: FloodRiskPrediction;
}

const riskConfig = {
  low: {
    bg: 'bg-gradient-to-br from-emerald-500 to-emerald-600',
    icon: Shield,
    title: 'Low Risk',
    description: 'Conditions are safe. Continue normal activities.',
    color: 'text-emerald-600',
    borderColor: 'border-emerald-500',
    badgeBg: 'bg-emerald-100',
    badgeText: 'text-emerald-700',
  },
  medium: {
    bg: 'bg-gradient-to-br from-amber-500 to-orange-500',
    icon: AlertTriangle,
    title: 'Medium Risk',
    description: 'Stay alert. Monitor weather updates regularly.',
    color: 'text-amber-600',
    borderColor: 'border-amber-500',
    badgeBg: 'bg-amber-100',
    badgeText: 'text-amber-700',
  },
  high: {
    bg: 'bg-gradient-to-br from-red-600 to-red-700',
    icon: AlertTriangle,
    title: 'High Risk',
    description: 'Take immediate action. Evacuate if necessary.',
    color: 'text-red-600',
    borderColor: 'border-red-500',
    badgeBg: 'bg-red-100',
    badgeText: 'text-red-700',
  },
};

export const RiskCard: React.FC<RiskCardProps> = ({ prediction }) => {
  const config = riskConfig[prediction.risk_level];
  const Icon = config.icon;

  return (
    <div className={`${config.bg} rounded-2xl p-6 text-white shadow-xl`}>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="p-3 bg-white/20 rounded-xl backdrop-blur-sm">
            <Icon className="w-8 h-8" />
          </div>
          <div>
            <h3 className="text-2xl font-bold">{config.title}</h3>
            <p className="text-white/80 text-sm">{config.description}</p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-4xl font-bold">{prediction.risk_percentage.toFixed(1)}%</div>
          <div className="text-white/70 text-sm">Risk Score</div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mt-6">
        <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
          <Thermometer className="w-6 h-6 mb-2" />
          <div className="text-2xl font-bold">{prediction.weather_data.temperature.toFixed(1)}°C</div>
          <div className="text-white/70 text-sm">Temperature</div>
        </div>
        <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
          <Droplets className="w-6 h-6 mb-2" />
          <div className="text-2xl font-bold">{prediction.weather_data.humidity.toFixed(0)}%</div>
          <div className="text-white/70 text-sm">Humidity</div>
        </div>
        <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
          <Wind className="w-6 h-6 mb-2" />
          <div className="text-2xl font-bold">{prediction.weather_data.rainfall.toFixed(1)}mm</div>
          <div className="text-white/70 text-sm">Rainfall</div>
        </div>
      </div>
    </div>
  );
};

interface RecommendationsProps {
  recommendations: string[];
  riskLevel: FloodRiskLevel;
}

export const Recommendations: React.FC<RecommendationsProps> = ({ recommendations, riskLevel }) => {
  return (
    <div className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100">
      <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
        <AlertTriangle className="w-5 h-5" />
        Safety Recommendations
      </h4>
      <ul className="space-y-3">
        {recommendations.map((rec, index) => (
          <li key={index} className="flex items-start gap-3">
            <span className={`mt-1 w-2 h-2 rounded-full flex-shrink-0 ${
              riskLevel === 'high' ? 'bg-red-500' : riskLevel === 'medium' ? 'bg-amber-500' : 'bg-emerald-500'
            }`} />
            <span className="text-gray-600">{rec}</span>
          </li>
        ))}
      </ul>
    </div>
  );
};

interface WeatherDetailsProps {
  weather: FloodRiskPrediction['weather_data'];
  location: FloodRiskPrediction['location'];
}

export const WeatherDetails: React.FC<WeatherDetailsProps> = ({ weather, location }) => {
  return (
    <div className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100">
      <h4 className="text-lg font-semibold text-gray-800 mb-4">Location & Weather</h4>
      <div className="space-y-4">
        <div>
          <p className="text-sm text-gray-500">Coordinates</p>
          <p className="text-gray-800 font-medium">
            {location.latitude.toFixed(4)}°, {location.longitude.toFixed(4)}°
          </p>
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-gray-500">Temperature</p>
            <p className="text-gray-800 font-medium">{weather.temperature.toFixed(1)}°C</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Humidity</p>
            <p className="text-gray-800 font-medium">{weather.humidity.toFixed(0)}%</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Rainfall</p>
            <p className="text-gray-800 font-medium">{weather.rainfall.toFixed(1)} mm</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Confidence</p>
            <p className="text-gray-800 font-medium capitalize">{riskLevel}</p>
          </div>
        </div>
        <div>
          <p className="text-sm text-gray-500">Last Updated</p>
          <p className="text-gray-800 font-medium">
            {new Date(weather.timestamp).toLocaleString()}
          </p>
        </div>
      </div>
    </div>
  );
};
