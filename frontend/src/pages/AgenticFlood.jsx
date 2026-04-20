import React, { useState, useRef, useEffect } from 'react';
import {
    Search, MapPin, Droplets, Wind, Thermometer, Activity,
    CheckCircle2, AlertTriangle, Loader2, Mail, CloudRain,
    ChevronRight, RefreshCw, Gauge, Zap, BarChart3
} from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png';
import markerIcon   from 'leaflet/dist/images/marker-icon.png';
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({ iconUrl: markerIcon, iconRetinaUrl: markerIcon2x, shadowUrl: markerShadow });

// ─── Helpers ─────────────────────────────────────────────────────────────────
const RISK_CONFIG = {
    'Low':       { color: '#10b981', glow: '#10b98133', bg: 'rgba(16,185,129,0.08)',  border: 'rgba(16,185,129,0.3)',  emoji: '🟢' },
    'Moderate':  { color: '#f59e0b', glow: '#f59e0b33', bg: 'rgba(245,158,11,0.08)', border: 'rgba(245,158,11,0.3)', emoji: '🟡' },
    'High':      { color: '#f97316', glow: '#f9731633', bg: 'rgba(249,115,22,0.08)', border: 'rgba(249,115,22,0.3)', emoji: '🟠' },
    'Very High': { color: '#ef4444', glow: '#ef444433', bg: 'rgba(239,68,68,0.08)',  border: 'rgba(239,68,68,0.3)',  emoji: '🔴' },
};

const POPULAR_CITIES = [
    'Mumbai', 'Chennai', 'Kolkata', 'Dhaka', 'Bangkok',
    'Jakarta', 'New Orleans', 'Miami', 'Venice', 'Amsterdam',
];

// Animated ring around risk gauge
function RiskGauge({ probability, riskLevel }) {
    const r   = 72;
    const circ = 2 * Math.PI * r;
    const fill = circ * probability;
    const cfg  = RISK_CONFIG[riskLevel] || RISK_CONFIG['Low'];
    return (
        <div className="relative flex items-center justify-center" style={{ width: 180, height: 180 }}>
            <svg width="180" height="180" style={{ transform: 'rotate(-90deg)', filter: `drop-shadow(0 0 14px ${cfg.color}55)` }}>
                <circle cx="90" cy="90" r={r} fill="none" stroke="#1e293b" strokeWidth="12" />
                <circle cx="90" cy="90" r={r} fill="none" stroke={cfg.color} strokeWidth="12"
                    strokeLinecap="round" strokeDasharray={circ} strokeDashoffset={circ - fill}
                    style={{ transition: 'stroke-dashoffset 1.4s cubic-bezier(0.4,0,0.2,1)' }} />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-4xl font-black text-white">{Math.round(probability * 100)}<span className="text-sm text-slate-400">%</span></span>
                <span className="text-xs text-slate-400 font-bold tracking-widest uppercase mt-0.5">Flood Risk</span>
            </div>
        </div>
    );
}

// Step item in the agentic log
function StepItem({ step, visible }) {
    const icons = {
        ok:   <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />,
        warn: <AlertTriangle className="w-4 h-4 text-yellow-400 shrink-0" />,
        error:<AlertTriangle className="w-4 h-4 text-red-400 shrink-0" />,
    };
    const colors = { ok: 'text-emerald-300', warn: 'text-yellow-300', error: 'text-red-300' };
    return (
        <div className={`flex items-start gap-3 p-3 rounded-xl transition-all duration-500
            ${visible ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-6'}`}
            style={{ background: 'rgba(15,23,42,0.6)', border: '1px solid rgba(100,116,139,0.15)' }}>
            {icons[step.status] || icons.ok}
            <div>
                <p className="text-xs font-bold text-slate-300 mb-0.5">{step.name}</p>
                <p className={`text-xs font-mono ${colors[step.status] || colors.ok} leading-relaxed`}>{step.detail}</p>
            </div>
        </div>
    );
}

