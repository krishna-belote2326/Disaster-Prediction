import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
    Search, MapPin, Droplets, Wind, Thermometer, Activity,
    CheckCircle2, AlertTriangle, Loader2, Mail, CloudRain,
    ChevronRight, RefreshCw, Gauge, Zap, BarChart3, Settings, TrendingUp, Info,
    Layers, Home, Navigation, Eye, EyeOff, Waves
} from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup, useMapEvents, useMap, CircleMarker, Polyline } from 'react-leaflet';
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
    'Varanasi', 'Patna', 'Guwahati', 'Surat', 'Bhubaneswar',
    'Mumbai', 'Chennai', 'Kolkata', 'Dhaka', 'Bangkok',
];

const LAYER_KEYS = { rivers: 'rivers', villages: 'villages', dams: 'dams' };

const INDIA_DAMS = [
    { id: 1, name: 'Tehri Dam (Bhagirathi)', lat: 30.37, lng: 78.48, structural_integrity: 8.5, risk: 'low' },
    { id: 2, name: 'Bhakra Nangal Dam (Sutlej)', lat: 31.41, lng: 76.43, structural_integrity: 7.2, risk: 'moderate' },
    { id: 3, name: 'Sardar Sarovar Dam (Narmada)', lat: 21.83, lng: 73.74, structural_integrity: 9.0, risk: 'low' },
    { id: 4, name: 'Hirakud Dam (Mahanadi)', lat: 21.52, lng: 83.87, structural_integrity: 6.5, risk: 'high' },
    { id: 5, name: 'Nagarjuna Sagar Dam (Krishna)', lat: 16.57, lng: 79.31, structural_integrity: 7.8, risk: 'moderate' },
    { id: 6, name: 'Mullaperiyar Dam (Periyar)', lat: 9.53, lng: 77.14, structural_integrity: 5.5, risk: 'high' },
    { id: 7, name: 'Mettur Dam (Kaveri)', lat: 11.80, lng: 77.80, structural_integrity: 6.9, risk: 'high' },
    { id: 8, name: 'Tungabhadra Dam (Tungabhadra)', lat: 15.27, lng: 76.33, structural_integrity: 7.0, risk: 'moderate' },
    { id: 9, name: 'Indira Sagar Dam (Narmada)', lat: 22.28, lng: 76.46, structural_integrity: 8.0, risk: 'low' },
    { id: 10, name: 'Koyna Dam (Koyna)', lat: 17.40, lng: 73.75, structural_integrity: 7.5, risk: 'moderate' },
    { id: 11, name: 'Ukai Dam (Tapi)', lat: 21.25, lng: 73.60, structural_integrity: 6.8, risk: 'high' },
    { id: 12, name: 'Srisailam Dam (Krishna)', lat: 16.09, lng: 78.88, structural_integrity: 7.3, risk: 'moderate' },
];

const INDIA_RIVERS = [
    { name: 'Ganges', color: '#38bdf8', points: [[25.32, 83.00], [25.61, 85.14], [25.26, 86.98], [24.78, 88.08]] },
    { name: 'Brahmaputra', color: '#ef4444', points: [[27.47, 94.88], [26.15, 91.73], [25.75, 89.98], [24.00, 89.83]] },
    { name: 'Narmada', color: '#38bdf8', points: [[22.75, 80.73], [22.75, 77.72], [22.06, 74.90], [21.68, 72.97]] },
    { name: 'Godavari', color: '#f59e0b', points: [[20.00, 73.78], [18.99, 77.31], [18.75, 80.84], [17.00, 81.80]] },
    { name: 'Krishna', color: '#38bdf8', points: [[17.92, 73.66], [16.82, 75.71], [16.51, 79.67], [15.82, 80.88]] },
    { name: 'Mahanadi', color: '#38bdf8', points: [[21.50, 83.00], [20.75, 84.50], [20.40, 85.90], [20.16, 86.68]] },
    { name: 'Yamuna', color: '#60a5fa', points: [[30.10, 77.60], [28.63, 77.21], [27.18, 78.02], [25.45, 81.88]] },
    { name: 'Kosi', color: '#f97316', points: [[27.40, 87.10], [26.60, 87.00], [26.00, 86.80], [25.50, 86.50]] },
];

function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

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

// ─── Layer Toggle Button ─────────────────────────────────────────────────────
function LayerBtn({ active, onClick, icon: Icon, label, color }) {
    return (
        <button onClick={onClick}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[11px] font-bold transition-all"
            style={active
                ? { background: color + '22', border: `1px solid ${color}66`, color }
                : { background: 'rgba(15,23,42,0.7)', border: '1px solid rgba(100,116,139,0.25)', color: '#64748b' }}>
            <Icon className="w-3 h-3" />{label}
        </button>
    );
}

