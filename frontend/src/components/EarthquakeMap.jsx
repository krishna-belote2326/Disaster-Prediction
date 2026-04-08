import React, { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { MapPin } from 'lucide-react';

const HISTORICAL_QUAKES = [
    { id: 1, name: '1906 San Francisco', lat: 37.75, lng: -122.55, mag: 7.9, desc: 'Historic earthquake along the San Andreas fault.' },
    { id: 2, name: '1908 Messina', lat: 38.19, lng: 15.56, mag: 7.1, desc: 'Most destructive earthquake ever to strike Europe.' },
    { id: 3, name: '1920 Haiyuan', lat: 36.76, lng: 105.32, mag: 7.8, desc: 'Also known as the 1920 Gansu earthquake, one of the deadliest.' },
    { id: 4, name: '1923 Great Kanto', lat: 35.10, lng: 139.50, mag: 7.9, desc: 'Devastated Tokyo and Yokohama.' },
    { id: 5, name: '1939 Erzincan', lat: 39.77, lng: 39.53, mag: 7.8, desc: 'Severe earthquake in eastern Turkey.' },
    { id: 6, name: '1950 Assam-Tibet', lat: 28.50, lng: 96.50, mag: 8.6, desc: 'Largest known earthquake not caused by an oceanic subduction.' },
    { id: 7, name: '1952 Kamchatka', lat: 52.76, lng: 160.06, mag: 9.0, desc: 'Triggered a major tsunami in the Pacific.' },
    { id: 8, name: '1960 Valdivia', lat: -38.14, lng: -73.03, mag: 9.5, desc: 'Most powerful earthquake ever recorded.' },
    { id: 9, name: '1964 Great Alaska', lat: 61.02, lng: -147.65, mag: 9.2, desc: 'Largest earthquake in North America.' },
    { id: 10, name: '1970 Ancash', lat: -9.28, lng: -78.83, mag: 7.9, desc: 'Deadliest earthquake in the history of the Americas.' },
    { id: 11, name: '1976 Tangshan', lat: 39.57, lng: 118.18, mag: 7.8, desc: 'Deadliest earthquake of the 20th century.' },
    { id: 12, name: '1985 Mexico City', lat: 18.19, lng: -102.53, mag: 8.0, desc: 'Caused immense damage to the Greater Mexico City area.' },
    { id: 13, name: '1989 Loma Prieta', lat: 37.04, lng: -121.88, mag: 6.9, desc: 'Severely affected the San Francisco Bay Area.' },
    { id: 14, name: '1995 Great Hanshin', lat: 34.60, lng: 135.00, mag: 6.9, desc: 'Also known as the Kobe earthquake, highly destructive.' },
    { id: 15, name: '1999 Jiji', lat: 23.77, lng: 120.98, mag: 7.7, desc: 'Deadliest earthquake in recorded history of Taiwan.' },
    { id: 16, name: '2004 Indian Ocean', lat: 3.30, lng: 95.78, mag: 9.1, desc: 'Triggered a massive, devastating tsunami.' },
    { id: 17, name: '2005 Kashmir', lat: 34.49, lng: 73.63, mag: 7.6, desc: 'Resulted in widespread destruction in Pakistan-administered Kashmir.' },
    { id: 18, name: '2008 Sichuan', lat: 31.00, lng: 103.32, mag: 7.9, desc: 'Deadliest earthquake in China since 1976.' },
    { id: 19, name: '2010 Haiti', lat: 18.44, lng: -72.57, mag: 7.0, desc: 'Catastrophic magnitude 7.0 Mw earthquake.' },
    { id: 20, name: '2010 Maule', lat: -35.85, lng: -72.72, mag: 8.8, desc: 'Intense seismic event in Chile.' },
    { id: 21, name: '2011 Tohoku', lat: 38.32, lng: 142.36, mag: 9.1, desc: 'Devastating earthquake leading to Fukushima disaster.' },
    { id: 22, name: '2015 Nepal', lat: 28.15, lng: 84.71, mag: 7.8, desc: 'Also known as the Gorkha earthquake.' },
    { id: 23, name: '2023 Turkey-Syria', lat: 37.17, lng: 37.03, mag: 7.8, desc: 'Highly destructive recent earthquake.' }
];

function CursorTracker() {
    const [pos, setPos] = useState({ lat: 0, lng: 0 });
    
    useMapEvents({
        mousemove(e) {
            setPos({ lat: e.latlng.lat, lng: e.latlng.lng });
        }
    });

    return (
        <div className="absolute top-4 right-4 z-[400] bg-slate-900/80 backdrop-blur-md border border-amber-500/30 p-3 rounded-xl shadow-[0_0_15px_rgba(245,158,11,0.2)] flex items-center gap-3">
            <div className="p-1.5 bg-amber-500/10 rounded-md">
                <MapPin className="text-amber-400 w-4 h-4" />
            </div>
            <div className="text-xs font-mono text-slate-300 flex flex-col gap-0.5">
                <div>LAT: <span className="text-amber-400 font-bold ml-1">{pos.lat.toFixed(4)}°</span></div>
                <div>LNG: <span className="text-amber-400 font-bold ml-1">{pos.lng.toFixed(4)}°</span></div>
            </div>
        </div>
    );
}

export default function EarthquakeMap() {
    return (
        <div className="w-full max-w-7xl mx-auto mt-12 mb-16 animated-map-container px-4 sm:px-6 lg:px-8" style={{ animation: 'fadeInUp 0.8s ease both' }}>
            <div className="flex items-center gap-4 mb-6">
                <div 
                    className="p-3 rounded-xl border flex items-center justify-center shrink-0" 
                    style={{ background: 'rgba(245, 158, 11, 0.1)', borderColor: 'rgba(245, 158, 11, 0.3)', boxShadow: '0 0 20px rgba(245, 158, 11, 0.15)' }}
                >
                    <MapPin className="w-6 h-6 text-amber-500" />
                </div>
                <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">Global Seismic Hotspots</h2>
                    <p className="text-sm text-slate-400 mt-1">Historically devastating earthquakes and cursor coordinate tracking</p>
                </div>
            </div>

            <div className="w-full h-[550px] rounded-3xl overflow-hidden border border-slate-700/50 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative z-10 group">
                <div className="absolute inset-0 pointer-events-none rounded-3xl border border-amber-500/20 z-[500] mix-blend-overlay transition-opacity duration-500 group-hover:border-amber-500/40"></div>
                
                <MapContainer center={[20, 0]} zoom={2.5} style={{ width: '100%', height: '100%' }} minZoom={2}>
                    {/* Using CartoDB Dark Matter tile layer for a sleek, dark mode aesthetic */}
                    <TileLayer
                        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
                    />
                    
                    {HISTORICAL_QUAKES.map((quake) => (
                        <CircleMarker
                            key={quake.id}
                            center={[quake.lat, quake.lng]}
                            pathOptions={{ color: '#f59e0b', fillColor: '#ef4444', fillOpacity: 0.7, weight: 2 }}
                            radius={Math.max(5, (quake.mag - 6) * 4)} // Scale radius based on magnitude
                        >
                            <Popup className="custom-popup">
                                <div className="font-bold text-slate-800 text-sm mb-1">{quake.name}</div>
                                <div className="text-xs text-slate-600">Magnitude: <strong className="text-red-500 text-sm">{quake.mag}</strong></div>
                                <div className="text-xs text-slate-500 mt-2 italic leading-relaxed">{quake.desc}</div>
                            </Popup>
                        </CircleMarker>
                    ))}

                    <CursorTracker />
                </MapContainer>
            </div>
            
            {/* Custom map styles injected globally to style Leaflet popup safely in module */}
            <style>{`
                .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95) !important;
                    backdrop-filter: blur(8px);
                    border-radius: 16px !important;
                    border: 1px solid rgba(245, 158, 11, 0.4);
                    box-shadow: 0 10px 25px -5px rgba(245, 158, 11, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
                    padding: 2px !important;
                }
                .leaflet-popup-tip {
                    background: rgba(255, 255, 255, 0.95) !important;
                    box-shadow: none !important;
                }
                .leaflet-container {
                    background: #111827 !important; /* dark slate bg while loading tiles */
                    font-family: inherit !important;
                }
                .leaflet-control-zoom a {
                    background-color: rgba(15, 23, 42, 0.9) !important;
                    color: #cbd5e1 !important;
                    border-color: rgba(71, 85, 105, 0.5) !important;
                }
                .leaflet-control-zoom a:hover {
                    background-color: rgba(30, 41, 59, 1) !important;
                    color: #f59e0b !important;
                }
                .leaflet-control-attribution {
                    background: rgba(15, 23, 42, 0.6) !important;
                    color: #64748b !important;
                    backdrop-filter: blur(4px);
                }
                .leaflet-control-attribution a {
                    color: #94a3b8 !important;
                }
                @keyframes fadeInUp {
                    from { opacity: 0; transform: translateY(30px); }
                    to { opacity: 1; transform: translateY(0); }
                }
            `}</style>
        </div>
    );
}
