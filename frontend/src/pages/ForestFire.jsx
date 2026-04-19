import React, { useState } from 'react';
import DisasterPredictor from '../components/DisasterPredictor';
import ForestFireMap from '../components/ForestFireMap';
import ForestFireImageClassifier from '../components/ForestFireImageClassifier';
import { Flame, Wind, Droplets, ThermometerSun, Activity, Image as ImageIcon, Database } from 'lucide-react';

export default function ForestFire() {
    const [activeTab, setActiveTab] = useState('data');

    return (
        <div className="flex flex-col min-h-screen">
            <div className="w-full bg-slate-900/50 border-b border-slate-800/50 sticky top-16 z-20 backdrop-blur-md">
                <div className="max-w-6xl mx-auto px-4 py-4 flex gap-2 overflow-x-auto no-scrollbar">
                    <button 
                        onClick={() => setActiveTab('data')}
                        className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold transition-all whitespace-nowrap ${activeTab === 'data' ? 'bg-rose-500 text-white shadow-lg shadow-rose-500/20' : 'bg-slate-800/50 text-slate-400 hover:text-white hover:bg-slate-700'}`}
                    >
                        <Database className="w-4 h-4" /> Tabular Risk Engine
                    </button>
                    <button 
                        onClick={() => setActiveTab('image')}
                        className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold transition-all whitespace-nowrap ${activeTab === 'image' ? 'bg-rose-500 text-white shadow-lg shadow-rose-500/20' : 'bg-slate-800/50 text-slate-400 hover:text-white hover:bg-slate-700'}`}
                    >
                        <ImageIcon className="w-4 h-4" /> CNN Image Analysis
                    </button>
                </div>
            </div>

            <div className="mt-8 transition-all animate-fadeIn">
                {activeTab === 'data' ? (
                    <DisasterPredictor
                        title="Wildfire Risk Engine"
                        description="Analyze forest fire danger using fire weather indices and meteorological data from the UCI Forest Fire dataset."
                        disasterType="forestfire"
                        themeColor="rose"
                        icon={Flame}
                        featuresMeta={{
                            FFMC: { icon: Activity,       label: "FFMC",               desc: "Fine Fuel Moisture Code",   min: 18,  max: 100, step: 1,   default: 90  },
                            DMC:  { icon: Activity,       label: "DMC",                desc: "Duff Moisture Code",        min: 1,   max: 300, step: 1,   default: 110 },
                            DC:   { icon: Activity,       label: "DC",                 desc: "Drought Code",              min: 7,   max: 860, step: 1,   default: 500 },
                            ISI:  { icon: Activity,       label: "ISI",                desc: "Initial Spread Index",      min: 0,   max: 60,  step: 0.1, default: 8.5 },
                            temp: { icon: ThermometerSun, label: "Temperature (°C)",   desc: "Current ambient heat",      min: 2,   max: 40,  step: 0.5, default: 25  },
                            RH:   { icon: Droplets,       label: "Relative Humidity",  desc: "Air moisture (%)",          min: 15,  max: 100, step: 1,   default: 45  },
                            wind: { icon: Wind,           label: "Wind Speed (km/h)",  desc: "Atmospheric air velocity",  min: 0.4, max: 10,  step: 0.1, default: 4.0 },
                            rain: { icon: Droplets,       label: "Rainfall (mm/m²)",   desc: "Recent precipitation",      min: 0,   max: 7,   step: 0.1, default: 0.0 }
                        }}
                    />
                ) : (
                    <ForestFireImageClassifier />
                )}
            </div>
            
            <ForestFireMap />
        </div>
    );
}