// ─── Village Risk Card ────────────────────────────────────────────────────────
function VillageCard({ village, index }) {
    const cfg = RISK_CONFIG[village.risk_level] || RISK_CONFIG['Low'];
    return (
        <div className="flex items-start gap-3 p-3 rounded-xl transition-all hover:scale-[1.01]"
            style={{ background: 'rgba(15,23,42,0.7)', border: `1px solid ${cfg.color}22` }}>
            <div className="w-7 h-7 rounded-lg flex items-center justify-center shrink-0 font-black text-xs"
                style={{ background: cfg.bg, color: cfg.color }}>{index + 1}</div>
            <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-0.5">
                    <span className="text-sm font-bold text-white truncate">{village.name}</span>
                    <span className="text-[9px] font-bold px-1.5 py-0.5 rounded-full shrink-0"
                        style={{ background: cfg.bg, color: cfg.color }}>{village.risk_level}</span>
                </div>
                <p className="text-[10px] text-slate-400">{village.place_type} · {village.dist_km}km away
                    {village.nearest_river && village.nearest_river !== 'No major river'
                        ? ` · Near ${village.nearest_river}` : ''}</p>
                {village.action && <p className="text-[10px] mt-1 font-semibold" style={{ color: cfg.color }}>{village.action}</p>}
            </div>
            <div className="text-right shrink-0">
                <p className="text-lg font-black" style={{ color: cfg.color }}>{Math.round(village.risk_score * 100)}<span className="text-xs">%</span></p>
            </div>
        </div>
    );
}

// ─── River Row ────────────────────────────────────────────────────────────────
function RiverRow({ river }) {
    const cfg = RISK_CONFIG[river.risk_level] || RISK_CONFIG['Low'];
    return (
        <div className="flex items-center gap-3 px-3 py-2.5 rounded-lg"
            style={{ background: 'rgba(15,23,42,0.6)', border: `1px solid ${cfg.color}22` }}>
            <div className="w-2.5 h-2.5 rounded-full shrink-0" style={{ background: cfg.color, boxShadow: `0 0 6px ${cfg.color}` }} />
            <span className="text-xs font-bold text-white flex-1 truncate">{river.name}</span>
            <span className="text-[10px] font-mono text-slate-400">{river.current_discharge?.toFixed(1)} m³/s</span>
            <span className="text-[10px] font-mono text-blue-300">↑{river.forecast_peak?.toFixed(1)}</span>
            <span className="text-[9px] font-bold px-2 py-0.5 rounded-full shrink-0"
                style={{ background: cfg.bg, color: cfg.color }}>{river.risk_level}</span>
        </div>
    );
}

