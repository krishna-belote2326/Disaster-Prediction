import React, { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { MapPin, Droplets, Settings, AlertTriangle, Wind, TrendingUp, Activity, Loader2 } from 'lucide-react';

const INDIA_DAMS = [
    { id: 1, name: 'Tehri Dam (Bhagirathi)', lat: 30.37, lng: 78.48, structural_integrity: 8.5 },
    { id: 2, name: 'Bhakra Nangal Dam (Sutlej)', lat: 31.41, lng: 76.43, structural_integrity: 7.2 },
    { id: 3, name: 'Sardar Sarovar Dam (Narmada)', lat: 21.83, lng: 73.74, structural_integrity: 9.0 },
    { id: 4, name: 'Hirakud Dam (Mahanadi)', lat: 21.52, lng: 83.87, structural_integrity: 6.5 },
    { id: 5, name: 'Nagarjuna Sagar Dam (Krishna)', lat: 16.57, lng: 79.31, structural_integrity: 7.8 },
    { id: 6, name: 'Idukki Dam (Periyar)', lat: 9.84, lng: 76.97, structural_integrity: 8.0 },
    { id: 7, name: 'Mettur Dam (Kaveri)', lat: 11.80, lng: 77.80, structural_integrity: 6.9 },
    { id: 8, name: 'Tungabhadra Dam (Tungabhadra)', lat: 15.28, lng: 76.33, structural_integrity: 6.3 },
    { id: 9, name: 'Koyna Dam (Koyna)', lat: 17.40, lng: 73.75, structural_integrity: 7.9 },
    { id: 10, name: 'Srisailam Dam (Krishna)', lat: 16.08, lng: 78.86, structural_integrity: 8.2 },
];

function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371; // km
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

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

function MapClickHandler({ setLocation, setFeatures, setPrediction }) {
    useMapEvents({
        click(e) {
            const { lat, lng } = e.latlng;
            setLocation({ lat, lng });
            setPrediction(null);
            
            // 1. Coastline check (rough heuristics based on longitude/latitude bounds of coast)
            const isWestCoast = lng < 77 && lat < 21;
            const isEastCoast = lng > 79 && lat < 21;
            const distFromCoast = isWestCoast ? Math.abs(lng - 72) : isEastCoast ? Math.abs(lng - 82) : 10;
            const CoastalVulnerability = distFromCoast < 3 ? Math.max(0, 16 - (distFromCoast * 4)) : Math.random() * 3;

            // 2. Nearest Dam for Infrastructure and Watershed Quality
            let nearestDam = INDIA_DAMS[0];
            let minDist = calculateDistance(lat, lng, nearestDam.lat, nearestDam.lng);
            INDIA_DAMS.forEach(dam => {
                const dist = calculateDistance(lat, lng, dam.lat, dam.lng);
                if (dist < minDist) {
                    minDist = dist;
                    nearestDam = dam;
                }
            });

            // 3. Formulate features (0 to 16 scale)
            // If very close to a dam (< 50km), dam quality dominates. If it's old (low structural), risk is high.
            // Remember: in UI, high DamsQuality means GOOD, low means BAD. (Inverse of dataset mapping which the backend specifically handles)
            const damImpact = minDist < 50 ? nearestDam.structural_integrity * 1.5 : nearestDam.structural_integrity;
            const DamsQuality = Math.max(2, Math.min(16, damImpact));
            
            // Deteriorating infra is inversely tied to closeness to modern dam structures and randomness (urban density)
            const DeterioratingInfrastructure = Math.min(16, 5 + (minDist / 50) + Math.random() * 5);
            
            // Watersheds (hydrological activity): close to dam means high watershed density
            const WatershedActivity = Math.max(2, 16 - (minDist / 20));
            const Watersheds = Math.max(4, Math.min(16, WatershedActivity + Math.random() * 3));
            
            // Landslides: High in north (>28 lat) or Western ghats (near 73-75 lon, <20 lat)
            let Landslides = Math.random() * 5;
            if (lat > 28) Landslides += 8; // Himalayas
            if (lat < 20 && lng > 73 && lng < 75) Landslides += 6; // Western Ghats

            setFeatures({
                CoastalVulnerability: parseFloat(CoastalVulnerability.toFixed(1)),
                DamsQuality: parseFloat(DamsQuality.toFixed(1)),
                DeterioratingInfrastructure: parseFloat(DeterioratingInfrastructure.toFixed(1)),
                Watersheds: parseFloat(Watersheds.toFixed(1)),
                Landslides: parseFloat(Landslides.toFixed(1)),
                nearestDam,
                distanceToDam: Math.round(minDist)
            });
        }
    });
    return null;
}

export default function FloodMap() {
    const [location, setLocation] = useState(null);
    const [features, setFeatures] = useState(null);
    const [prediction, setPrediction] = useState(null);
    const [loading, setLoading] = useState(false);

    const handlePredict = async () => {
        if (!features) return;
        setLoading(true);
        try {
            const data = {
                CoastalVulnerability: features.CoastalVulnerability,
                DamsQuality: features.DamsQuality,
                DeterioratingInfrastructure: features.DeterioratingInfrastructure,
                Watersheds: features.Watersheds,
                Landslides: features.Landslides
            };
            const response = await fetch('http://127.0.0.1:5000/predict/flood', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ data })
            });
            const resData = await response.json();
            setPrediction(resData);
        } catch (error) {
            console.error("Prediction failed:", error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full max-w-7xl mx-auto mt-12 mb-16 animated-map-container px-4 sm:px-6 lg:px-8" style={{ animation: 'fadeInUp 0.8s ease both' }}>
            <div className="flex items-center gap-4 mb-6">
                <div 
                    className="p-3 rounded-xl border flex items-center justify-center shrink-0" 
                    style={{ background: 'rgba(99, 102, 241, 0.1)', borderColor: 'rgba(99, 102, 241, 0.3)', boxShadow: '0 0 20px rgba(99, 102, 241, 0.15)' }}
                >
                    <MapPin className="w-6 h-6 text-indigo-400" />
                </div>
                <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">Interactive India Basin & Infrastructure Analysis</h2>
                    <p className="text-sm text-slate-400 mt-1">Click anywhere on the map to extract local hydro-geological variants and simulate ML predictions.</p>
                </div>
            </div>

            <div className="w-full h-[650px] rounded-3xl overflow-hidden border border-slate-700/50 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative z-10 group">
                <div className="absolute inset-0 pointer-events-none rounded-3xl border border-indigo-500/20 z-[500] mix-blend-overlay transition-opacity duration-500 group-hover:border-indigo-500/40"></div>
                
                <MapContainer center={[22.5937, 78.9629]} zoom={5} style={{ width: '100%', height: '100%' }} minZoom={4}>
                    <TileLayer
                        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                        attribution='Tiles &copy; Esri'
                    />
                    
                    {/* Render India Dams */}
                    {INDIA_DAMS.map((dam) => (
                        <CircleMarker
                            key={dam.id}
                            center={[dam.lat, dam.lng]}
                            pathOptions={{ color: '#0ea5e9', fillColor: '#38bdf8', fillOpacity: 0.8, weight: 2 }}
                            radius={8}
                        >
                            <Popup className="custom-popup-indigo">
                                <div className="font-bold text-slate-800 text-sm">{dam.name}</div>
                                <div className="text-xs text-slate-600 mt-1">Structural Rating: <strong className="text-sky-600">{dam.structural_integrity}/10</strong></div>
                            </Popup>
                        </CircleMarker>
                    ))}

                    <MapClickHandler setLocation={setLocation} setFeatures={setFeatures} setPrediction={setPrediction} />
                    <CursorTracker />

                    {/* Selected Location Marker and Prediction Popup */}
                    {location && features && (
                        <CircleMarker
                            center={[location.lat, location.lng]}
                            pathOptions={{ color: '#f43f5e', fillColor: '#fb7185', fillOpacity: 0.9, weight: 3 }}
                            radius={10}
                        >
                            <Popup className="custom-popup-prediction" autoPan={false}>
                                <div className="w-72 bg-slate-900 border border-slate-700 rounded-xl overflow-hidden shadow-2xl">
                                    <div className="bg-indigo-600/20 px-4 py-3 border-b border-indigo-500/30">
                                        <h3 className="font-black text-indigo-400 text-sm tracking-widest uppercase">Target Sector Extracted</h3>
                                        <p className="text-[10px] text-indigo-200/60 font-mono mt-0.5">{location.lat.toFixed(4)}N, {location.lng.toFixed(4)}E</p>
                                    </div>
                                    
                                    <div className="p-4 space-y-3 relative">
                                        <div className="text-xs text-slate-400 mb-2 border-b border-slate-800 pb-2">
                                            <strong>Nearest Dam:</strong> {features.nearestDam.name} ({features.distanceToDam}km away)
                                        </div>

                                        <div className="space-y-1.5">
                                            {[
                                                { label: "Coastal Vuln.", val: features.CoastalVulnerability, icon: Wind },
                                                { label: "Dam Quality", val: features.DamsQuality, icon: Settings },
                                                { label: "Deteriorating Infra", val: features.DeterioratingInfrastructure, icon: AlertTriangle },
                                                { label: "Watersheds", val: features.Watersheds, icon: Droplets },
                                                { label: "Landslides", val: features.Landslides, icon: TrendingUp }
                                            ].map((f, i) => (
                                                <div key={i} className="flex items-center gap-2">
                                                    <f.icon className="w-3.5 h-3.5 text-slate-500" />
                                                    <span className="text-[11px] text-slate-300 flex-1">{f.label}</span>
                                                    <div className="w-16 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                                                        <div className="h-full bg-indigo-500" style={{ width: `${(f.val / 16) * 100}%` }} />
                                                    </div>
                                                </div>
                                            ))}
                                        </div>

                                        {prediction ? (
                                            <div className="mt-4 pt-3 border-t border-slate-800 text-center animate-in fade-in slide-in-from-bottom-2">
                                                <div className="text-[10px] uppercase tracking-widest text-slate-500 font-bold mb-1">ML Model Status</div>
                                                <div className={`text-xl font-black ${prediction.risk_level === 'Low' ? 'text-emerald-400' : prediction.risk_level === 'Moderate' ? 'text-yellow-400' : prediction.risk_level === 'High' ? 'text-orange-500' : 'text-red-500'}`}>
                                                    {prediction.risk_level} Risk
                                                </div>
                                                <div className="text-xs text-slate-400 mt-1">Probability: {(prediction.probability * 100).toFixed(1)}%</div>
                                            </div>
                                        ) : (
                                            <button 
                                                onClick={(e) => { e.stopPropagation(); handlePredict(); }}
                                                disabled={loading}
                                                className="w-full mt-4 py-2 bg-indigo-500 hover:bg-indigo-600 transition-colors rounded-lg flex items-center justify-center gap-2 text-white text-xs font-bold shadow-lg shadow-indigo-500/20"
                                            >
                                                {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Activity className="w-4 h-4" />}
                                                Run Risk Model
                                            </button>
                                        )}
                                    </div>
                                </div>
                            </Popup>
                        </CircleMarker>
                    )}
                </MapContainer>
            </div>
            
            <style>{`
                .custom-popup-indigo .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95) !important;
                    backdrop-filter: blur(8px);
                    border-radius: 12px !important;
                    border: 1px solid rgba(14, 165, 233, 0.4);
                    box-shadow: 0 10px 25px -5px rgba(14, 165, 233, 0.2) !important;
                    padding: 0 !important;
                    overflow: hidden;
                }
                .custom-popup-indigo .leaflet-popup-content { margin: 12px !important; }
                .custom-popup-indigo .leaflet-popup-tip { background: rgba(255, 255, 255, 0.95) !important; }

                .custom-popup-prediction .leaflet-popup-content-wrapper {
                    background: transparent !important;
                    padding: 0 !important;
                    box-shadow: none !important;
                }
                .custom-popup-prediction .leaflet-popup-content { margin: 0 !important; }
                .custom-popup-prediction .leaflet-popup-tip { display: none !important; }
            `}</style>
        </div>
    );
}
