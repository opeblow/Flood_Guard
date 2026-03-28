import React from 'react';
import { MapPin, Loader2 } from 'lucide-react';

interface LocationInputProps {
  latitude: string;
  longitude: string;
  onLatitudeChange: (value: string) => void;
  onLongitudeChange: (value: string) => void;
  onSubmit: () => void;
  loading: boolean;
  disabled?: boolean;
}

export const LocationInput: React.FC<LocationInputProps> = ({
  latitude,
  longitude,
  onLatitudeChange,
  onLongitudeChange,
  onSubmit,
  loading,
  disabled = false,
}) => {
  const isValid = () => {
    const lat = parseFloat(latitude);
    const lng = parseFloat(longitude);
    return !isNaN(lat) && !isNaN(lng) && lat >= -90 && lat <= 90 && lng >= -180 && lng <= 180;
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && isValid() && !loading && !disabled) {
      onSubmit();
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-blue-100 rounded-lg">
          <MapPin className="w-5 h-5 text-blue-600" />
        </div>
        <h3 className="text-lg font-semibold text-gray-800">Enter Location</h3>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Latitude
          </label>
          <input
            type="number"
            step="any"
            min="-90"
            max="90"
            value={latitude}
            onChange={(e) => onLatitudeChange(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="e.g., 40.7128"
            disabled={disabled || loading}
            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-200 transition-all disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Longitude
          </label>
          <input
            type="number"
            step="any"
            min="-180"
            max="180"
            value={longitude}
            onChange={(e) => onLongitudeChange(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="e.g., -74.0060"
            disabled={disabled || loading}
            className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-200 transition-all disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
        </div>
      </div>

      <button
        onClick={onSubmit}
        disabled={!isValid() || loading || disabled}
        className="w-full py-3 px-6 bg-gradient-to-r from-blue-600 to-blue-700 text-white font-semibold rounded-xl hover:from-blue-700 hover:to-blue-800 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 shadow-lg shadow-blue-500/25"
      >
        {loading ? (
          <>
            <Loader2 className="w-5 h-5 animate-spin" />
            Analyzing Risk...
          </>
        ) : (
          <>
            <MapPin className="w-5 h-5" />
            Check Flood Risk
          </>
        )}
      </button>

      <div className="text-xs text-gray-500 text-center">
        Enter coordinates to get real-time flood risk assessment
      </div>
    </div>
  );
};
