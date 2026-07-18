import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Automatically inject JWT token into requests
api.interceptors.request.use((config) => {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

export default api;

export interface UserProfile {
  id: string;
  email: string;
  name: string;
  age: number;
  gender: string;
  is_asthmatic: boolean;
  has_copd: boolean;
  is_pregnant: boolean;
  outdoor_activity_level: string;
  exercise_habits: string;
  role: string;
  created_at: string;
}

export interface LiveAQIResponse {
  station_name: string;
  aqi: number;
  primary_pollutant: string;
  pollutants: {
    pm25: number;
    pm10: number;
    o3: number;
    no2: number;
    co: number;
    so2: number;
  };
  status: string;
  timestamp: string;
  location: { lat: number; lon: number };
}

export interface WeatherResponse {
  temp: number;
  humidity: number;
  wind_speed: number;
  description: string;
  timestamp: string;
}

export interface RecommendationResponse {
  risk_score: string;
  mask_recommendation: string;
  outdoor_activity_advice: string;
  commute_suggestion: string;
  water_intake: string;
  air_purifier_recommendation: string;
  indoor_activity_recommendation: string;
  summary: string;
}

export interface HospitalResponse {
  id: string;
  name: string;
  address: string;
  contact_number: string;
  facilities: string[];
  distance_km: number;
  location: { lat: number; lon: number };
}

export interface PredictResponse {
  current_aqi: number;
  station: string;
  forecast: {
    [key: string]: number; // "6h", "12h", "24h"
  };
  inputs_used: {
    temperature_c: number;
    humidity_percent: number;
    wind_speed_ms: number;
  };
}

export interface ChatRequestMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface ChatResponse {
  response: string;
  sources: Array<{
    id: string;
    title: string;
    content: string;
    source_type: string;
    section: string;
    score: number;
  }>;
  risk_level?: string;
  aqi?: number;
}
