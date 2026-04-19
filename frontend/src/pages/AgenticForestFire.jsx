import React, { useState, useEffect } from 'react';
import { Flame, MapPin, Search, Activity, ShieldAlert, CheckCircle2, ChevronRight, RefreshCw, Eye } from 'lucide-react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix defaults for Vite/Leaflet
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconUrl: markerIcon,
    iconRetinaUrl: markerIcon2x,
    shadowUrl: markerShadow,
});

function LocationMarker({ lat, lon, setLat, setLon }) {
    useMapEvents({
        click(e) {
            setLat(e.latlng.lat.toFixed(4));
            setLon(e.latlng.lng.toFixed(4));
        },
    });

    return lat && lon ? (
        <Marker position={[lat, lon]} />
    ) : null;
}

export default function AgenticForestFire() {
    const [lat, setLat] = useState('39.7500');
    const [lon, setLon] = useState('-121.8000');
    const [loading, setLoading] = useState(false);
    const [data, setData] = useState(null);
    const [error, setError] = useState('');
    const [currStep, setCurrStep] = useState(0);

    const handleRunAgent = async (e) => {
        e.preventDefault();
        setLoading(true);
        setData(null);
        setError('');
        setCurrStep(0);

        try {
            const token = localStorage.getItem('token');
            const res = await fetch('http://127.0.0.1:5000/api/agent/forestfire', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...(token && { 'Authorization': `Bearer ${token}` })
                },
                body: JSON.stringify({ latitude: lat, longitude: lon })
            });
            const d = await res.json();
            if (!res.ok) throw new Error(d.error || 'Server error');
            setData(d);
            
            if (d.steps && d.steps.length > 0) {
                let s = 1;
                const interval = setInterval(() => {
                    setCurrStep(s);
                    s++;
                    if (s > d.steps.length) clearInterval(interval);
                }, 800);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-6xl mx-auto space-y-6">
            <div className="flex items-center gap-4 mb-8">
                <div className="w-12 h-12 rounded-2xl flex items-center justify-center bg-purple-500/20 border border-purple-500/30">
                    <Activity className="w-6 h-6 text-purple-400" />
                </div>
                <div>
                    <h1 className="text-3xl font-black text-white tracking-tight">Agentic Fire Detection</h1>
                    <p className="text-slate-400">Autonomous workflow orchestration for real-time risk synthesis.</p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="space-y-6">
                    {/* Interactive Map Block */}
                    <div className="p-6 rounded-2xl border border-slate-700/50 bg-slate-800/40 backdrop-blur-md">
                        <h2 className="text-lg font-bold text-white mb-4 flex gap-2"><MapPin className="w-5 h-5 text-purple-400"/> Select Region</h2>
                        <div className="w-full h-64 rounded-xl overflow-hidden border border-slate-700/50 mb-4 z-0">
                            <MapContainer center={[39.75, -121.80]} zoom={6} scrollWheelZoom={true} style={{ height: '100%', width: '100%', zIndex: 0 }}>
                                <TileLayer
                                    url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                                    attribution='Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
                                />
                                <LocationMarker lat={lat} lon={lon} setLat={setLat} setLon={setLon} />
                            </MapContainer>
                        </div>

                        <form onSubmit={handleRunAgent} className="space-y-4 relative z-10">
                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 mb-1">Latitude</label>
                                    <input 
                                        type="number" step="any" required 
                                        value={lat} onChange={e => setLat(e.target.value)}
                                        className="w-full bg-slate-900/50 border border-slate-700/50 rounded-xl px-4 py-2.5 text-white text-sm focus:border-purple-500 focus:ring-1 focus:ring-purple-500 outline-none transition-all"
                                    />
                                </div>
                                <div>
                                    <label className="block text-xs font-semibold text-slate-400 mb-1">Longitude</label>
                                    <input 
                                        type="number" step="any" required 
                                        value={lon} onChange={e => setLon(e.target.value)}
                                        className="w-full bg-slate-900/50 border border-slate-700/50 rounded-xl px-4 py-2.5 text-white text-sm focus:border-purple-500 focus:ring-1 focus:ring-purple-500 outline-none transition-all"
                                    />
                                </div>
                            </div>
                            
                            <button 
                                type="submit" 
                                disabled={loading}
                                className="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-3 px-4 rounded-xl transition-all shadow-lg shadow-purple-500/20 flex items-center justify-center gap-2"
                            >
                                {loading ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Flame className="w-5 h-5" />}
                                {loading ? 'Agent Executing...' : 'Deploy Autonomous Agent'}
                            </button>
                        </form>
                    </div>
                </div>

                <div className="space-y-6 flex flex-col h-full">
                    {error && (
                        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-sm flex gap-2">
                            <ShieldAlert className="w-5 h-5 shrink-0" />
                            {error}
                        </div>
                    )}
                    
                    {data && (
                        <div className="flex-1 p-6 rounded-2xl border border-slate-700/50 bg-slate-800/40 backdrop-blur-md overflow-y-auto max-h-[600px]">
                            <h3 className="font-bold text-white mb-4 flex items-center gap-2"><Activity className="w-5 h-5 text-emerald-400"/> Execution Log</h3>
                            <div className="space-y-3 font-mono text-xs">
                                {data.steps.map((step, idx) => (
                                    <div 
                                        key={idx} 
                                        className={`flex items-start gap-2 p-2 rounded-lg transition-all duration-300 ${idx < currStep ? 'opacity-100 bg-slate-900/50 translate-x-0' : 'opacity-0 -translate-x-4'}`}
                                        style={{ transitionDelay: `${idx * 150}ms` }}
                                    >
                                        <ChevronRight className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" />
                                        <span className="text-emerald-300 break-words whitespace-pre-line">{step.log}</span>
                                    </div>
                                ))}
                                {currStep >= data.steps.length && (
                                    <div className="flex items-center gap-2 p-2 rounded-lg bg-purple-500/10 border border-purple-500/20 animate-pulse mt-4">
                                        <CheckCircle2 className="w-4 h-4 text-purple-400 shrink-0" />
                                        <span className="text-purple-300">Analysis Complete.</span>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {data && currStep >= data.steps.length && (
                <div className="animate-fadeIn mt-8 p-6 rounded-2xl border border-purple-500/30 bg-purple-500/10 backdrop-blur-md shadow-[0_0_40px_rgba(168,85,247,0.1)]">
                    <h2 className="text-xl font-bold text-white mb-4 flex gap-2 items-center"><Eye className="w-6 h-6 text-purple-400"/> Prediction Result</h2>
                    
                    <div className="flex flex-col md:flex-row gap-6">
                        <div className="flex-1 bg-slate-900/60 rounded-xl p-5 border border-slate-700/50">
                            <p className="text-slate-300 leading-relaxed text-sm whitespace-pre-line">
                                {data.final_analysis}
                            </p>
                        </div>
                        {data && (
                           <div className="md:w-1/3 rounded-xl overflow-hidden border border-slate-700/50 bg-slate-900 flex flex-col min-h-[250px]">
                               <div className="bg-slate-800 p-2 text-center text-xs font-bold text-slate-400 uppercase tracking-widest border-b border-slate-700">Surrounding Forest Area Extract</div>
                               <div className="flex-1 shrink-0 bg-cover bg-center relative z-0">
                                   <MapContainer center={[lat, lon]} zoom={13} zoomControl={false} dragging={false} scrollWheelZoom={false} doubleClickZoom={false} style={{ height: '100%', width: '100%', zIndex: 0 }}>
                                       <TileLayer url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}" />
                                   </MapContainer>
                               </div>
                           </div> 
                        )}
                    </div>
                </div>
            )}
            <style>{`
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(10px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                .animate-fadeIn {
                    animation: fadeIn 0.6s ease-out forwards;
                }
                .leaflet-container {
                    background: #1e293b;
                    border-radius: 12px;
                }
            `}</style>
        </div>
    );
}
