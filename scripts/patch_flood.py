"""
Patch AgenticFlood.jsx:
1. Add MapMoveHandler component
2. Replace map section with layer-aware version (OSM rivers + villages + dams)
3. Replace results section with precision panel (PrecisionGauge + RiverRow + VillageCard)
"""
import re, pathlib

FILE = pathlib.Path("frontend/src/pages/AgenticFlood.jsx")
txt  = FILE.read_text(encoding="utf-8")

# ─── 1. Insert MapMoveHandler just before Main Component ─────────────────────
MAP_MOVE_HANDLER = """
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

"""

if "MapMoveHandler" not in txt:
    txt = txt.replace(
        "// ─── Main Component",
        MAP_MOVE_HANDLER + "// ─── Main Component"
    )

# ─── 2. Replace the legend + old map block ───────────────────────────────────
OLD_LEGEND_AND_MAP = re.compile(
    r'\s*\{/\* Global map for location selection \*/\}.*?(?=\s*\}\s*\)\s*\}\s*\n\s*\{/\* \u2500\u2500 Error)',
    re.DOTALL
)

NEW_MAP_BLOCK = """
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
            )}"""

txt = OLD_LEGEND_AND_MAP.sub(NEW_MAP_BLOCK, txt)

# ─── 3. Replace the Results section entirely ─────────────────────────────────
OLD_RESULTS = re.compile(
    r'\{/\* \u2500\u2500 Results \u2500\u2500 \*/\}.*?(?=\s*\n\s*\{/\* Re-analyze|\s*\n\s*<style)',
    re.DOTALL
)

NEW_RESULTS = """{/* ── Results ── */}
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
            )}"""

txt = OLD_RESULTS.sub(NEW_RESULTS, txt)

FILE.write_text(txt, encoding="utf-8")
print("Patched OK. Lines:", txt.count("\n"))
