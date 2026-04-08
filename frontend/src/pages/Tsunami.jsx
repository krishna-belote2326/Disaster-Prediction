import React from 'react';
import DisasterPredictor from '../components/DisasterPredictor';
import TsunamiMap from '../components/TsunamiMap';
import { Waves, Activity, ArrowDown, MapPin, Compass } from 'lucide-react';

export default function Tsunami() {
    return (
        <div className="flex flex-col min-h-screen">
            <DisasterPredictor
                title="Tsunami Detection Engine"
                description="Predict devastating tsunami wave generation based on submarine earthquake magnitude and depth. Uses NOAA tsunami dataset."
                disasterType="tsunami"
                themeColor="cyan"
                icon={Waves}
                featuresMeta={{
                    LATITUDE:     { icon: MapPin,    label: "Latitude",             desc: "Geographic coordinate (-90 to 90)",   min: -90, max: 90, step: 0.1, default: 35.0 },
                    LONGITUDE:    { icon: Compass,   label: "Longitude",            desc: "Geographic coordinate (-180 to 180)", min: -180, max: 180, step: 0.1, default: 139.0 },
                    EQ_MAGNITUDE: { icon: Activity,  label: "Seismic Magnitude",    desc: "Richter scale (0–10)",          min: 0,   max: 10,  step: 0.1, default: 7.5 },
                    EQ_DEPTH:     { icon: ArrowDown, label: "Focal Depth (km)",    desc: "Ocean floor rupture point",    min: 0,   max: 200, step: 1,   default: 20  }
                }}
            />
            
            <TsunamiMap />
        </div>
    );
}
