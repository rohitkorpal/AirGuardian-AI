'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { Wind, ShieldAlert, Thermometer, Droplets, ArrowLeft, RefreshCw, Send, CheckCircle2, AlertTriangle, Info, MapPin } from 'lucide-react';
import api, { LiveAQIResponse, WeatherResponse, RecommendationResponse, PredictResponse } from '../../services/api';
import { toast } from 'sonner';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

export default function Dashboard() {
  const [loading, setLoading] = useState(true);
  const [recLoading, setRecLoading] = useState(false);

  // Live Data State
  const [aqiData, setAqiData] = useState<LiveAQIResponse | null>(null);
  const [weatherData, setWeatherData] = useState<WeatherResponse | null>(null);
  const [predictData, setPredictData] = useState<PredictResponse | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendationResponse | null>(null);

  // User health metrics (anonymous mode fallback)
  const [age, setAge] = useState(30);
  const [gender, setGender] = useState('Male');
  const [isAsthmatic, setIsAsthmatic] = useState(false);
  const [hasCopd, setHasCopd] = useState(false);
  const [isPregnant, setIsPregnant] = useState(false);
  const [activityLevel, setActivityLevel] = useState('Medium');
  const [exercise, setExercise] = useState('Moderate');

  const [isLoggedIn, setIsLoggedIn] = useState(false);

  // Fetch initial dashboard metrics
  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      // 1. Fetch live AQI & weather (Delhi default CP coordinates)
      const lat = 28.6139;
      const lon = 77.2090;

      const [aqiRes, weatherRes, predictRes] = await Promise.all([
        api.get(`/aqi?lat=${lat}&lon=${lon}`),
        api.get(`/weather?lat=${lat}&lon=${lon}`),
        api.get(`/predict?lat=${lat}&lon=${lon}`),
      ]);

      setAqiData(aqiRes.data);
      setWeatherData(weatherRes.data);
      setPredictData(predictRes.data);

      // Check if logged in to fetch profile recommendation automatically
      const token = localStorage.getItem('token');
      if (token) {
        setIsLoggedIn(true);
        const meRes = await api.get('/auth/me');
        const p = meRes.data;
        setAge(p.age);
        setGender(p.gender);
        setIsAsthmatic(p.is_asthmatic);
        setHasCopd(p.has_copd);
        setIsPregnant(p.is_pregnant);
        setActivityLevel(p.outdoor_activity_level);
        setExercise(p.exercise_habits);

        // Fetch recommendations with user details
        const recRes = await api.post('/recommend', {
          age: p.age,
          gender: p.gender,
          is_asthmatic: p.is_asthmatic,
          has_copd: p.has_copd,
          is_pregnant: p.is_pregnant,
          outdoor_activity_level: p.outdoor_activity_level,
          exercise_habits: p.exercise_habits,
          lat,
          lon,
        });
        setRecommendations(recRes.data);
      } else {
        // Fetch anonymous recommendations with default inputs
        const recRes = await api.post('/recommend', {
          age,
          gender,
          is_asthmatic: isAsthmatic,
          has_copd: hasCopd,
          is_pregnant: isPregnant,
          outdoor_activity_level: activityLevel,
          exercise_habits: exercise,
          lat,
          lon,
        });
        setRecommendations(recRes.data);
      }
    } catch (err: any) {
      toast.error('Failed to load dashboard metrics. Check server connectivity.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const handleUpdateRecommendations = async (e: React.FormEvent) => {
    e.preventDefault();
    setRecLoading(true);
    try {
      const recRes = await api.post('/recommend', {
        age: Number(age),
        gender,
        is_asthmatic: isAsthmatic,
        has_copd: hasCopd,
        is_pregnant: isPregnant,
        outdoor_activity_level: activityLevel,
        exercise_habits: exercise,
        lat: 28.6139,
        lon: 77.2090,
      });
      setRecommendations(recRes.data);
      toast.success('Recommendations recalculated successfully.');
    } catch (err: any) {
      toast.error('Failed to calculate recommendations.');
    } finally {
      setRecLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center text-slate-100 gap-4">
        <RefreshCw className="w-10 h-10 animate-spin text-cyan-400" />
        <p className="text-sm font-semibold tracking-wider text-slate-400">Loading AirGuardian Core Engine...</p>
      </div>
    );
  }

  // Format prediction graph data
  const chartData = [
    { name: 'Current', AQI: aqiData?.aqi },
    { name: '+6 Hours', AQI: predictData?.forecast['6h'] },
    { name: '+12 Hours', AQI: predictData?.forecast['12h'] },
    { name: '+24 Hours', AQI: predictData?.forecast['24h'] },
  ];

  // Helper colors for AQI
  const getAqiColor = (aqi: number) => {
    if (aqi <= 50) return { text: 'text-emerald-450', border: 'border-emerald-500/25', bg: 'bg-emerald-950/20', shadow: 'shadow-emerald-500/5' };
    if (aqi <= 100) return { text: 'text-yellow-450', border: 'border-yellow-500/25', bg: 'bg-yellow-950/20', shadow: 'shadow-yellow-500/5' };
    if (aqi <= 200) return { text: 'text-amber-500', border: 'border-amber-500/25', bg: 'bg-amber-950/20', shadow: 'shadow-amber-500/5' };
    if (aqi <= 300) return { text: 'text-orange-500', border: 'border-orange-500/25', bg: 'bg-orange-950/20', shadow: 'shadow-orange-500/5' };
    return { text: 'text-rose-500', border: 'border-rose-500/25', bg: 'bg-rose-950/20', shadow: 'shadow-rose-500/5' };
  };

  const aqiStyle = getAqiColor(aqiData?.aqi || 0);

  return (
    <div className="relative min-h-screen bg-slate-950 text-slate-100 selection:bg-cyan-500 selection:text-slate-900 pb-16">
      {/* Background Blurs */}
      <div className="absolute top-[5%] left-[5%] w-[40%] h-[40%] rounded-full bg-cyan-950/10 blur-[130px] pointer-events-none" />
      <div className="absolute bottom-[5%] right-[5%] w-[40%] h-[40%] rounded-full bg-indigo-950/10 blur-[130px] pointer-events-none" />

      {/* Header */}
      <header className="w-full max-w-7xl mx-auto px-6 py-5 flex items-center justify-between border-b border-slate-900/50 backdrop-blur-md bg-slate-950/20 sticky top-0 z-50">
        <div className="flex items-center gap-3">
          <Link href="/" className="p-2 border border-slate-800 hover:border-slate-700 bg-slate-900/50 rounded-xl transition text-slate-400 hover:text-slate-200">
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div>
            <h1 className="font-extrabold text-lg tracking-tight bg-gradient-to-r from-cyan-400 to-indigo-400 bg-clip-text text-transparent">
              AirGuardian Dashboard
            </h1>
            <p className="text-[9px] text-slate-500 font-mono flex items-center gap-1">
              <MapPin className="w-3 h-3 text-cyan-400" /> LIVE STATION: {aqiData?.station_name}
            </p>
          </div>
        </div>
      </header>

      {/* Main Grid Layout */}
      <main className="max-w-7xl mx-auto px-6 py-10 grid grid-cols-1 lg:grid-cols-12 gap-8 w-full">
        
        {/* Left Column: Live Gauges & Predictions (7 cols) */}
        <div className="lg:col-span-7 space-y-8">
          
          {/* Live AQI and Weather Card */}
          <div className={`border ${aqiStyle.border} ${aqiStyle.bg} rounded-3xl p-8 relative overflow-hidden shadow-xl ${aqiStyle.shadow}`}>
            <div className="flex items-start justify-between">
              <div>
                <span className="text-[10px] font-bold tracking-widest text-slate-400 uppercase font-mono bg-slate-950/40 px-3 py-1 rounded-full border border-slate-850">
                  Live Air Quality Index
                </span>
                <div className="flex items-baseline gap-4 mt-6">
                  <span className={`text-6xl md:text-8xl font-black tracking-tighter ${aqiStyle.text}`}>
                    {aqiData?.aqi}
                  </span>
                  <div>
                    <h3 className={`text-xl md:text-2xl font-black ${aqiStyle.text} uppercase`}>
                      {aqiData?.aqi && aqiData.aqi > 300 ? 'Severe' : aqiData?.aqi && aqiData.aqi > 200 ? 'Very Poor' : aqiData?.aqi && aqiData.aqi > 150 ? 'Poor' : 'Moderate'}
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">Primary pollutant: <span className="font-bold font-mono text-cyan-400">{aqiData?.primary_pollutant.toUpperCase()}</span></p>
                  </div>
                </div>
              </div>

              {/* Weather mini-details */}
              <div className="flex flex-col gap-3 text-right">
                <div className="flex items-center gap-2 justify-end bg-slate-950/40 p-2.5 border border-slate-850 rounded-2xl">
                  <Thermometer className="w-4 h-4 text-orange-400" />
                  <span className="text-sm font-bold font-mono">{weatherData?.temp}°C</span>
                </div>
                <div className="flex items-center gap-2 justify-end bg-slate-950/40 p-2.5 border border-slate-850 rounded-2xl">
                  <Droplets className="w-4 h-4 text-cyan-400" />
                  <span className="text-sm font-bold font-mono">{weatherData?.humidity}%</span>
                </div>
              </div>
            </div>

            {/* Pollutants Breakdown */}
            <div className="grid grid-cols-3 sm:grid-cols-6 gap-3 mt-8 pt-8 border-t border-slate-800/40">
              {aqiData && Object.entries(aqiData.pollutants).map(([name, val]) => (
                <div key={name} className="bg-slate-950/50 border border-slate-900 rounded-2xl p-3 text-center">
                  <p className="text-[10px] text-slate-500 uppercase font-mono">{name}</p>
                  <p className="text-sm font-bold font-mono text-slate-200 mt-1">{val}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Machine Learning Trend Forecast */}
          <div className="border border-slate-800 bg-slate-900/20 rounded-3xl p-8 shadow-lg">
            <div className="mb-6 flex justify-between items-center">
              <div>
                <h3 className="text-lg font-bold text-slate-100 flex items-center gap-2">
                  <Wind className="w-5 h-5 text-cyan-400 animate-spin-slow" /> XGBoost Air Quality Forecast
                </h3>
                <p className="text-xs text-slate-500 mt-1">24-Hour continuous projection for Delhi-NCR.</p>
              </div>
              <span className="text-[10px] font-bold text-emerald-450 border border-emerald-500/25 bg-emerald-950/15 px-2.5 py-1 rounded-full font-mono">
                Model: XGBoost
              </span>
            </div>

            {/* Forecast Chart */}
            <div className="w-full h-64 mt-4">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                  <YAxis stroke="#64748b" fontSize={11} domain={[0, 'auto']} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '12px' }}
                    labelStyle={{ fontWeight: 'bold', color: '#38bdf8' }}
                  />
                  <Line type="monotone" dataKey="AQI" stroke="#22d3ee" strokeWidth={3} activeDot={{ r: 8 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Right Column: Health Profile Configuration & Advisories (5 cols) */}
        <div className="lg:col-span-5 space-y-8">
          
          {/* Health Risk Config Tool (Personalization) */}
          <div className="border border-slate-800 bg-slate-900/20 rounded-3xl p-6 shadow-lg">
            <h3 className="text-sm font-bold text-slate-350 uppercase tracking-widest font-mono mb-4 flex items-center gap-2">
              🛡️ Customize Health Profile
            </h3>
            
            {isLoggedIn ? (
              <div className="p-4 bg-cyan-950/10 border border-cyan-500/20 text-cyan-400 rounded-2xl text-xs flex gap-2 items-start">
                <Info className="w-4 h-4 flex-shrink-0 mt-0.5" />
                <p>Configured using your verified user profile. Health parameters are automatically locked into active agent state evaluations.</p>
              </div>
            ) : (
              <form onSubmit={handleUpdateRecommendations} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-[10px] font-bold text-slate-550 uppercase mb-1">Age</label>
                    <input
                      type="number"
                      value={age}
                      onChange={(e) => setAge(Number(e.target.value))}
                      className="w-full px-3 py-1.5 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-xs font-mono transition text-slate-300"
                    />
                  </div>
                  <div>
                    <label className="block text-[10px] font-bold text-slate-550 uppercase mb-1">Gender</label>
                    <select
                      value={gender}
                      onChange={(e) => setGender(e.target.value)}
                      className="w-full px-3 py-1.5 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-xs transition text-slate-300"
                    >
                      <option>Male</option>
                      <option>Female</option>
                      <option>Other</option>
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-[10px] font-bold text-slate-550 uppercase mb-1">Outdoor level</label>
                    <select
                      value={activityLevel}
                      onChange={(e) => setActivityLevel(e.target.value)}
                      className="w-full px-3 py-1.5 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-xs transition text-slate-300"
                    >
                      <option value="Low">Low</option>
                      <option value="Medium">Medium</option>
                      <option value="High">High</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-[10px] font-bold text-slate-550 uppercase mb-1">Exercise Habit</label>
                    <select
                      value={exercise}
                      onChange={(e) => setExercise(e.target.value)}
                      className="w-full px-3 py-1.5 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-xs transition text-slate-300"
                    >
                      <option value="None">None</option>
                      <option value="Moderate">Moderate</option>
                      <option value="Heavy">Heavy</option>
                    </select>
                  </div>
                </div>

                {/* Toggles */}
                <div className="grid grid-cols-3 gap-2">
                  <button
                    type="button"
                    onClick={() => setIsAsthmatic(!isAsthmatic)}
                    className={`py-1.5 rounded-lg border text-[10px] font-semibold uppercase tracking-wider transition ${
                      isAsthmatic ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400' : 'border-slate-850 bg-slate-950 text-slate-500'
                    }`}
                  >
                    Asthma
                  </button>
                  <button
                    type="button"
                    onClick={() => setHasCopd(!hasCopd)}
                    className={`py-1.5 rounded-lg border text-[10px] font-semibold uppercase tracking-wider transition ${
                      hasCopd ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400' : 'border-slate-850 bg-slate-950 text-slate-500'
                    }`}
                  >
                    COPD
                  </button>
                  <button
                    type="button"
                    onClick={() => setIsPregnant(!isPregnant)}
                    className={`py-1.5 rounded-lg border text-[10px] font-semibold uppercase tracking-wider transition ${
                      isPregnant ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400' : 'border-slate-850 bg-slate-950 text-slate-500'
                    }`}
                  >
                    Pregnant
                  </button>
                </div>

                <button
                  type="submit"
                  disabled={recLoading}
                  className="w-full py-2 bg-slate-800 hover:bg-slate-750 text-slate-200 text-xs rounded-xl font-bold transition flex items-center justify-center gap-1.5 shadow"
                >
                  {recLoading ? (
                    <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <>
                      Recalculate Health Advice <Send className="w-3 h-3" />
                    </>
                  )}
                </button>
              </form>
            )}
          </div>

          {/* Actionable Health Recommendations */}
          <div className="border border-slate-800 bg-slate-900/20 rounded-3xl p-6 shadow-lg space-y-6">
            
            {/* Risk Meter Indicator Header */}
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-350 uppercase tracking-widest font-mono">
                  📋 Personalized Advisories
                </h3>
                <p className="text-[10px] text-slate-500 mt-0.5">Calculated using RAG + Health Risk rules.</p>
              </div>
              <div className="text-right">
                <span className={`text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full border ${
                  recommendations?.risk_score === 'Critical' ? 'border-rose-500/20 bg-rose-950/20 text-rose-400' :
                  recommendations?.risk_score === 'High' ? 'border-orange-500/20 bg-orange-950/20 text-orange-400' :
                  recommendations?.risk_score === 'Medium' ? 'border-amber-500/20 bg-amber-950/20 text-amber-400' :
                  'border-emerald-500/20 bg-emerald-950/20 text-emerald-400'
                }`}>
                  Risk: {recommendations?.risk_score}
                </span>
              </div>
            </div>

            {/* Recommendations Blocks */}
            {recommendations && (
              <div className="space-y-4 text-sm">
                
                {/* Summary */}
                <div className="p-4 rounded-2xl bg-slate-950/40 border border-slate-850">
                  <p className="text-xs text-slate-400 leading-relaxed font-mono">
                    {recommendations.summary}
                  </p>
                </div>

                <div className="space-y-3">
                  <div className="flex gap-3">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-extrabold text-slate-300">Mask Recommendation</h4>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{recommendations.mask_recommendation}</p>
                    </div>
                  </div>
                  
                  <div className="flex gap-3">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-extrabold text-slate-300">Outdoor Activities</h4>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{recommendations.outdoor_activity_advice}</p>
                    </div>
                  </div>

                  <div className="flex gap-3">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-extrabold text-slate-300">Commute Advisories</h4>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{recommendations.commute_suggestion}</p>
                    </div>
                  </div>

                  <div className="flex gap-3">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-extrabold text-slate-300">Indoor Care & Purifiers</h4>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{recommendations.air_purifier_recommendation}</p>
                    </div>
                  </div>

                  <div className="flex gap-3">
                    <div className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                    <div>
                      <h4 className="text-xs font-extrabold text-slate-300">Water & Hydration</h4>
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">{recommendations.water_intake}</p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