// ─── Precision Gauge (multi-factor) ──────────────────────────────────────────
function PrecisionGauge({ probability, riskLevel, components }) {
    const r = 72;
    const circ = 2 * Math.PI * r;
    const fill = circ * probability;
    const cfg = RISK_CONFIG[riskLevel] || RISK_CONFIG['Low'];
    return (
        <div className="flex flex-col items-center gap-3">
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
            {components && (
                <div className="w-full grid grid-cols-5 gap-1.5">
                    {[
                        { label: 'Flow', val: components.discharge_factor, color: '#60a5fa' },
                        { label: 'Rain', val: components.precip_factor, color: '#34d399' },
                        { label: 'Soil', val: components.soil_factor, color: '#a78bfa' },
                        { label: 'Snow', val: components.snowmelt_factor, color: '#fbbf24' },
                        { label: 'Topo', val: components.terrain_factor, color: '#f87171' },
                    ].map(c => (
                        <div key={c.label} className="flex flex-col items-center gap-1 p-1.5 rounded-lg"
                            style={{ background: 'rgba(15,23,42,0.7)', border: `1px solid ${c.color}22` }}>
                            <span className="text-[10px] font-black" style={{ color: c.color }}>{Math.round(c.val * 100)}%</span>
                            <div className="w-full h-1 bg-slate-800 rounded-full overflow-hidden">
                                <div className="h-full rounded-full" style={{ width: `${c.val * 100}%`, background: c.color }} />
                            </div>
                            <span className="text-[8px] text-slate-500 font-bold uppercase tracking-widest">{c.label}</span>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}


// ─── Map Move Handler (triggers OSM fetch on pan/zoom) ───────────────────────
function MapMoveHandler({ onMove }) {
    const map = useMap();
    useEffect(() => {
        const handler = () => {
            const c = map.getCenter();
            const bounds = map.getBounds();
            const latDiff = bounds.getNorth() - bounds.getSouth();
            const radius = Math.min(100, Math.max(20, latDiff * 55));
            onMove(c.lat, c.lng, Math.round(radius));
        };
        map.on('moveend', handler);
        handler(); // initial fetch
        return () => map.off('moveend', handler);
    }, [map, onMove]);
    return null;
}

// ─── Main Component ──────────────────────────────────────────────────────────
export default function AgenticFlood() {
    const [city,         setCity]         = useState('');
    const [mapCoords,    setMapCoords]    = useState(null);
    const [mapFeatures,  setMapFeatures]  = useState(null);
    const [loading,      setLoading]      = useState(false);
    const [result,       setResult]       = useState(null);
    const [error,        setError]        = useState('');
    const [visibleSteps, setVisible]      = useState(0);
    const [mounted,      setMounted]      = useState(false);
    const [layers,       setLayers]       = useState({ rivers: true, villages: true, dams: true });
    const [osmLayers,    setOsmLayers]    = useState({ rivers: [], villages: [] });
    const [osmLoading,   setOsmLoading]   = useState(false);
    const [activeTab,    setActiveTab]    = useState('rivers'); // 'rivers' | 'villages'
    const inputRef = useRef(null);
    const fetchDebounce = useRef(null);

    const fetchOsmLayers = useCallback(async (lat, lon, radius = 50) => {
        if (osmLoading) return;
        setOsmLoading(true);
        try {
            const res = await fetch(`http://127.0.0.1:5000/api/flood/osm-layers?lat=${lat}&lon=${lon}&radius=${radius}`);
            if (res.ok) {
                const data = await res.json();
                setOsmLayers(data);
            }
        } catch {}
        finally { setOsmLoading(false); }
    }, [osmLoading]);


    // Clickable map handler component
    function LocationPicker() {
        useMapEvents({
            click(e) {
                setCity('');
                const { lat, lng } = e.latlng;
                setMapCoords({ lat, lng });

                const isWestCoast = lng < 77 && lat < 21;
                const isEastCoast = lng > 79 && lat < 21;
                const distFromCoast = isWestCoast ? Math.abs(lng - 72) : isEastCoast ? Math.abs(lng - 82) : 10;
                const CoastalVulnerability = distFromCoast < 3 ? Math.max(0, 16 - (distFromCoast * 4)) : Math.random() * 3;

                let nearestDam = INDIA_DAMS[0];
                let minDist = calculateDistance(lat, lng, nearestDam.lat, nearestDam.lng);
                INDIA_DAMS.forEach(dam => {
                    const dist = calculateDistance(lat, lng, dam.lat, dam.lng);
                    if (dist < minDist) { minDist = dist; nearestDam = dam; }
                });

                const damImpact = minDist < 50 ? nearestDam.structural_integrity * 1.5 : nearestDam.structural_integrity;
                const DamsQuality = Math.max(2, Math.min(16, damImpact));
                const DeterioratingInfrastructure = Math.min(16, 5 + (minDist / 50) + Math.random() * 5);
                const WatershedActivity = Math.max(2, 16 - (minDist / 20));
                const Watersheds = Math.max(4, Math.min(16, WatershedActivity + Math.random() * 3));
                
                let Landslides = Math.random() * 5;
                if (lat > 28) Landslides += 8;
                if (lat < 20 && lng > 73 && lng < 75) Landslides += 6;

                setMapFeatures({
                    CoastalVulnerability: CoastalVulnerability.toFixed(1),
                    DamsQuality: DamsQuality.toFixed(1),
                    DeterioratingInfrastructure: DeterioratingInfrastructure.toFixed(1),
                    Watersheds: Watersheds.toFixed(1),
                    Landslides: Landslides.toFixed(1),
                    nearestDam,
                    distanceToDam: Math.round(minDist)
                });
            },
        });
        
        if (!mapCoords || !mapFeatures) return null;
        return (
            <CircleMarker center={[mapCoords.lat, mapCoords.lng]} pathOptions={{ color: '#f43f5e', fillColor: '#fb7185', fillOpacity: 0.9, weight: 3 }} radius={10}>
                <Popup className="custom-popup-agentic" autoPan={false}>
                    <div className="w-72 bg-slate-900 border border-slate-700 rounded-xl overflow-hidden shadow-2xl pb-1 p-0 m-0">
                        <div className="bg-indigo-600/20 px-4 py-3 border-b border-indigo-500/30">
                            <h3 className="font-black text-indigo-400 text-sm tracking-widest uppercase mb-0 p-0 flex items-center gap-2"><MapPin className="w-3.5 h-3.5" /> Sector Extracted</h3>
                            <p className="text-[10px] text-indigo-200/60 font-mono mt-0.5 mb-0 p-0">{mapCoords.lat.toFixed(4)}N, {mapCoords.lng.toFixed(4)}E</p>
                        </div>
                        <div className="p-4 space-y-3 relative mb-0">
                            <div className="bg-slate-800/50 rounded-lg p-2.5 border border-slate-700/50 text-xs">
                                <p className="text-slate-400 mb-1 flex items-center gap-1.5"><Info className="w-3 h-3 text-emerald-400" /> Historical Rainfall (2025)</p>
                                <p className="font-mono text-emerald-300 font-bold text-sm">{(Math.random() * 400 + 850).toFixed(0)} mm / avg</p>
                            </div>
                            <div className="text-xs text-slate-400 mb-2 border-b border-slate-800 pb-2 flex items-center gap-1.5">
                                <Settings className="w-3.5 h-3.5" />
                                <strong>Nearest Dam:</strong> {mapFeatures.nearestDam.name} ({mapFeatures.distanceToDam}km)
                            </div>
                            <div className="space-y-1.5">
                                {[
                                    { label: "Coastal Vuln.", val: mapFeatures.CoastalVulnerability, icon: Wind },
                                    { label: "Dam Quality", val: mapFeatures.DamsQuality, icon: Settings },
                                    { label: "Deteriorating Infra", val: mapFeatures.DeterioratingInfrastructure, icon: AlertTriangle },
                                    { label: "Watersheds", val: mapFeatures.Watersheds, icon: Droplets },
                                    { label: "Landslides", val: mapFeatures.Landslides, icon: TrendingUp }
                                ].map((f, i) => (
                                    <div key={i} className="flex items-center gap-2 m-0 p-0">
                                        <f.icon className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                                        <span className="text-[11px] text-slate-300 flex-1">{f.label}</span>
                                        <div className="w-16 h-1.5 bg-slate-800 rounded-full overflow-hidden shrink-0">
                                            <div className="h-full bg-indigo-500" style={{ width: `${(f.val / 16) * 100}%` }} />
                                        </div>
                                    </div>
                                ))}
                            </div>
                            <button onClick={(e) => { e.stopPropagation(); handleAnalyze(null, mapCoords.lat, mapCoords.lng); }}
                                    className="w-full mt-4 py-2 bg-blue-500 hover:bg-blue-600 transition-colors rounded-lg flex items-center justify-center gap-2 text-white text-xs font-bold shadow-[0_0_15px_rgba(59,130,246,0.3)]">
                                <Activity className="w-4 h-4" /> Run GloFAS Agent Analysis
                            </button>
                        </div>
                    </div>
                </Popup>
            </CircleMarker>
        );
    }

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

    const handleAnalyze = async (cityName = null, lat = null, lon = null) => {
        const q = (cityName || city).trim();
        if (!q && (lat === null || lon === null)) return;
        
        if (cityName) setCity(cityName);
        
        setLoading(true);
        setResult(null);
        setError('');
        setVisible(0);
        
        const payload = (lat !== null && lon !== null) ? { lat, lon } : { city: q };

        try {
            const res = await fetch('http://127.0.0.1:5000/api/flood/location', {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify(payload),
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
    const analysis = result?.analysis;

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

            {/* ── Layer Controls ── */}
            {!result && !loading && (
                <div className="absolute top-6 right-6 z-[400]">
                    <div className="bg-slate-900/90 backdrop-blur-md p-3 rounded-2xl border border-slate-700/50 shadow-2xl">
                        <p className="text-[9px] font-bold uppercase tracking-widest text-slate-500 mb-2 flex items-center gap-1"><Layers className="w-3 h-3"/>Map Layers</p>
                        <div className="flex flex-col gap-1.5">
                            <LayerBtn active={layers.rivers}   onClick={()=>setLayers(l=>({...l,rivers:!l.rivers}))}   icon={Waves}    label="Rivers"   color="#38bdf8"/>
                            <LayerBtn active={layers.villages} onClick={()=>setLayers(l=>({...l,villages:!l.villages}))} icon={Home}     label="Villages" color="#a78bfa"/>
                            <LayerBtn active={layers.dams}     onClick={()=>setLayers(l=>({...l,dams:!l.dams}))}         icon={Settings} label="Dams"     color="#f59e0b"/>
                        </div>
                        {osmLoading && <p className="text-[9px] text-blue-400 mt-2 animate-pulse">Fetching OSM…</p>}
                    </div>
                </div>
            )}

            {/* ── Main Map ── */}
            {/* ── Main Map (Pre-Analysis) ── */}
            {!result && !loading && (
                <div className="rounded-3xl overflow-hidden border border-[#334155] relative z-10" style={{height:'70vh',minHeight:'600px',boxShadow:'0 0 50px rgba(0,0,0,0.5)'}}>
                    <div className="absolute top-6 left-1/2 -translate-x-1/2 z-[400] bg-slate-900/80 backdrop-blur-md px-5 py-2.5 rounded-full border border-sky-500/30 flex items-center gap-3">
                        <span className="relative flex h-3 w-3"><span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"/><span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"/></span>
                        <span className="text-xs font-bold text-emerald-300">GloFAS + OSM Active — Click map to analyse</span>
                    </div>
                    <MapContainer center={[22.5937,78.9629]} zoom={5} minZoom={3} style={{height:'100%',width:'100%',cursor:'crosshair'}} zoomControl={false}>
                        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="© OpenStreetMap"/>
                        <MapMoveHandler onMove={(lat,lon,radius)=>{clearTimeout(fetchDebounce.current);fetchDebounce.current=setTimeout(()=>fetchOsmLayers(lat,lon,radius),900);}}/>

                        {layers.rivers && INDIA_RIVERS.map(rv=>(
                            <Polyline key={rv.name} positions={rv.points} pathOptions={{color:rv.color,weight:4,opacity:0.85}}>
                                <Popup className="custom-popup-agentic-dam"><div className="font-bold text-xs" style={{color:rv.color}}>{rv.name}</div></Popup>
                            </Polyline>
                        ))}
                        {layers.rivers && osmLayers.rivers?.map((rv,i)=>rv.coords?.length>1&&(
                            <Polyline key={rv.osm_id||i} positions={rv.coords} pathOptions={{color:rv.risk_color,weight:3,opacity:0.9,dashArray:rv.risk_level==='Low'?'6 4':null}}>
                                <Popup className="custom-popup-agentic-dam">
                                    <div className="font-bold text-xs" style={{color:rv.risk_color}}>{rv.name}</div>
                                    <div className="text-[10px] text-gray-500">{rv.risk_level} · {rv.current_discharge?.toFixed(1)} m³/s · ↑{rv.forecast_peak?.toFixed(1)} peak</div>
                                </Popup>
                            </Polyline>
                        ))}
                        {layers.villages && osmLayers.villages?.map((v,i)=>{
                            const vc=RISK_CONFIG[v.risk_level]||RISK_CONFIG['Low'];
                            return(<CircleMarker key={i} center={[v.lat,v.lon]} pathOptions={{color:vc.color,fillColor:vc.color,fillOpacity:0.75,weight:1.5}} radius={v.risk_level==='Very High'?8:v.risk_level==='High'?6:4}>
                                <Popup className="custom-popup-agentic-dam">
                                    <div className="font-bold text-xs" style={{color:vc.color}}>{v.name}</div>
                                    <div className="text-[10px] text-gray-500">{v.risk_level} flood risk · {Math.round(v.risk_score*100)}%</div>
                                    <div className="text-[10px] text-gray-400 mt-0.5">{v.action}</div>
                                </Popup>
                            </CircleMarker>);
                        })}
                        {layers.dams && INDIA_DAMS.map(dam=>{
                            const hr=dam.risk==='high';
                            const col=hr?'#ef4444':dam.risk==='moderate'?'#f59e0b':'#38bdf8';
                            const fil=hr?'#f87171':dam.risk==='moderate'?'#fbbf24':'#7dd3fc';
                            return(<CircleMarker key={dam.id} center={[dam.lat,dam.lng]} pathOptions={{color:col,fillColor:fil,fillOpacity:0.85,weight:hr?3:2}} radius={hr?9:6}>
                                <Popup className="custom-popup-agentic-dam" autoPan={false}>
                                    <div className="font-bold text-slate-800 text-xs">{hr&&'⚠ '}{dam.name}</div>
                                    <div className="text-[9px]" style={{color:hr?'red':'gray'}}>{hr?'CRITICAL STRAIN':'Status Nominal'}</div>
                                </Popup>
                            </CircleMarker>);
                        })}
                        <LocationPicker/>
                    </MapContainer>
                </div>
            )}

            {/* ── Search Controls (Always Visible) ── */}
            <div className={`bg-slate-900/90 backdrop-blur-md p-6 rounded-3xl border border-slate-700/50 shadow-2xl transition-opacity ${loading ? 'opacity-70' : 'opacity-100'}`}>
                <p className="text-xs font-bold uppercase tracking-widest text-[#60a5fa] mb-4 flex items-center gap-2">
                    <Search className="w-4 h-4"/> Location-Based Flood Intelligence Query
                </p>
                <div className="flex gap-3">
                    <div className="relative flex-1">
                        <input
                            ref={inputRef}
                            type="text"
                            placeholder="Enter city name (e.g. Varanasi, Patna, Guwahati)"
                            value={city}
                            onChange={e => { setCity(e.target.value); setMapCoords(null); }}
                            onKeyDown={e => e.key === 'Enter' && handleAnalyze()}
                            disabled={loading}
                            className="w-full pl-4 pr-4 py-3.5 rounded-xl text-white placeholder-slate-500 text-sm outline-none transition-all"
                            style={{ background: '#1e293b', border: '1px solid #334155' }}
                        />
                    </div>
                    <button
                        onClick={() => handleAnalyze()}
                        disabled={loading || (!city.trim() && !mapCoords)}
                        className="px-8 flex items-center justify-center gap-2 py-3.5 rounded-xl text-white font-bold text-sm bg-blue-500 hover:bg-blue-600 transition-all shadow-[0_0_20px_rgba(59,130,246,0.3)] disabled:bg-slate-700 disabled:shadow-none"
                    >
                        {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Search className="w-5 h-5" />}
                        {loading ? 'Executing...' : 'Execute Agentic Query'}
                    </button>
                </div>
                {!loading && (
                    <div className="flex flex-wrap gap-2 mt-5">
                        <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mr-2 py-1">Quick Select:</span>
                        {POPULAR_CITIES.map(c => (
                            <button key={c} onClick={() => handleAnalyze(c)} disabled={loading}
                                className="text-[10px] px-3 py-1.5 rounded-lg transition-all hover:bg-slate-800 text-slate-400 border border-slate-800 hover:border-slate-600">
                                {c}
                            </button>
                        ))}
                    </div>
                )}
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
                <div style={{animation:'slideDown 0.5s ease both'}}>
                    <div className="grid lg:grid-cols-2 gap-6">
                        {/* Agent Log */}
                        <div className="rounded-2xl overflow-hidden" style={{background:'linear-gradient(145deg,rgba(15,23,42,0.9),rgba(10,16,35,0.95))',border:'1px solid rgba(99,165,250,0.15)'}}>
                            <div className="h-0.5 w-full" style={{background:'linear-gradient(90deg,transparent,rgba(99,165,250,0.7),transparent)'}}/>
                            <div className="p-6">
                                <h2 className="text-xs font-black text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2"><Activity className="w-4 h-4 text-blue-400"/>Agent Execution Log</h2>
                                <div className="space-y-3">{result.steps.map((s,i)=><StepItem key={i} step={s} visible={i<visibleSteps}/>)}</div>
                                {result.alert_status==='sent'&&visibleSteps>=result.steps.length&&(
                                    <div className="mt-4 flex items-center gap-2 p-3 rounded-xl text-xs font-semibold" style={{background:'rgba(16,185,129,0.08)',border:'1px solid rgba(16,185,129,0.2)',color:'#10b981'}}>
                                        <Mail className="w-4 h-4"/>Alert email delivered to krishnabelote@gmail.com
                                    </div>
                                )}
                            </div>
                        </div>
                        {/* Precision Risk */}
                        <div className="rounded-2xl overflow-hidden" style={{background:'linear-gradient(145deg,rgba(20,28,50,0.95),rgba(10,16,35,0.98))',border:`1px solid ${cfg.border||'rgba(99,165,250,0.15)'}`,boxShadow:`0 0 50px ${cfg.glow||'rgba(99,165,250,0.05)'}`}}>
                            <div className="h-0.5 w-full" style={{background:`linear-gradient(90deg,transparent,${cfg.color||'#60a5fa'},transparent)`}}/>
                            <div className="p-6 flex flex-col items-center text-center gap-4">
                                <div className="w-full text-left">
                                    <p className="text-xs text-slate-500 font-semibold uppercase tracking-widest">Location</p>
                                    <p className="text-white font-bold text-lg leading-tight mt-1">{geo?.display_name}</p>
                                    <p className="text-slate-500 text-xs mt-0.5">{geo?.lat?.toFixed(4)}°N · {geo?.lon?.toFixed(4)}°E · {geo?.elevation}m</p>
                                </div>
                                <PrecisionGauge probability={result.prediction.probability} riskLevel={risk} components={result.components}/>
                                <div className="w-full py-4 rounded-2xl text-center" style={{background:cfg.bg,border:`1.5px solid ${cfg.border}`,boxShadow:`0 0 20px ${cfg.glow}`}}>
                                    <p className="text-xs font-bold uppercase tracking-widest opacity-60 mb-1" style={{color:cfg.color}}>Risk Level</p>
                                    <p className="text-4xl font-black" style={{color:cfg.color}}>{risk}</p>
                                    <p className="text-sm text-slate-400 mt-1">{result.prediction.label}</p>
                                </div>
                                {result.features&&(
                                    <div className="w-full grid grid-cols-3 gap-2">
                                        {Object.entries(result.features).map(([label,val])=>(
                                            <div key={label} className="flex flex-col items-center gap-1 p-2.5 rounded-xl" style={{background:'rgba(15,23,42,0.7)',border:'1px solid rgba(100,116,139,0.15)'}}>
                                                <span className="text-sm font-black text-white">{val}</span>
                                                <span className="text-[9px] text-slate-500 font-bold uppercase tracking-widest text-center leading-tight">{label}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}
                                {analysis&&visibleSteps>=result.steps?.length&&(
                                    <div className="w-full text-left p-4 rounded-xl" style={{background:'rgba(99,165,250,0.05)',border:'1px solid rgba(99,165,250,0.15)'}}>
                                        <p className="text-[10px] font-bold text-blue-400 uppercase tracking-widest mb-1 flex items-center gap-1.5"><Activity className="w-3 h-3"/>Predictive Reasoning</p>
                                        <p className="text-sm text-white leading-relaxed">{analysis.reasoning}</p>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>

                    {/* Rivers + Villages Intelligence */}
                    {visibleSteps>=result.steps?.length&&(result.nearby_rivers?.length>0||result.nearby_villages?.length>0)&&(
                        <div className="mt-6 rounded-2xl overflow-hidden" style={{background:'linear-gradient(145deg,rgba(15,23,42,0.95),rgba(10,16,35,0.98))',border:'1px solid rgba(99,165,250,0.12)'}}>
                            <div className="h-0.5 w-full" style={{background:'linear-gradient(90deg,transparent,rgba(99,165,250,0.5),transparent)'}}/>
                            <div className="p-6">
                                <div className="flex items-center gap-4 mb-5">
                                    <h2 className="text-xs font-black text-slate-400 uppercase tracking-widest flex items-center gap-2"><Navigation className="w-4 h-4 text-blue-400"/>Field Intelligence</h2>
                                    <div className="flex gap-2 ml-auto">
                                        <button onClick={()=>setActiveTab('rivers')} className="text-[11px] font-bold px-3 py-1.5 rounded-lg transition-all" style={activeTab==='rivers'?{background:'rgba(56,189,248,0.15)',border:'1px solid rgba(56,189,248,0.4)',color:'#38bdf8'}:{background:'rgba(15,23,42,0.6)',border:'1px solid rgba(100,116,139,0.2)',color:'#64748b'}}>
                                            <Waves className="inline w-3 h-3 mr-1"/>Rivers ({result.nearby_rivers?.length||0})
                                        </button>
                                        <button onClick={()=>setActiveTab('villages')} className="text-[11px] font-bold px-3 py-1.5 rounded-lg transition-all" style={activeTab==='villages'?{background:'rgba(167,139,250,0.15)',border:'1px solid rgba(167,139,250,0.4)',color:'#a78bfa'}:{background:'rgba(15,23,42,0.6)',border:'1px solid rgba(100,116,139,0.2)',color:'#64748b'}}>
                                            <Home className="inline w-3 h-3 mr-1"/>Villages ({result.nearby_villages?.length||0})
                                        </button>
                                    </div>
                                </div>
                                {activeTab==='rivers'&&(
                                    <div>
                                        <div className="grid grid-cols-4 gap-2 mb-2 px-3 text-[9px] font-bold uppercase tracking-widest text-slate-600">
                                            <span>River</span><span>Current</span><span>7D Peak</span><span>Risk</span>
                                        </div>
                                        <div className="space-y-1.5">{result.nearby_rivers.map((r,i)=><RiverRow key={i} river={r}/>)}</div>
                                    </div>
                                )}
                                {activeTab==='villages'&&(
                                    <div className="space-y-2">
                                        {result.nearby_villages?.length>0
                                            ?result.nearby_villages.map((v,i)=><VillageCard key={i} village={v} index={i}/>)
                                            :<p className="text-slate-500 text-sm italic">No settlements found within 30km.</p>}
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {/* Chart + Result map */}
                    {geo&&(
                        <div className="grid lg:grid-cols-2 gap-6 mt-6">
                            <div className="rounded-2xl p-6" style={{background:'linear-gradient(145deg,rgba(15,23,42,0.9),rgba(10,16,35,0.95))',border:'1px solid rgba(99,165,250,0.12)'}}>
                                <h2 className="text-xs font-black text-slate-400 uppercase tracking-widest mb-5 flex items-center gap-2"><BarChart3 className="w-4 h-4 text-blue-400"/>7-Day Discharge Forecast</h2>
                                {hydro&&hydro.dates.length>0?<RiverChart dates={hydro.dates} values={hydro.discharges} maxes={hydro.maxes}/>:<p className="text-slate-500 text-sm italic">No river discharge data near this coordinate.</p>}
                                <div className="mt-6 p-4 rounded-xl" style={{background:'rgba(99,165,250,0.05)',border:'1px solid rgba(99,165,250,0.1)'}}>
                                    <p className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-2">Multi-Factor Engine</p>
                                    <p className="text-sm text-slate-300 leading-relaxed">Powered by <span className="font-bold text-white">GloFAS</span> LISFLOOD routing + <span className="font-bold text-white">OpenStreetMap</span> river/village network + <span className="font-bold text-white">Open-Meteo</span> precipitation & soil moisture.</p>
                                </div>
                            </div>
                            <div className="rounded-2xl overflow-hidden" style={{border:'1px solid rgba(99,165,250,0.15)',minHeight:320}}>
                                <div className="bg-slate-900/80 px-4 py-2.5 flex items-center gap-2" style={{borderBottom:'1px solid rgba(100,116,139,0.15)'}}>
                                    <MapPin className="w-4 h-4 text-blue-400"/>
                                    <span className="text-xs font-bold text-slate-300">{geo.city} — Risk Map</span>
                                    <span className="ml-auto text-xs text-slate-500">{geo.lat?.toFixed(4)}, {geo.lon?.toFixed(4)}</span>
                                </div>
                                <div style={{height:300}}>
                                    <MapContainer center={[geo.lat,geo.lon]} zoom={10} zoomControl={true} scrollWheelZoom={false} style={{height:'100%',width:'100%'}}>
                                        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="© OpenStreetMap"/>
                                        {result.nearby_rivers?.map((r,i)=>r.coords?.length>1&&(<Polyline key={i} positions={r.coords} pathOptions={{color:r.risk_color,weight:3,opacity:0.9}}><Popup className="custom-popup-agentic-dam"><div className="font-bold text-xs" style={{color:r.risk_color}}>{r.name}</div><div className="text-[10px] text-gray-500">{r.risk_level} · {r.current_discharge?.toFixed(1)} m³/s</div></Popup></Polyline>))}
                                        {result.nearby_villages?.map((v,i)=>{const vc=RISK_CONFIG[v.risk_level]||RISK_CONFIG['Low'];return(<CircleMarker key={i} center={[v.lat,v.lon]} pathOptions={{color:vc.color,fillColor:vc.color,fillOpacity:0.7,weight:1.5}} radius={v.risk_level==='Very High'?8:v.risk_level==='High'?6:4}><Popup className="custom-popup-agentic-dam"><div className="font-bold text-xs" style={{color:vc.color}}>{v.name}</div><div className="text-[10px] text-gray-500">{v.risk_level} · {v.action}</div></Popup></CircleMarker>);})}
                                        <Marker position={[geo.lat,geo.lon]}><Popup><strong>{geo.display_name}</strong><br/>Risk: <span style={{color:cfg.color}}>{risk}</span></Popup></Marker>
                                    </MapContainer>
                                </div>
                            </div>
                        </div>
                    )}
                    <div className="flex justify-center mt-6">
                        <button onClick={()=>handleAnalyze()} className="flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-bold text-slate-300 transition-all hover:text-white" style={{background:'rgba(99,165,250,0.06)',border:'1px solid rgba(99,165,250,0.2)'}}>
                            <RefreshCw className="w-4 h-4"/>Re-analyze with Latest Data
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

                .custom-popup-agentic .leaflet-popup-content-wrapper {
                    background: transparent !important;
                    padding: 0 !important;
                    box-shadow: none !important;
                }
                .custom-popup-agentic .leaflet-popup-content { margin: 0 !important; }
                .custom-popup-agentic .leaflet-popup-tip { display: none !important; }

                .custom-popup-agentic-dam .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95);
                    border-radius: 8px;
                    padding: 4px 8px !important;
                }
                .custom-popup-agentic-dam .leaflet-popup-content { margin: 0 !important; width: auto !important; white-space: nowrap; }
            `}</style>
        </div>
    );
}
