'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Wind, ShieldAlert, MapPin, MessageSquare, LogIn, LogOut, ArrowRight, User } from 'lucide-react';
import api from '../services/api';

export default function Home() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      setIsLoggedIn(true);
      // Fetch current profile info
      api.get('/auth/me')
        .then((res) => setUserName(res.data.name))
        .catch(() => {
          localStorage.removeItem('token');
          setIsLoggedIn(false);
        });
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    setUserName('');
    router.refresh();
  };

  return (
    <div className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100 flex flex-col justify-between selection:bg-cyan-500 selection:text-slate-900">
      {/* Background gradients */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full bg-cyan-900/20 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] rounded-full bg-indigo-900/20 blur-[120px] pointer-events-none" />

      {/* Header */}
      <header className="w-full max-w-7xl mx-auto px-6 py-5 flex items-center justify-between border-b border-slate-800/50 backdrop-blur-md bg-slate-950/20 sticky top-0 z-50">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-cyan-500/10 border border-cyan-500/20 rounded-xl text-cyan-400">
            <Wind className="w-6 h-6 animate-pulse" />
          </div>
          <div>
            <h1 className="font-extrabold text-xl tracking-tight bg-gradient-to-r from-cyan-400 via-teal-400 to-indigo-400 bg-clip-text text-transparent">
              AirGuardian AI
            </h1>
            <p className="text-[10px] text-slate-500 font-mono">DELHI PUBLIC HEALTH COMPANION</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {isLoggedIn ? (
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-full border border-slate-800 bg-slate-900/50 text-sm font-medium">
                <User className="w-4 h-4 text-cyan-400" />
                <span className="text-slate-300">{userName || 'Active User'}</span>
              </div>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1.5 text-xs text-rose-400 hover:text-rose-300 transition px-3 py-1.5 rounded-lg hover:bg-rose-950/30 font-medium"
              >
                <LogOut className="w-4 h-4" />
                Logout
              </button>
            </div>
          ) : (
            <Link
              href="/login"
              className="flex items-center gap-1.5 text-sm bg-cyan-500 hover:bg-cyan-400 text-slate-950 px-4 py-2 rounded-xl transition duration-200 font-semibold shadow-lg shadow-cyan-500/15"
            >
              <LogIn className="w-4 h-4" />
              Sign In
            </Link>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl mx-auto px-6 py-12 flex flex-col justify-center items-center w-full">
        <div className="text-center max-w-3xl mb-16">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-6 animate-bounce">
            <ShieldAlert className="w-4 h-4" />
            Hackathon Edition - Elasticsearch + AI Agents
          </div>
          <h2 className="text-4xl md:text-6xl font-black tracking-tight leading-none mb-6">
            Actionable Decision Support for{' '}
            <span className="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">
              Delhi's Air Pollution
            </span>
          </h2>
          <p className="text-lg text-slate-400 leading-relaxed max-w-2xl mx-auto">
            Not just another basic AQI tracker. AirGuardian AI evaluates your unique health profile against WHO targets and Delhi GRAP regulations using semantic search, multi-agent flows, and XGBoost forecasts.
          </p>
        </div>

        {/* Feature Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 w-full max-w-5xl">
          {/* Dashboard Card */}
          <Link href="/dashboard" className="group">
            <div className="h-full border border-slate-800/80 rounded-3xl p-8 bg-gradient-to-b from-slate-900/40 to-slate-950 hover:border-cyan-500/30 hover:shadow-xl hover:shadow-cyan-500/5 transition-all duration-300 flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-24 h-24 bg-cyan-500/5 rounded-full blur-2xl group-hover:bg-cyan-500/10 transition-all" />
              <div>
                <div className="p-3.5 bg-cyan-500/10 border border-cyan-500/20 rounded-2xl text-cyan-400 w-fit mb-6 group-hover:scale-110 transition-transform">
                  <Wind className="w-6 h-6" />
                </div>
                <h3 className="text-xl font-bold mb-3 text-slate-100 group-hover:text-cyan-400 transition-colors">
                  Health Dashboard
                </h3>
                <p className="text-slate-400 text-sm leading-relaxed">
                  Real-time air pollutants breakdown, customized risk meters, and next 6h, 12h, and 24h AI-driven forecasting.
                </p>
              </div>
              <div className="mt-8 flex items-center gap-2 text-xs font-semibold text-cyan-400">
                Launch Dashboard <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </div>
            </div>
          </Link>

          {/* Chat Card */}
          <Link href="/chat" className="group">
            <div className="h-full border border-slate-800/80 rounded-3xl p-8 bg-gradient-to-b from-slate-900/40 to-slate-950 hover:border-teal-500/30 hover:shadow-xl hover:shadow-teal-500/5 transition-all duration-300 flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-24 h-24 bg-teal-500/5 rounded-full blur-2xl group-hover:bg-teal-500/10 transition-all" />
              <div>
                <div className="p-3.5 bg-teal-500/10 border border-teal-500/20 rounded-2xl text-teal-400 w-fit mb-6 group-hover:scale-110 transition-transform">
                  <MessageSquare className="w-6 h-6" />
                </div>
                <h3 className="text-xl font-bold mb-3 text-slate-100 group-hover:text-teal-400 transition-colors">
                  AI Health Companion
                </h3>
                <p className="text-slate-400 text-sm leading-relaxed">
                  Interactive agentic conversation using LangGraph + Elasticsearch. Pulls WHO/GRAP guidelines dynamically.
                </p>
              </div>
              <div className="mt-8 flex items-center gap-2 text-xs font-semibold text-teal-400">
                Start Chatting <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </div>
            </div>
          </Link>

          {/* Maps Card */}
          <Link href="/map" className="group">
            <div className="h-full border border-slate-800/80 rounded-3xl p-8 bg-gradient-to-b from-slate-900/40 to-slate-950 hover:border-indigo-500/30 hover:shadow-xl hover:shadow-indigo-500/5 transition-all duration-300 flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-24 h-24 bg-indigo-500/5 rounded-full blur-2xl group-hover:bg-indigo-500/10 transition-all" />
              <div>
                <div className="p-3.5 bg-indigo-500/10 border border-indigo-500/20 rounded-2xl text-indigo-400 w-fit mb-6 group-hover:scale-110 transition-transform">
                  <MapPin className="w-6 h-6" />
                </div>
                <h3 className="text-xl font-bold mb-3 text-slate-100 group-hover:text-indigo-400 transition-colors">
                  Geospatial Medical Map
                </h3>
                <p className="text-slate-400 text-sm leading-relaxed">
                  Interactive Delhi map locating nearest hospitals, pharmacies, clinics, and clean zone shelter facilities.
                </p>
              </div>
              <div className="mt-8 flex items-center gap-2 text-xs font-semibold text-indigo-400">
                Explore Maps <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </div>
            </div>
          </Link>
        </div>
      </main>

      {/* Footer */}
      <footer className="w-full max-w-7xl mx-auto px-6 py-6 border-t border-slate-850 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 font-mono gap-4">
        <div>
          © 2026 AirGuardian AI. Delhi-NCR Public Health Companion.
        </div>
        <div className="flex gap-6">
          <span>Elasticsearch Hybrid Search</span>
          <span>LangGraph Multi-Agent RAG</span>
          <span>XGBoost Forecasting</span>
        </div>
      </footer>
    </div>
  );
}
