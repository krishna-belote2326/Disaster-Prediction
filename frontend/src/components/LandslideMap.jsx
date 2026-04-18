import React, { useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { MapPin, Mountain } from 'lucide-react';

const HISTORICAL_LANDSLIDES = [
    { id: 1,  name: '2008 Gansu Landslide, China',       lat: 34.85,  lng: 105.72, severity: 9.5, desc: 'Triggered by heavy rainfall. Over 1,700 lives lost in Zhouqu. Entire valleys buried under mud.' },
    { id: 2,  name: '1970 Huascarán Avalanche, Peru',    lat: -9.12,  lng: -77.61, severity: 10,  desc: 'A massive debris avalanche triggered by the 1970 Ancash earthquake. Buried the town of Yungay, ~20,000 killed.' },
    { id: 3,  name: '2014 Oso Landslide, USA',           lat: 48.28,  lng: -121.85, severity: 7.5, desc: 'Massive slide in Washington State. 43 people killed and over 49 homes destroyed.' },
    { id: 4,  name: '2013 Uttarakhand, India',           lat: 30.31,  lng: 78.03,  severity: 9,   desc: 'Monsoon-triggered landslides and floods. Over 5,000 officially confirmed dead, many more missing.' },
    { id: 5,  name: '1999 Vargas Landslide, Venezuela',  lat: 10.60,  lng: -66.83, severity: 9,   desc: 'Catastrophic debris flows after extreme rainfall. Between 10,000–30,000 people killed.' },
    { id: 6,  name: '2006 Southern Leyte, Philippines',  lat: 10.08,  lng: 125.00, severity: 8.5, desc: 'Massive debris landslide buried an entire village. Over 1,100 people died.' },
    { id: 7,  name: '1920 Haiyuan Landslides, China',    lat: 36.50,  lng: 105.70, severity: 9.8, desc: 'Triggered by a massive 8.5 M earthquake. Over 100,000 people buried alive.' },
    { id: 8,  name: '2016 Aranayake, Sri Lanka',         lat: 7.12,   lng: 80.55,  severity: 7,   desc: 'Monsoon-triggered landslide killed over 100 people and displaced thousands more.' },
    { id: 9,  name: '2010 Haiti Mudslides',              lat: 18.54,  lng: -72.33, severity: 8,   desc: 'Post-earthquake mudslides compounded massive destruction across the island.' },
    { id: 10, name: '2017 Freetown Mudslide, Sierra Leone', lat: 8.48, lng: -13.23, severity: 8.5, desc: 'Flash flooding and mudslides on Mount Sugar Loaf buried an entire suburb. Over 1,000 dead.' },
    { id: 11, name: '2018 Palu Liquefaction, Indonesia', lat: -0.90,  lng: 119.88, severity: 9,   desc: 'Post-earthquake liquefaction turned soil to quicksand, engulfing entire neighborhoods in Palu.' },
    { id: 12, name: '1962 Huascarán Ice Avalanche, Peru',lat: -9.10,  lng: -77.63, severity: 8.5, desc: 'Ice and rock avalanche from the Nevado Huascarán peak buried towns and killed ~4,000 people.' },
];

function CursorTracker() {
    const [pos, setPos] = useState({ lat: 0, lng: 0 });

    useMapEvents({
        mousemove(e) {
            setPos({ lat: e.latlng.lat, lng: e.latlng.lng });
        }
    });

    return (
        <div className="absolute top-4 right-4 z-[400] bg-slate-900/80 backdrop-blur-md border border-orange-500/30 p-3 rounded-xl shadow-[0_0_15px_rgba(249,115,22,0.2)] flex items-center gap-3">
            <div className="p-1.5 bg-orange-500/10 rounded-md">
                <MapPin className="text-orange-400 w-4 h-4" />
            </div>
            <div className="text-xs font-mono text-slate-300 flex flex-col gap-0.5">
                <div>LAT: <span className="text-orange-400 font-bold ml-1">{pos.lat.toFixed(4)}°</span></div>
                <div>LNG: <span className="text-orange-400 font-bold ml-1">{pos.lng.toFixed(4)}°</span></div>
            </div>
        </div>
    );
}

export default function LandslideMap() {
    return (
        <div className="w-full max-w-7xl mx-auto mt-12 mb-16 px-4 sm:px-6 lg:px-8" style={{ animation: 'fadeInUp 0.8s ease both' }}>
            <div className="flex items-center gap-4 mb-6">
                <div
                    className="p-3 rounded-xl border flex items-center justify-center shrink-0"
                    style={{ background: 'rgba(249, 115, 22, 0.1)', borderColor: 'rgba(249, 115, 22, 0.3)', boxShadow: '0 0 20px rgba(249, 115, 22, 0.15)' }}
                >
                    <Mountain className="w-6 h-6 text-orange-400" />
                </div>
                <div>
                    <h2 className="text-2xl font-black text-white tracking-tight">Global Landslide Hotspots</h2>
                    <p className="text-sm text-slate-400 mt-1">Major historical landslide events and high-risk slope zones worldwide</p>
                </div>
            </div>

            <div className="w-full h-[550px] rounded-3xl overflow-hidden border border-slate-700/50 shadow-[0_20px_50px_rgba(0,0,0,0.5)] relative z-10 group">
                <div className="absolute inset-0 pointer-events-none rounded-3xl border border-orange-500/20 z-[500] mix-blend-overlay transition-opacity duration-500 group-hover:border-orange-500/40"></div>

                <MapContainer center={[20, 20]} zoom={2.5} style={{ width: '100%', height: '100%' }} minZoom={2}>
                    <TileLayer
                        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    />

                    {HISTORICAL_LANDSLIDES.map((slide) => (
                        <CircleMarker
                            key={slide.id}
                            center={[slide.lat, slide.lng]}
                            pathOptions={{ color: '#fb923c', fillColor: '#ea580c', fillOpacity: 0.65, weight: 2 }}
                            radius={Math.max(6, (slide.severity - 6) * 5)}
                        >
                            <Popup className="custom-popup-orange">
                                <div className="font-bold text-slate-800 text-sm mb-1">{slide.name}</div>
                                <div className="text-xs text-slate-600">
                                    Severity: <strong className="text-orange-600 text-sm">{slide.severity}</strong>
                                </div>
                                <div className="text-xs text-slate-500 mt-2 italic leading-relaxed">{slide.desc}</div>
                            </Popup>
                        </CircleMarker>
                    ))}

                    <CursorTracker />
                </MapContainer>
            </div>

            <style>{`
                .custom-popup-orange .leaflet-popup-content-wrapper {
                    background: rgba(255, 255, 255, 0.95) !important;
                    backdrop-filter: blur(8px);
                    border-radius: 16px !important;
                    border: 1px solid rgba(249, 115, 22, 0.4);
                    box-shadow: 0 10px 25px -5px rgba(249, 115, 22, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
                    padding: 2px !important;
                }
                .custom-popup-orange .leaflet-popup-tip {
                    background: rgba(255, 255, 255, 0.95) !important;
                    box-shadow: none !important;
                }
            `}</style>
        </div>
    );
}
