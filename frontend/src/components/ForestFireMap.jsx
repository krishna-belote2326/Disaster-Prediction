import React, { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { MapPin, Flame } from 'lucide-react';

const HISTORICAL_WILDFIRES = [
    { id: 1, name: '2019-2020 Australian Black Summer', lat: -33.86, lng: 151.20, severity: 10, desc: 'Unprecedented bushfire season burning over 24 million hectares.' },
    { id: 2, name: '2023 Canadian Wildfires', lat: 53.93, lng: -116.57, severity: 9.5, desc: 'Record-breaking wildfire season affecting boreal forests across Canada.' },
    { id: 3, name: '1997 Indonesian Forest Fires', lat: -0.78, lng: 113.92, severity: 9, desc: 'Fires in Kalimantan and Sumatra causing widespread haze across Southeast Asia.' },
    { id: 4, name: '1910 Great Fire of 1910', lat: 47.50, lng: -116.00, severity: 8.5, desc: 'Known as the Big Blowup, burning 3 million acres in Idaho and Montana, USA.' },
    { id: 5, name: '1987 Black Dragon Fire', lat: 52.97, lng: 122.53, severity: 9, desc: 'One of the largest fires in modern history, burning heavily in China and Russia.' },
    { id: 6, name: '1939 Black Friday Bushfires', lat: -37.81, lng: 144.96, severity: 8.5, desc: 'Devastating bushfires in Victoria, Australia after a severe drought.' },
    { id: 7, name: '2020 California August Complex', lat: 39.77, lng: -122.80, severity: 9, desc: 'The largest single wildfire in recorded California history.' },
    { id: 8, name: '2010 Russian Wildfires', lat: 55.75, lng: 37.61, severity: 8.5, desc: 'Unprecedented heatwave triggered massive fires across western Russia.' },
    { id: 9, name: '1983 Ash Wednesday', lat: -37.82, lng: 140.77, severity: 8, desc: 'Disastrous fires in southeastern Australia driven by gale-force winds.' },
    { id: 10, name: '1988 Yellowstone Fires', lat: 44.42, lng: -110.58, severity: 7.5, desc: 'Historic fires that burned a massive portion of Yellowstone National Park, USA.' },
    { id: 11, name: '2017 Chile Wildfires', lat: -35.42, lng: -71.65, severity: 8, desc: 'Worst forest fires in modern Chilean history, destroying vast timber areas.' },
    { id: 12, name: '2021 Siberia Wildfires', lat: 61.00, lng: 100.00, severity: 9, desc: 'Massive taiga fires in Russia, sending smoke all the way to the North Pole.' },
    { id: 13, name: '2003 Portugal Wildfires', lat: 39.39, lng: -8.22, severity: 7.5, desc: 'Extreme European heatwave triggering extensive forest fires.' }
];

function CursorTracker() {
    const [pos, setPos] = useState({ lat: 0, lng: 0 });
    
    useMapEvents({
        mousemove(e) {
            setPos({ lat: e.latlng.lat, lng: e.latlng.lng });
        }
    });

    return (
        <div className="absolute top-4 right-4 z-[400] bg-slate-900/80 backdrop-blur-md border border-rose-500/30 p-3 rounded-xl shadow-[0_0_15px_rgba(244,63,94,0.2)] flex items-center gap-3">
            <div className="p-1.5 bg-rose-500/10 rounded-md">
                <MapPin className="text-rose-400 w-4 h-4" />
            </div>
            <div className="text-xs font-mono text-slate-300 flex flex-col gap-0.5">
                <div>LAT: <span className="text-rose-400 font-bold ml-1">{pos.lat.toFixed(4)}°</span></div>
                <div>LNG: <span className="text-rose-400 font-bold ml-1">{pos.lng.toFixed(4)}°</span></div>
            </div>
        </div>
    );
}

export default function ForestFireMap() {
    return (
        <div className="w-full max-w-7xl mx-auto mt-12 mb-16 animated-map-container px-4 sm:px-6 lg:px-8" style={{ animation: 'fadeInUp 0.8s ease both' }}>
            <div className="flex items-center gap-4 mb-6">
                <div 
                    className="p-3 rounded-xl border flex items-center justify-center shrink-0" 
                    style={{ background: 'rgba(244, 63, 94, 0.1)', borderColor: 'rgba(244, 63, 94, 0.3)', boxShadow: '0 0 20px rgba(244, 63, 94, 0.15)' }}
                >
                    <Flame className="w-6 h-6 text-rose-500" />
                </div>
                <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">Global Wildfire Hotspots</h2>
                    <p className="text-sm text-slate-400 mt-1">Satellite view showing global green forests and historic catastrophic wildfires (1900-Present)</p>
                </div>
            </div>

            <div className="w-full h-[550px] rounded-3xl overflow-hidden border border-slate-700/50 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative z-10 group">
                <div className="absolute inset-0 pointer-events-none rounded-3xl border border-rose-500/20 z-[500] mix-blend-overlay transition-opacity duration-500 group-hover:border-rose-500/40"></div>
                
                <MapContainer center={[20, 0]} zoom={2.5} style={{ width: '100%', height: '100%' }} minZoom={2} maxZoom={16}>
                    {/* Using Esri World Imagery to vividly show forests in natural green coloring */}
                    <TileLayer
                        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                        attribution='Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
                    />
                    
                    {HISTORICAL_WILDFIRES.map((fire) => (
                        <CircleMarker
                            key={fire.id}
                            center={[fire.lat, fire.lng]}
                            pathOptions={{ color: '#fb923c', fillColor: '#e11d48', fillOpacity: 0.8, weight: 2 }}
                            radius={Math.max(6, (fire.severity - 6) * 5)}
                        >
                            <Popup className="custom-popup-rose">
                                <div className="font-bold text-slate-800 text-sm mb-1 flex items-center gap-1">
                                    {fire.name}
                                </div>
                                <div className="text-xs text-slate-600">Devastation Scale: <strong className="text-rose-600 text-sm">{fire.severity}/10</strong></div>
                                <div className="text-xs text-slate-500 mt-2 italic leading-relaxed">{fire.desc}</div>
                            </Popup>
                        </CircleMarker>
                    ))}

                    <CursorTracker />
                </MapContainer>
            </div>
            
            <style>{`
                .custom-popup-rose .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95) !important;
                    backdrop-filter: blur(8px);
                    border-radius: 16px !important;
                    border: 1px solid rgba(244, 63, 94, 0.4);
                    box-shadow: 0 10px 25px -5px rgba(244, 63, 94, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
                    padding: 2px !important;
                }
                .custom-popup-rose .leaflet-popup-tip {
                    background: rgba(255, 255, 255, 0.95) !important;
                    box-shadow: none !important;
                }
            `}</style>
        </div>
    );
}
