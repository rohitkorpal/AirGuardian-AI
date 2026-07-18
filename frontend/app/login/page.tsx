'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Wind, Mail, Lock, User, PlusCircle, CheckCircle, ChevronRight, Activity } from 'lucide-react';
import api from '../../services/api';
import { toast } from 'sonner';

export default function LoginPage() {
  const router = useRouter();
  const [isLogin, setIsLogin] = useState(true);
  const [loading, setLoading] = useState(false);

  // Auth fields
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');

  // Profile fields
  const [age, setAge] = useState(30);
  const [gender, setGender] = useState('Male');
  const [isAsthmatic, setIsAsthmatic] = useState(false);
  const [hasCopd, setHasCopd] = useState(false);
  const [isPregnant, setIsPregnant] = useState(false);
  const [activityLevel, setActivityLevel] = useState('Medium');
  const [exercise, setExercise] = useState('Moderate');

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      if (isLogin) {
        // Sign In
        const res = await api.post('/auth/login', { email, password });
        localStorage.setItem('token', res.data.access_token);
        toast.success('Successfully logged in!');
        router.push('/');
      } else {
        // Register
        await api.post('/auth/register', {
          email,
          password,
          name,
          age: Number(age),
          gender,
          is_asthmatic: isAsthmatic,
          has_copd: hasCopd,
          is_pregnant: isPregnant,
          outdoor_activity_level: activityLevel,
          exercise_habits: exercise,
        });
        
        toast.success('Registration successful! Logging in...');
        // Auto login
        const loginRes = await api.post('/auth/login', { email, password });
        localStorage.setItem('token', loginRes.data.access_token);
        router.push('/');
      }
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Authentication failed. Please try again.';
      toast.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6 selection:bg-cyan-500 selection:text-slate-900">
      {/* Background blur blobs */}
      <div className="absolute top-[20%] left-[20%] w-[30%] h-[30%] rounded-full bg-cyan-950/20 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[20%] right-[20%] w-[30%] h-[30%] rounded-full bg-indigo-950/20 blur-[120px] pointer-events-none" />

      {/* Main card */}
      <div className="w-full max-w-lg border border-slate-800 bg-slate-900/40 backdrop-blur-xl rounded-3xl overflow-hidden shadow-2xl relative z-10">
        <div className="p-8 border-b border-slate-800 flex flex-col items-center">
          <Link href="/" className="flex items-center gap-2.5 mb-4 group">
            <div className="p-2 bg-cyan-500/10 border border-cyan-500/20 rounded-xl text-cyan-400 group-hover:scale-105 transition-transform">
              <Wind className="w-6 h-6" />
            </div>
            <span className="font-extrabold text-lg bg-gradient-to-r from-cyan-400 to-indigo-400 bg-clip-text text-transparent">
              AirGuardian AI
            </span>
          </Link>
          <h2 className="text-xl font-bold">
            {isLogin ? 'Welcome Back' : 'Create Health Profile'}
          </h2>
          <p className="text-xs text-slate-500 text-center mt-1">
            {isLogin
              ? 'Sign in to access your personalized air risk metrics.'
              : 'Configure your health factors to get custom WHO & GRAP advisory protection.'}
          </p>
        </div>

        {/* Tab Selection */}
        <div className="flex border-b border-slate-800 bg-slate-950/30">
          <button
            onClick={() => setIsLogin(true)}
            className={`flex-1 py-3 text-xs font-semibold uppercase tracking-wider transition ${
              isLogin ? 'text-cyan-400 border-b-2 border-cyan-400 bg-slate-900/10' : 'text-slate-500 hover:text-slate-300'
            }`}
          >
            Sign In
          </button>
          <button
            onClick={() => setIsLogin(false)}
            className={`flex-1 py-3 text-xs font-semibold uppercase tracking-wider transition ${
              !isLogin ? 'text-cyan-400 border-b-2 border-cyan-400 bg-slate-900/10' : 'text-slate-500 hover:text-slate-300'
            }`}
          >
            Create Profile
          </button>
        </div>

        <form onSubmit={handleAuth} className="p-8 space-y-6">
          {/* Shared fields */}
          <div className="space-y-4">
            {!isLogin && (
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1.5 uppercase font-mono">Name</label>
                <div className="relative">
                  <User className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
                  <input
                    type="text"
                    required
                    placeholder="Enter your name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full pl-10 pr-4 py-2.5 bg-slate-950 border border-slate-850 rounded-xl focus:border-cyan-500 focus:outline-none text-sm transition"
                  />
                </div>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-1.5 uppercase font-mono">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
                <input
                  type="email"
                  required
                  placeholder="name@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 bg-slate-950 border border-slate-850 rounded-xl focus:border-cyan-500 focus:outline-none text-sm transition"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 mb-1.5 uppercase font-mono">Password</label>
              <div className="relative">
                <Lock className="absolute left-3.5 top-3 w-4 h-4 text-slate-500" />
                <input
                  type="password"
                  required
                  placeholder="Min 6 characters"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 bg-slate-950 border border-slate-850 rounded-xl focus:border-cyan-500 focus:outline-none text-sm transition"
                />
              </div>
            </div>
          </div>

          {/* Registration specific health options */}
          {!isLogin && (
            <div className="pt-4 border-t border-slate-800 space-y-4">
              <h3 className="text-xs font-bold text-cyan-400 uppercase tracking-widest font-mono flex items-center gap-1.5 mb-2">
                <Activity className="w-4 h-4" /> Health Parameters
              </h3>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-bold text-slate-450 uppercase mb-1">Age</label>
                  <input
                    type="number"
                    min="1"
                    max="110"
                    value={age}
                    onChange={(e) => setAge(Number(e.target.value))}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-sm transition"
                  />
                </div>
                <div>
                  <label className="block text-[10px] font-bold text-slate-450 uppercase mb-1">Gender</label>
                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-sm transition text-slate-300"
                  >
                    <option>Male</option>
                    <option>Female</option>
                    <option>Other</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-[10px] font-bold text-slate-450 uppercase mb-1">Outdoor Exposure</label>
                  <select
                    value={activityLevel}
                    onChange={(e) => setActivityLevel(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-sm transition text-slate-300"
                  >
                    <option value="Low">Low (Mostly Indoors)</option>
                    <option value="Medium">Medium (Regular Commute)</option>
                    <option value="High">High (Field Work / Outdoors)</option>
                  </select>
                </div>
                <div>
                  <label className="block text-[10px] font-bold text-slate-450 uppercase mb-1">Exercise Habits</label>
                  <select
                    value={exercise}
                    onChange={(e) => setExercise(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-850 rounded-xl focus:outline-none focus:border-cyan-500 text-sm transition text-slate-300"
                  >
                    <option value="None">None</option>
                    <option value="Moderate">Moderate (Jogging / Walks)</option>
                    <option value="Heavy">Heavy (Athletics / Workouts)</option>
                  </select>
                </div>
              </div>

              {/* Health conditions */}
              <div className="space-y-3 pt-2">
                <label className="block text-[10px] font-bold text-slate-450 uppercase mb-1">Pre-existing Conditions</label>
                <div className="grid grid-cols-3 gap-3">
                  <button
                    type="button"
                    onClick={() => setIsAsthmatic(!isAsthmatic)}
                    className={`py-2 px-3 rounded-xl border text-xs font-semibold transition ${
                      isAsthmatic
                        ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400'
                        : 'border-slate-850 bg-slate-950 text-slate-400'
                    }`}
                  >
                    Asthma
                  </button>
                  <button
                    type="button"
                    onClick={() => setHasCopd(!hasCopd)}
                    className={`py-2 px-3 rounded-xl border text-xs font-semibold transition ${
                      hasCopd
                        ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400'
                        : 'border-slate-850 bg-slate-950 text-slate-400'
                    }`}
                  >
                    COPD
                  </button>
                  <button
                    type="button"
                    onClick={() => setIsPregnant(!isPregnant)}
                    className={`py-2 px-3 rounded-xl border text-xs font-semibold transition ${
                      isPregnant
                        ? 'border-cyan-500 bg-cyan-950/20 text-cyan-400'
                        : 'border-slate-850 bg-slate-950 text-slate-400'
                    }`}
                  >
                    Pregnant
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-cyan-500 hover:bg-cyan-400 text-slate-950 rounded-xl transition font-bold shadow-lg shadow-cyan-500/10 flex items-center justify-center gap-2"
          >
            {loading ? (
              <span className="w-5 h-5 border-2 border-slate-950 border-t-transparent rounded-full animate-spin" />
            ) : (
              <>
                {isLogin ? 'Sign In' : 'Create Profile & Login'}
                <ChevronRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