// Mini bar chart for 7-day river forecast
function RiverChart({ dates, values, maxes }) {
    if (!dates || !dates.length) return null;
    const globalMax = Math.max(...maxes.map(m => m || 0), ...values.map(v => v || 0), 0.1);
    return (
        <div>
            <p className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-3">7-Day River Discharge Forecast (m³/s)</p>
            <div className="flex items-end gap-1.5 h-16">
                {values.map((v, i) => {
                    const safeV = v != null ? v : 0;
                    const pct = (safeV / globalMax) * 100;
                    const isSevere = pct > 75;
                    const day = dates[i] ? new Date(dates[i]).toLocaleDateString('en', { weekday: 'short' }) : '';
                    return (
                        <div key={i} className="flex-1 flex flex-col items-center gap-1 group relative">
                            <div className="absolute -top-7 opacity-0 group-hover:opacity-100 bg-slate-800 text-white text-[10px] px-2 py-1 rounded transition-opacity whitespace-nowrap z-10 pointer-events-none">
                                {safeV.toFixed(1)} m³/s
                            </div>
                            <div className="w-full rounded-t-sm transition-all duration-700"
                                style={{ height: `${Math.max(4, pct)}%`, background: isSevere ? `rgba(239,68,68,${0.4 + pct / 150})` : `rgba(99,165,250,${0.3 + pct / 150})`, minHeight: 4 }} />
                            <span className="text-[9px] text-slate-500 font-mono">{day}</span>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}

// ─── Main Component ──────────────────────────────────────────────────────────
export default function AgenticFlood() {
    const [city,       setCity]       = useState('');
    const [loading,    setLoading]    = useState(false);
    const [result,     setResult]     = useState(null);
    const [error,      setError]      = useState('');
    const [visibleSteps, setVisible]  = useState(0);
    const [mounted,    setMounted]    = useState(false);
    const inputRef = useRef(null);

    useEffect(() => { setMounted(true); inputRef.current?.focus(); }, []);

    // Reveal steps one by one when result arrives
    useEffect(() => {
        if (!result?.steps?.length) return;
        setVisible(0);
        let i = 0;
        const iv = setInterval(() => {
            i += 1;
            setVisible(i);
            if (i >= result.steps.length) clearInterval(iv);
        }, 500);
        return () => clearInterval(iv);
    }, [result]);

    const handleAnalyze = async (cityName) => {
        const q = (cityName || city).trim();
        if (!q) return;
        setCity(q);
        setLoading(true);
        setResult(null);
        setError('');
        setVisible(0);
        try {
            const res = await fetch('http://127.0.0.1:5000/api/flood/location', {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify({ city: q }),
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Server error');
            setResult(data);
        } catch (e) {
            setError(e.message);
        } finally {
            setLoading(false);
        }
    };

    const risk = result?.prediction?.risk_level;
    const cfg  = RISK_CONFIG[risk] || {};
    const geo  = result?.geo;
    const hydro  = result?.hydro;

    return (
        <div className="max-w-6xl mx-auto space-y-8"
            style={{ opacity: mounted ? 1 : 0, transition: 'opacity 0.5s ease' }}>

            {/* ── Header ── */}
            <div className="flex items-center gap-4">
                <div className="w-14 h-14 rounded-2xl flex items-center justify-center"
                    style={{ background: 'linear-gradient(135deg,rgba(99,165,250,0.25),rgba(59,130,246,0.15))',
                             border: '1px solid rgba(99,165,250,0.3)',
                             boxShadow: '0 0 30px rgba(99,165,250,0.2)' }}>
                    <Droplets className="w-7 h-7 text-blue-400" />
                </div>
                <div>
                    <h1 className="text-3xl font-black text-white tracking-tight">Agentic Flood Intelligence</h1>
                    <p className="text-slate-400 text-sm mt-0.5">
                        Real-time weather data · AI flood prediction · Auto email alert
                    </p>
                </div>
                <div className="ml-auto flex items-center gap-2 px-4 py-2 rounded-full text-xs font-bold"
                    style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.2)', color: '#10b981' }}>
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse inline-block" />
                    GloFAS Pretrained Hydrology
                </div>
            </div>

            {/* ── Search Bar ── */}
            <div className="relative" style={{ animation: 'slideDown 0.5s ease both' }}>
                <div className="flex gap-3">
                    <div className="flex-1 relative">
                        <MapPin className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-blue-400 pointer-events-none" />
                        <input
                            ref={inputRef}
                            type="text"
                            placeholder="Enter any city name (e.g. Mumbai, Dhaka, New Orleans…)"
                            value={city}
                            onChange={e => setCity(e.target.value)}
                            onKeyDown={e => e.key === 'Enter' && handleAnalyze()}
                            disabled={loading}
                            className="w-full pl-12 pr-6 py-4 rounded-2xl text-white placeholder-slate-500 text-base outline-none transition-all duration-300 disabled:opacity-50"
                            style={{
                                background: 'linear-gradient(145deg,rgba(15,23,42,0.9),rgba(30,41,59,0.7))',
                                border: '1.5px solid rgba(99,165,250,0.3)',
                                boxShadow: '0 0 0 0 rgba(99,165,250,0)',
                            }}
                            onFocus={e => { e.target.style.borderColor='rgba(99,165,250,0.7)'; e.target.style.boxShadow='0 0 20px rgba(99,165,250,0.15)'; }}
                            onBlur={e  => { e.target.style.borderColor='rgba(99,165,250,0.3)'; e.target.style.boxShadow='none'; }}
                        />
                    </div>
                    <button
                        onClick={() => handleAnalyze()}
                        disabled={loading || !city.trim()}
                        className="flex items-center gap-2 px-8 py-4 rounded-2xl text-white font-bold text-sm transition-all duration-300 disabled:opacity-40 disabled:cursor-not-allowed"
                        style={{
                            background: loading ? 'rgba(99,102,241,0.4)' : 'linear-gradient(135deg,#6366f1,#8b5cf6)',
                            boxShadow: loading ? 'none' : '0 0 24px rgba(99,102,241,0.4)',
                            border: '1px solid rgba(129,140,248,0.4)',
                        }}>
                        {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Search className="w-5 h-5" />}
                        {loading ? 'Analyzing…' : 'Analyze'}
                    </button>
                </div>

                {/* Popular cities */}
                <div className="flex flex-wrap gap-2 mt-3">
                    <span className="text-xs text-slate-500 self-center font-semibold">Quick:</span>
                    {POPULAR_CITIES.map(c => (
                        <button key={c} onClick={() => handleAnalyze(c)}
                            disabled={loading}
                            className="text-xs px-3 py-1.5 rounded-full font-semibold transition-all duration-200 hover:text-blue-300 disabled:opacity-40"
                            style={{ background: 'rgba(99,165,250,0.06)', border: '1px solid rgba(99,165,250,0.15)', color: '#94a3b8' }}>
                            {c}
                        </button>
                    ))}
                </div>
            </div>

            {/* ── Error ── */}
            {error && (
                <div className="flex items-start gap-3 p-4 rounded-2xl text-sm"
                    style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.25)', color: '#f87171', animation: 'slideDown 0.3s ease both' }}>
                    <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5" />
                    <span>{error}</span>
                </div>
            )}

            {/* ── Loading skeleton ── */}
            {loading && (
                <div className="grid lg:grid-cols-2 gap-6">
                    {[1, 2].map(i => (
                        <div key={i} className="rounded-2xl p-6 animate-pulse"
                            style={{ background: 'rgba(30,41,59,0.5)', border: '1px solid rgba(100,116,139,0.15)', height: 300 }}>
                            <div className="h-4 w-1/3 rounded bg-slate-700 mb-4" />
                            <div className="space-y-3">
                                {[1,2,3,4].map(j => <div key={j} className="h-3 rounded bg-slate-800" style={{ width: `${60+j*8}%` }} />)}
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* ── Results ── */}
            {result && !loading && (
                <div style={{ animation: 'slideDown 0.5s ease both' }}>
                    <div className="grid lg:grid-cols-2 gap-6">

                        {/* LEFT: Agent execution log */}
                        <div className="rounded-2xl overflow-hidden"
                            style={{ background: 'linear-gradient(145deg,rgba(15,23,42,0.9),rgba(10,16,35,0.95))',
                                     border: '1px solid rgba(99,165,250,0.15)',
                                     boxShadow: '0 0 40px rgba(99,165,250,0.05)' }}>
                            <div className="h-0.5 w-full" style={{ background: 'linear-gradient(90deg,transparent,rgba(99,165,250,0.7),transparent)' }} />
                            <div className="p-6">
                                <h2 className="text-xs font-black text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                                    <Activity className="w-4 h-4 text-blue-400" /> Agent Execution Log
                                </h2>
                                <div className="space-y-3">
                                    {result.steps.map((s, i) => (
                                        <StepItem key={i} step={s} visible={i < visibleSteps} />
                                    ))}
                                </div>

                                {/* Alert status */}
                                {result.alert_status === 'sent' && visibleSteps >= result.steps.length && (
                                    <div className="mt-4 flex items-center gap-2 p-3 rounded-xl text-xs font-semibold"
                                        style={{ background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.2)', color: '#10b981', animation: 'slideDown 0.4s ease both' }}>
                                        <Mail className="w-4 h-4" />
                                        Alert email delivered to krishnabelote@gmail.com
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* RIGHT: Risk result */}
                        <div className="rounded-2xl overflow-hidden"
                            style={{ background: 'linear-gradient(145deg,rgba(20,28,50,0.95),rgba(10,16,35,0.98))',
                                     border: `1px solid ${cfg.border || 'rgba(99,165,250,0.15)'}`,
                                     boxShadow: `0 0 50px ${cfg.glow || 'rgba(99,165,250,0.05)'}` }}>
                            <div className="h-0.5 w-full transition-all duration-700"
                                style={{ background: `linear-gradient(90deg,transparent,${cfg.color || '#60a5fa'},transparent)` }} />

                            <div className="p-6 flex flex-col items-center text-center gap-4">
                                {/* Location */}
                                <div className="w-full text-left">
                                    <p className="text-xs text-slate-500 font-semibold uppercase tracking-widest">Location</p>
                                    <p className="text-white font-bold text-lg leading-tight mt-1">{geo?.display_name}</p>
                                    <p className="text-slate-500 text-xs mt-0.5">
                                        {geo?.lat?.toFixed(4)}°N · {geo?.lon?.toFixed(4)}°E · {geo?.elevation}m elevation
                                    </p>
                                </div>

                                {/* Risk gauge */}
                                <RiskGauge probability={result.prediction.probability} riskLevel={risk} />

                                {/* Risk badge */}
                                <div className="w-full py-4 rounded-2xl text-center"
                                    style={{ background: cfg.bg, border: `1.5px solid ${cfg.border}`, boxShadow: `0 0 20px ${cfg.glow}` }}>
                                    <p className="text-xs font-bold uppercase tracking-widest opacity-60 mb-1" style={{ color: cfg.color }}>Risk Level</p>
                                    <p className="text-4xl font-black" style={{ color: cfg.color }}>{risk}</p>
                                    <p className="text-sm text-slate-400 mt-1">{result.prediction.label}</p>
                                </div>

                                {/* Hydrology stats mapped to strings provided by the new agent */}
                                {hydro && result.features && (
                                    <div className="w-full grid grid-cols-2 gap-3 mt-4">
                                        {Object.entries(result.features).map(([label, val]) => (
                                            <div key={label} className="flex flex-col items-center gap-1 p-3 rounded-xl"
                                                style={{ background: 'rgba(15,23,42,0.7)', border: '1px solid rgba(100,116,139,0.15)' }}>
                                                <span className="text-sm font-black text-white">{val}</span>
                                                <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">{label}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>

                    {/* ── Bottom row: Chart + Map ── */}
                    {geo && (
                        <div className="grid lg:grid-cols-2 gap-6 mt-6">

                            {/* River Discharge Chart & Copernicus Info */}
                            <div className="rounded-2xl p-6"
                                style={{ background: 'linear-gradient(145deg,rgba(15,23,42,0.9),rgba(10,16,35,0.95))',
                                         border: '1px solid rgba(99,165,250,0.12)' }}>
                                <h2 className="text-xs font-black text-slate-400 uppercase tracking-widest mb-5 flex items-center gap-2">
                                    <BarChart3 className="w-4 h-4 text-blue-400" /> Hydrological Analysis
                                </h2>
                                
                                {hydro && hydro.dates.length > 0 ? (
                                    <RiverChart dates={hydro.dates} values={hydro.discharges} maxes={hydro.maxes} />
                                ) : (
                                    <p className="text-slate-500 text-sm italic">No major river discharge registered near this coordinate.</p>
                                )}

                                <div className="mt-8 space-y-3 p-4 rounded-xl" style={{ background: 'rgba(99,165,250,0.05)', border: '1px solid rgba(99,165,250,0.1)' }}>
                                    <p className="text-xs font-bold text-slate-400 uppercase tracking-widest">Model Information</p>
                                    <p className="text-sm text-slate-300 leading-relaxed">
                                        This flood intelligence is powered by <span className="font-bold text-white">GloFAS</span> (Global Flood Awareness System), 
                                        provided by the European Copernicus Emergency Management Service.
                                    </p>
                                    <p className="text-xs text-slate-400 leading-relaxed">
                                        Instead of abstract mapping, it utilizes the advanced <span className="font-mono text-emerald-400">LISFLOOD</span> hydrological routing engine to predict exact cubic meter per second (m³/s) overflow across thousands of global catchments and dams.
                                    </p>
                                </div>
                            </div>

                            {/* Interactive map */}
                            <div className="rounded-2xl overflow-hidden"
                                style={{ border: '1px solid rgba(99,165,250,0.15)',
                                         boxShadow: '0 0 30px rgba(99,165,250,0.06)', minHeight: 320 }}>
                                <div className="bg-slate-900/80 px-4 py-2.5 flex items-center gap-2"
                                    style={{ borderBottom: '1px solid rgba(100,116,139,0.15)' }}>
                                    <MapPin className="w-4 h-4 text-blue-400" />
                                    <span className="text-xs font-bold text-slate-300">{geo.city} — Satellite View</span>
                                    <span className="ml-auto text-xs text-slate-500">
                                        {geo.lat?.toFixed(4)}, {geo.lon?.toFixed(4)}
                                    </span>
                                </div>
                                <div style={{ height: 280 }}>
                                    <MapContainer center={[geo.lat, geo.lon]} zoom={10}
                                        zoomControl={true} scrollWheelZoom={false}
                                        style={{ height: '100%', width: '100%' }}>
                                        <TileLayer
                                            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                                            attribution='Tiles &copy; Esri'
                                        />
                                        <Marker position={[geo.lat, geo.lon]}>
                                            <Popup>
                                                <strong>{geo.display_name}</strong><br />
                                                Risk: <span style={{ color: cfg.color }}>{risk}</span><br />
                                                Probability: {Math.round(result.prediction.probability * 100)}%
                                            </Popup>
                                        </Marker>
                                    </MapContainer>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Re-analyze button */}
                    <div className="flex justify-center mt-6">
                        <button onClick={() => handleAnalyze()}
                            className="flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-bold text-slate-300 transition-all duration-200 hover:text-white"
                            style={{ background: 'rgba(99,165,250,0.06)', border: '1px solid rgba(99,165,250,0.2)' }}>
                            <RefreshCw className="w-4 h-4" /> Re-analyze with Latest Data
                        </button>
                    </div>
                </div>
            )}

            <style>{`
                @keyframes slideDown {
                    from { opacity:0; transform:translateY(-12px); }
                    to   { opacity:1; transform:translateY(0); }
                }
                .leaflet-container { background: #1e293b; }
            `}</style>
        </div>
    );
}
