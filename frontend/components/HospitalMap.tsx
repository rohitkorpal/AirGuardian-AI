'use client';

import React, { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import api, { HospitalResponse } from '../services/api';
import { RefreshCw, MapPin } from 'lucide-react';

// Setup default marker icon fixes for Leaflet in Next.js
// Without this, the markers do not display correctly due to path resolution issues
const defaultIcon = L.icon({
  iconUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const hospitalIcon = L.icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const safeZoneIcon = L.icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-green.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

interface HospitalMapProps {
  centerLat: number;
  centerLon: number;
}

export default function HospitalMap({ centerLat, centerLon }: HospitalMapProps) {
  const [hospitals, setHospitals] = useState<HospitalResponse[]>([]);
  const [loading, setLoading] = useState(true);

  // Delhi Mock Safe Zones and clean air shelters
  const SAFE_ZONES = [
    { name: "Central Park Clean Air Shelter", lat: 28.6304, lon: 77.2177, type: "Safe Zone" },
    { name: "Lodhi Gardens Green Zone", lat: 28.5933, lon: 77.2189, type: "Safe Zone" },
    { name: "Siri Fort Indoor Clean Air Shelter", lat: 28.5524, lon: 77.2215, type: "Safe Zone" },
  ];

  useEffect(() => {
    const fetchHospitals = async () => {
      try {
        const res = await api.get<HospitalResponse[]>(`/hospitals?lat=${centerLat}&lon=${centerLon}&radius_km=10.0`);
        setHospitals(res.data);
      } catch (e) {
        console.error("Failed to load hospitals for map", e);
      } finally {
        setLoading(false);
      }
    };
    fetchHospitals();
  }, [centerLat, centerLon]);

  if (loading) {
    return (
      <div className="h-full bg-slate-900 flex flex-col items-center justify-center text-slate-400 gap-3 border border-slate-800 rounded-3xl">
        <RefreshCw className="w-8 h-8 animate-spin text-cyan-400" />
        <p className="text-xs font-mono">Loading medical geospatial data...</p>
      </div>
    );
  }

  return (
    <div className="h-full w-full rounded-3xl overflow-hidden border border-slate-800 shadow-xl relative z-0">
      <MapContainer
        center={[centerLat, centerLon]}
        zoom={13}
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        />

        {/* User position marker */}
        <Marker position={[centerLat, centerLon]} icon={defaultIcon}>
          <Popup>
            <div className="text-slate-900 font-bold p-1">
              📍 Current Search Center (Delhi)
            </div>
          </Popup>
        </Marker>

        {/* Radius circle indicator */}
        <Circle
          center={[centerLat, centerLon]}
          radius={5000} // 5 km
          pathOptions={{ color: '#22d3ee', weight: 1.5, fillColor: '#22d3ee', fillOpacity: 0.05 }}
        />

        {/* Hospital pins */}
        {hospitals.map((hosp) => (
          <Marker
            key={hosp.id}
            position={[hosp.location.lat, hosp.location.lon]}
            icon={hospitalIcon}
          >
            <Popup>
              <div className="text-slate-900 p-2 space-y-1.5 max-w-[200px]">
                <h4 className="font-extrabold text-sm">{hosp.name}</h4>
                <p className="text-[10px] text-slate-655">{hosp.address}</p>
                <p className="text-[10px] font-bold text-rose-600">📞 Phone: {hosp.contact_number}</p>
                <div className="flex flex-wrap gap-1 mt-1">
                  {hosp.facilities.map((fac, idx) => (
                    <span key={idx} className="bg-slate-100 text-slate-700 text-[8px] font-bold px-1.5 py-0.5 rounded">
                      {fac}
                    </span>
                  ))}
                </div>
              </div>
            </Popup>
          </Marker>
        ))}

        {/* Safe Zone pins */}
        {SAFE_ZONES.map((zone, idx) => (
          <Marker
            key={`zone_${idx}`}
            position={[zone.lat, zone.lon]}
            icon={safeZoneIcon}
          >
            <Popup>
              <div className="text-slate-900 p-2 max-w-[200px] space-y-1">
                <h4 className="font-extrabold text-sm text-emerald-700 flex items-center gap-1">
                  🌿 {zone.name}
                </h4>
                <p className="text-[10px] text-slate-600">HEPA-Filtered clean air indoor center and public shelter zone.</p>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
