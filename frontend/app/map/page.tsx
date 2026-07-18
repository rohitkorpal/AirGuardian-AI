'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import dynamic from 'next/dynamic';
import { ArrowLeft, MapPin, RefreshCw, Phone, Shield, Crosshair } from 'lucide-react';
import api, { HospitalResponse } from '../../services/api';
import { toast } from 'sonner';

// Dynamically load the Leaflet Map container with SSR disabled to prevent Node compile failure
const HospitalMap = dynamic(() => import('../../components/HospitalMap'), {
  ssr: false,
  loading: () => (
    <div className="h-full bg-slate-900 flex flex-col items-center justify-center text-slate-400 gap-3 border border-slate-800 rounded-3xl">
      <RefreshCw className="w-8 h-8 animate-spin text-cyan-400" />
      <p className="text-xs font-mono">Initializing Map Engines...</p>
    </div>
  ),
});

export default function MapPage() {
  const [hospitals, setHospitals] = useState<HospitalResponse[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Center coordinates (Connaught Place, Delhi)
  const lat = 28.6139;
  const lon = 77.2090;

  useEffect(() => {
    const loadHospitals = async () => {
      try {
        const res = await api.get<HospitalResponse[]>(`/hospitals?lat=${lat}&lon=${lon}&radius_km=10.0`);
        setHospitals(res.data);
      } catch (err: any) {
        toast.error("Could not fetch hospital markers. Using mock data.");
        // Fallback mock lists
        setHospitals([
          {
            id: "hosp_0",
            name: "All India Institute of Medical Sciences (AIIMS)",
            address: "Ansari Nagar, New Delhi",
            contact_number: "+91-11-26588500",
            facilities: ["ICU", "Ventilator", "Emergency", "Trauma Center", "Pulmonology"],
            distance_km: 1.2,
            location: { lat: 28.5672, lon: 77.2100 }
          },
          {
            id: "hosp_1",
            name: "Dr. Ram Manohar Lohia Hospital (RML)",
            address: "Baba Kharak Singh Marg, Connaught Place, New Delhi",
            contact_number: "+91-11-23365525",
            facilities: ["ICU", "Emergency", "Cardiology", "Burn Unit"],
            distance_km: 2.4,
            location: { lat: 28.6253, lon: 77.2016 }
          }
        ]);
      } finally {
        setLoading(false);
      }
    };
    loadHospitals();
  }, []);

  return (
    <div className="relative h-screen bg-slate-950 text-slate-100 flex flex-col justify-between selection:bg-cyan-500 selection:text-slate-900 overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-[10%] left-[10%] w-[35%] h-[35%] rounded-full bg-indigo-950/10 blur-[130px] pointer-events-none" />

      {/* Header */}
      <header className="w-full border-b border-slate-900 bg-slate-950/20 backdrop-blur-md px-6 py-4 flex items-center justify-between z-10">
        <div className="flex items-center gap-3">
          <Link href="/" className="p-2 border border-slate-800 hover:border-slate-700 bg-slate-900/50 rounded-xl transition text-slate-400 hover:text-slate-200">
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div className="flex items-center gap-2">
            <div className="p-2 bg-indigo-500/10 border border-indigo-500/20 rounded-xl text-indigo-400">
              <MapPin className="w-5 h-5 animate-bounce" />
            </div>
            <div>
              <h1 className="font-extrabold text-sm tracking-tight">Geospatial Clean Air Map</h1>
              <p className="text-[9px] text-slate-500 font-mono">Geospatial ES Indices</p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono bg-slate-900/80 border border-slate-850 px-3 py-1.5 rounded-full text-slate-400">
            Delhi Center: Connaught Place
          </span>
        </div>
      </header>

      {/* Core Map Interface */}
      <div className="flex-1 w-full max-w-7xl mx-auto flex flex-col md:flex-row overflow-hidden z-10">
        
        {/* Left Side: Medical list panel (320px) */}
        <div className="w-full md:w-80 flex-shrink-0 bg-slate-950/40 border-r border-slate-900/60 p-6 overflow-y-auto flex flex-col justify-between gap-6 h-full order-2 md:order-1">
          <div className="space-y-6">
            <div>
              <h3 className="text-xs font-bold text-slate-350 uppercase tracking-widest font-mono border-b border-slate-850 pb-3 flex items-center gap-2">
                🏥 Nearby Medical Centers
              </h3>
              <p className="text-[10px] text-slate-500 mt-1 leading-relaxed">
                Ranked by proximity to Connaught Place using Elasticsearch radial distance search.
              </p>
            </div>

            {loading ? (
              <div className="flex items-center justify-center py-10">
                <RefreshCw className="w-6 h-6 animate-spin text-cyan-400" />
              </div>
            ) : (
              <div className="space-y-4">
                {hospitals.map((hosp) => (
                  <div key={hosp.id} className="bg-slate-900/40 hover:bg-slate-900/80 border border-slate-850 hover:border-cyan-500/20 rounded-2xl p-4 transition duration-200">
                    <h4 className="text-xs font-bold text-slate-200 leading-snug">{hosp.name}</h4>
                    <p className="text-[10px] text-slate-500 mt-1 leading-relaxed">{hosp.address}</p>
                    
                    <div className="flex items-center gap-1.5 text-[10px] text-cyan-400 font-mono mt-3">
                      <Crosshair className="w-3.5 h-3.5" /> Proximity: {hosp.distance_km} km
                    </div>
                    
                    <div className="flex items-center gap-1.5 text-[10px] text-rose-400 font-mono mt-1.5">
                      <Phone className="w-3.5 h-3.5" /> Call: {hosp.contact_number}
                    </div>

                    <div className="flex flex-wrap gap-1.5 mt-3">
                      {hosp.facilities.map((fac, idx) => (
                        <span key={idx} className="text-[8px] font-bold bg-slate-950 border border-slate-850 text-slate-400 px-1.5 py-0.5 rounded-full">
                          {fac}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Map legend */}
          <div className="p-4 bg-slate-950/60 border border-slate-850 rounded-2xl space-y-2">
            <h4 className="text-[10px] font-bold uppercase tracking-wider font-mono text-slate-400">Map Indicators</h4>
            <div className="space-y-1.5 text-[10px]">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-red-500 block" />
                <span className="text-slate-400">Delhi Medical Center (Pulmonary ICU)</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-green-500 block" />
                <span className="text-slate-400">HEPA Safe Zone / clean air shelter</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 block" />
                <span className="text-slate-400">Your Current Search Pin</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Side: Map viewport (flex-1) */}
        <div className="flex-1 p-6 h-[40vh] md:h-full order-1 md:order-2">
          <HospitalMap centerLat={lat} centerLon={lon} />
        </div>

      </div>
    </div>
  );
}
