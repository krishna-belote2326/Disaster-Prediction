import React from 'react';
import DisasterPredictor from '../components/DisasterPredictor';
import LandslideMap from '../components/LandslideMap';
import { Mountain, CloudRain, BarChart3, Leaf, Activity, Waves, Layers } from 'lucide-react';

export default function LandslideV2() {
    return (
        <div className="flex flex-col min-h-screen">
            <DisasterPredictor
                title="Landslide Risk Analyzer"
                description="Predict landslide risk using real environmental and geological parameters — rainfall, slope angle, soil saturation, vegetation cover, seismic activity, and proximity to water."
                disasterType="landslide_v2"
                themeColor="orange"
                icon={Mountain}
                featuresMeta={{
                    Rainfall_mm:         { icon: CloudRain, label: "Rainfall (mm)",           desc: "Recent precipitation level",            min: 0,   max: 500,  step: 1,   default: 80    },
                    Slope_Angle:         { icon: BarChart3, label: "Slope Angle (°)",         desc: "Terrain steepness in degrees",          min: 0,   max: 90,   step: 0.5, default: 25    },
                    Soil_Saturation:     { icon: Waves,     label: "Soil Saturation (%)",     desc: "Moisture content in soil",              min: 0,   max: 100,  step: 1,   default: 50    },
                    Vegetation_Cover:    { icon: Leaf,      label: "Vegetation Cover (%)",    desc: "Surface vegetation protecting slope",   min: 0,   max: 100,  step: 1,   default: 40    },
                    Earthquake_Activity: { icon: Activity,  label: "Earthquake Activity",     desc: "Recent seismic activity (0=No, 1=Yes)", min: 0,   max: 1,    step: 1,   default: 0     },
                    Proximity_to_Water:  { icon: Waves,     label: "Proximity to Water (m)",  desc: "Distance to river or water body",       min: 0,   max: 1000, step: 10,  default: 200   },
                    Soil_Type_Gravel:    { icon: Layers,    label: "Soil Type: Gravel",       desc: "Is soil type primarily Gravel? (0/1)", min: 0,   max: 1,    step: 1,   default: 0     },
                    Soil_Type_Sand:      { icon: Layers,    label: "Soil Type: Sand",         desc: "Is soil type primarily Sand? (0/1)",   min: 0,   max: 1,    step: 1,   default: 0     },
                    Soil_Type_Silt:      { icon: Layers,    label: "Soil Type: Silt",         desc: "Is soil type primarily Silt? (0/1)",   min: 0,   max: 1,    step: 1,   default: 0     },
                }}
            />

            <LandslideMap />
        </div>
    );
}
