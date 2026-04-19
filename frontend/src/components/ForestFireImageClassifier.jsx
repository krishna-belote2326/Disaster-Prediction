import React, { useState } from 'react';
import { UploadCloud, Image as ImageIcon, Flame, CheckCircle, AlertTriangle, Info, Play } from 'lucide-react';

export default function ForestFireImageClassifier() {
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState('');

    const handleFileChange = (e) => {
        const selected = e.target.files[0];
        if (selected) {
            setFile(selected);
            setPreview(URL.createObjectURL(selected));
            setResult(null);
            setError('');
        }
    };

    const handlePredict = async () => {
        if (!file) return;
        setLoading(true);
        setError('');
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const token = localStorage.getItem('token');
            const res = await fetch('http://127.0.0.1:5000/api/predict/forestfire/image', {
                method: 'POST',
                headers: {
                    ...(token && { 'Authorization': `Bearer ${token}` })
                },
                body: formData
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Server error');
            setResult(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full max-w-6xl mx-auto space-y-6 px-4">
            <div className="bg-slate-800/40 border border-slate-700/50 backdrop-blur-md rounded-2xl p-6 lg:p-8">
                <div className="mb-6 flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-rose-500/20 text-rose-400 flex items-center justify-center border border-rose-500/30 shadow-[0_0_15px_rgba(244,63,94,0.2)]">
                        <ImageIcon className="w-5 h-5" />
                    </div>
                    <div>
                        <h2 className="text-xl font-bold tracking-tight text-white">Visual Image Detection</h2>
                        <p className="text-sm text-slate-400">Classify structural components indicating active forest fires in localized visual scenes.</p>
                    </div>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    {/* Left Panel: Upload Area */}
                    <div className="space-y-4">
                        <label className={`block w-full rounded-2xl border-2 border-dashed ${file ? 'border-rose-500/50 bg-rose-500/5' : 'border-slate-600 hover:border-slate-500 hover:bg-slate-800/60'} transition-all cursor-pointer overflow-hidden p-1`}>
                            <input type="file" className="hidden" accept="image/png, image/jpeg, image/jpg, image/bmp" onChange={handleFileChange} />
                            
                            {preview ? (
                                <div className="relative w-full h-64 sm:h-72 bg-slate-900 rounded-xl flex items-center justify-center">
                                    <img src={preview} alt="Upload preview" className="max-w-full max-h-full object-contain rounded-xl" />
                                </div>
                            ) : (
                                <div className="flex flex-col items-center justify-center h-64 sm:h-72 text-slate-400">
                                    <UploadCloud className="w-12 h-12 mb-4 text-slate-500" />
                                    <span className="font-semibold text-slate-300">Click to upload image</span>
                                    <span className="text-xs mt-2">Supports JPG, PNG, BMP</span>
                                </div>
                            )}
                        </label>
                        
                        <button 
                            onClick={handlePredict} 
                            disabled={!file || loading}
                            className={`w-full py-4 rounded-xl flex items-center justify-center gap-2 font-bold text-lg transition-all ${
                                !file 
                                    ? 'bg-slate-700 text-slate-400 cursor-not-allowed' 
                                    : 'bg-gradient-to-r from-rose-600 to-red-600 text-white hover:from-rose-500 hover:to-red-500 shadow-[0_0_20px_rgba(225,29,72,0.4)]'
                            }`}
                        >
                            {loading ? <UploadCloud className="w-6 h-6 animate-pulse" /> : <Play className="w-6 h-6 fill-current" />}
                            {loading ? 'Analyzing...' : 'Execute Classification'}
                        </button>
                        
                        {error && (
                            <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-sm flex gap-2">
                                <AlertTriangle className="w-5 h-5 shrink-0" />
                                {error}
                            </div>
                        )}
                    </div>

                    {/* Right Panel: Results */}
                    <div className="bg-slate-900/50 rounded-2xl border border-slate-700 p-6 flex flex-col h-full relative overflow-hidden">
                        {/* Shimmer effect when loading */}
                        {loading && (
                            <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent -translate-x-full animate-[shimmer_1.5s_infinite] pointer-events-none" />
                        )}
                        
                        <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest mb-6">Inference Results</h3>
                        
                        {!result && !loading ? (
                            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-3">
                                <ImageIcon className="w-12 h-12 opacity-50" />
                                <p>Upload an image to see detection metrics.</p>
                            </div>
                        ) : result ? (
                            <div className="flex-1 space-y-6 animate-fadeIn">
                                {/* Summary Box */}
                                <div className={`p-5 rounded-xl border ${result.prediction === 'Fire' ? 'bg-red-500/10 border-red-500/30 shadow-[0_0_30px_rgba(239,68,68,0.15)]' : 'bg-emerald-500/10 border-emerald-500/30 shadow-[0_0_30px_rgba(16,185,129,0.15)]'} flex items-center gap-4`}>
                                    <div className={`p-3 rounded-xl ${result.prediction === 'Fire' ? 'bg-red-500/20 text-red-500' : 'bg-emerald-500/20 text-emerald-500'}`}>
                                        {result.prediction === 'Fire' ? <Flame className="w-8 h-8" /> : <CheckCircle className="w-8 h-8" />}
                                    </div>
                                    <div>
                                        <div className="text-3xl font-black text-white">{result.prediction} Detected</div>
                                        <div className={`text-sm mt-1 font-bold ${result.prediction === 'Fire' ? 'text-red-400' : 'text-emerald-400'}`}>
                                            Confidence: {(result.confidence * 100).toFixed(1)}%
                                        </div>
                                    </div>
                                </div>
                                
                                <div className="space-y-3">
                                    <div className="flex justify-between items-end mb-1">
                                        <span className="text-sm text-slate-400">Fire Probability</span>
                                        <span className="text-sm font-bold text-rose-400">{(result.fire_probability * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="w-full bg-slate-800 rounded-full h-2">
                                        <div className="bg-rose-500 h-2 rounded-full transition-all duration-1000" style={{ width: `${result.fire_probability * 100}%` }}></div>
                                    </div>
                                </div>
                                
                                {result.explanation && (
                                    <div className="mt-8 p-5 bg-slate-900 border border-slate-700/50 rounded-xl">
                                        <div className="flex items-center gap-2 mb-3">
                                            <Info className="w-4 h-4 text-purple-400" />
                                            <h4 className="text-sm font-bold text-white uppercase tracking-wider">Model Explanation</h4>
                                        </div>
                                        <p className="text-slate-300 text-sm leading-relaxed">{result.explanation.interpretation}</p>
                                    </div>
                                )}
                            </div>
                        ) : null}
                    </div>
                </div>
            </div>
            <style>{`
                @keyframes shimmer {
                    100% { transform: translateX(100%); }
                }
                @keyframes fadeIn {
                    from { opacity: 0; transform: translateY(10px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                .animate-fadeIn {
                    animation: fadeIn 0.4s ease-out forwards;
                }
            `}</style>
        </div>
    );
}
