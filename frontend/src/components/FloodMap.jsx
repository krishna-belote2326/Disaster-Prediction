import React, { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { MapPin, Droplets } from 'lucide-react';

const HISTORICAL_FLOODS = [
    { id: 1, name: '1931 Central China Floods', lat: 30.59, lng: 114.30, severity: 10, desc: 'Considered one of the deadliest natural disasters in history. Yangtze and Huai rivers overflowing.' },
    { id: 2, name: '1887 Yellow River Flood', lat: 34.80, lng: 113.30, severity: 9.5, desc: 'Devastating flood in China after dikes were breached.' },
    { id: 3, name: '1953 North Sea Flood', lat: 51.50, lng: 3.50, severity: 8, desc: 'Major coastal flood caused by a heavy storm in the Netherlands, Belgium, and UK.' },
    { id: 4, name: '2010 Pakistan Floods', lat: 28.00, lng: 69.00, severity: 9, desc: 'Heavy monsoon rains flooded the Indus River basin, affecting 20 million people.' },
    { id: 5, name: '1993 Great Mississippi Flood', lat: 38.62, lng: -90.19, severity: 8.5, desc: 'One of the most costly and devastating floods in US history.' },
    { id: 6, name: '2022 Pakistan Floods', lat: 26.00, lng: 68.00, severity: 9, desc: 'Unprecedented monsoon rainfall caused massive flooding across a third of the country.' },
    { id: 7, name: '2021 European Floods', lat: 50.50, lng: 7.00, severity: 7.5, desc: 'Severe flooding across Germany and Belgium due to extreme rainfall.' },
    { id: 8, name: '2013 North India Floods', lat: 30.31, lng: 78.03, severity: 8.5, desc: 'Cloudbursts causing devastating floods and landslides in Uttarakhand.' },
    { id: 9, name: '1974 Bangladesh Flood', lat: 23.68, lng: 90.35, severity: 9, desc: 'Monsoon flooding that inundated half the country and led to widespread famine.' },
    { id: 10, name: '2000 Mozambique Flood', lat: -21.00, lng: 33.00, severity: 8, desc: 'Catastrophic flooding exacerbated by Cyclone Leon-Eline.' },
    { id: 11, name: '2011 Thailand Floods', lat: 13.75, lng: 100.50, severity: 8.5, desc: 'Severe monsoon flooding impacting Bangkok and causing massive economic losses.' },
    { id: 12, name: '1927 Great Mississippi Flood', lat: 33.00, lng: -91.00, severity: 8.5, desc: 'Most destructive river flood in the history of the United States.' }
];

function CursorTracker() {
    const [pos, setPos] = useState({ lat: 0, lng: 0 });
    
    useMapEvents({
        mousemove(e) {
            setPos({ lat: e.latlng.lat, lng: e.latlng.lng });
        }
    });

    return (
        <div className="absolute top-4 right-4 z-[400] bg-slate-900/80 backdrop-blur-md border border-indigo-500/30 p-3 rounded-xl shadow-[0_0_15px_rgba(99,102,241,0.2)] flex items-center gap-3">
            <div className="p-1.5 bg-indigo-500/10 rounded-md">
                <MapPin className="text-indigo-400 w-4 h-4" />
            </div>
            <div className="text-xs font-mono text-slate-300 flex flex-col gap-0.5">
                <div>LAT: <span className="text-indigo-400 font-bold ml-1">{pos.lat.toFixed(4)}°</span></div>
                <div>LNG: <span className="text-indigo-400 font-bold ml-1">{pos.lng.toFixed(4)}°</span></div>
            </div>
        </div>
    );
}

export default function FloodMap() {
    return (
        <div className="w-full max-w-7xl mx-auto mt-12 mb-16 animated-map-container px-4 sm:px-6 lg:px-8" style={{ animation: 'fadeInUp 0.8s ease both' }}>
            <div className="flex items-center gap-4 mb-6">
                <div 
                    className="p-3 rounded-xl border flex items-center justify-center shrink-0" 
                    style={{ background: 'rgba(99, 102, 241, 0.1)', borderColor: 'rgba(99, 102, 241, 0.3)', boxShadow: '0 0 20px rgba(99, 102, 241, 0.15)' }}
                >
                    <Droplets className="w-6 h-6 text-indigo-400" />
                </div>
                <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">Global Flood Hotspots</h2>
                    <p className="text-sm text-slate-400 mt-1">Devastating historical floods and vulnerable basins</p>
                </div>
            </div>

            <div className="w-full h-[550px] rounded-3xl overflow-hidden border border-slate-700/50 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative z-10 group">
                <div className="absolute inset-0 pointer-events-none rounded-3xl border border-indigo-500/20 z-[500] mix-blend-overlay transition-opacity duration-500 group-hover:border-indigo-500/40"></div>
                
                <MapContainer center={[20, 20]} zoom={2.5} style={{ width: '100%', height: '100%' }} minZoom={2}>
                    <TileLayer
                        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    />
                    
                    {HISTORICAL_FLOODS.map((flood) => (
                        <CircleMarker
                            key={flood.id}
                            center={[flood.lat, flood.lng]}
                            pathOptions={{ color: '#818cf8', fillColor: '#4f46e5', fillOpacity: 0.6, weight: 2 }}
                            radius={Math.max(6, (flood.severity - 6) * 5)}
                        >
                            <Popup className="custom-popup-indigo">
                                <div className="font-bold text-slate-800 text-sm mb-1">{flood.name}</div>
                                <div className="text-xs text-slate-600">Severity Metric: <strong className="text-indigo-600 text-sm">{flood.severity}</strong></div>
                                <div className="text-xs text-slate-500 mt-2 italic leading-relaxed">{flood.desc}</div>
                            </Popup>
                        </CircleMarker>
                    ))}

                    <CursorTracker />
                </MapContainer>
            </div>
            
            <style>{`
                .custom-popup-indigo .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95) !important;
                    backdrop-filter: blur(8px);
                    border-radius: 16px !important;
                    border: 1px solid rgba(99, 102, 241, 0.4);
                    box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
                    padding: 2px !important;
                }
                .custom-popup-indigo .leaflet-popup-tip {
                    background: rgba(255, 255, 255, 0.95) !important;
                    box-shadow: none !important;
                }
            `}</style>
        </div>
    );
}
