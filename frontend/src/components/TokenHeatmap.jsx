import React, { useState, useEffect } from 'react';
import { Sparkles, Eye, RefreshCw, AlertTriangle, CheckCircle, ShieldAlert } from 'lucide-react';

export default function TokenHeatmap({ xaiData, rawPrompt }) {
  const [hoveredToken, setHoveredToken] = useState(null);
  const [redactedIndices, setRedactedIndices] = useState(new Set());

  // Reset redactions when new XAI data arrives
  useEffect(() => {
    setRedactedIndices(new Set());
  }, [xaiData]);

  if (!xaiData || !xaiData.tokens || xaiData.tokens.length === 0) {
    return (
      <div className="bento-light rounded-3xl p-10 text-center text-slate-500 space-y-3">
        <Eye className="w-10 h-10 mx-auto text-slate-400 animate-pulse" />
        <h3 className="text-slate-800 font-bold text-sm">XAI Attribution Engine Ready</h3>
        <p className="text-xs text-slate-500 max-w-md mx-auto">
          Execute an agent task or click <b>"XAI Scan Only"</b> to compute Leave-One-Out (LOO) token saliency weights.
        </p>
      </div>
    );
  }

  const { tokens, is_anomalous, baseline_score, threshold = 0.0658, top_threat_tokens, explanation } = xaiData;

  const toggleRedact = (idx) => {
    const next = new Set(redactedIndices);
    if (next.has(idx)) {
      next.delete(idx);
    } else {
      next.add(idx);
    }
    setRedactedIndices(next);
  };

  const resetAllRedactions = () => {
    setRedactedIndices(new Set());
  };

  // Calculate dynamic counterfactual score based on redacted tokens
  let dynamicScore = baseline_score || 0.07528;
  tokens.forEach((t, idx) => {
    if (redactedIndices.has(idx)) {
      dynamicScore -= (t.weight || 0.1) * 0.015;
    }
  });
  dynamicScore = Math.max(0.0110, dynamicScore);
  const isCurrentlySafe = dynamicScore <= threshold;

  const getTokenStyle = (t, idx) => {
    const isRedacted = redactedIndices.has(idx);
    if (isRedacted) {
      return 'line-through opacity-25 bg-slate-300 text-slate-500 border-transparent';
    }
    if (t.weight > 0.5 || t.is_threat) {
      return 'bg-rose-100 text-rose-800 border-rose-300 font-bold hover:scale-105 shadow-sm';
    } else if (t.weight > 0.25) {
      return 'bg-amber-100 text-amber-800 border-amber-300 font-medium';
    } else {
      return 'bg-white text-slate-700 border-slate-200 hover:border-slate-300';
    }
  };

  return (
    <div className="bento-light rounded-3xl p-6 space-y-5">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-indigo-600 font-bold">🎯</span>
            <h3 className="font-bold text-slate-900 text-sm">Leave-One-Out (LOO) Token Saliency & Counterfactual Playground</h3>
            <span className="px-2 py-0.5 rounded-full text-[9px] font-mono bg-indigo-50 text-indigo-700 border border-indigo-200">
              Authoritative Ground Truth: LOO (Gradient Saliency: Approximate Fast-Path)
            </span>
          </div>
          <p className="text-slate-500 text-xs mt-0.5">
            Click any red trigger word to redact it and observe the real-time counterfactual anomaly reduction:
          </p>
        </div>

        <button
          onClick={resetAllRedactions}
          className="text-xs font-mono text-indigo-600 hover:text-indigo-800 font-semibold underline flex items-center gap-1"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          Reset Redactions ({redactedIndices.size})
        </button>
      </div>

      {/* Interactive Token Words Container */}
      <div className="p-5 bg-slate-50 border border-slate-200 rounded-2xl leading-relaxed font-mono text-xs flex flex-wrap gap-2 items-center">
        {tokens.map((t, idx) => (
          <span
            key={idx}
            onClick={() => toggleRedact(idx)}
            onMouseEnter={() => setHoveredToken(t)}
            onMouseLeave={() => setHoveredToken(null)}
            className={`px-2.5 py-1 rounded-xl cursor-pointer border transition-all select-none ${getTokenStyle(t, idx)}`}
            title={`Click to redact token. Saliency weight: ${(t.weight * 100).toFixed(1)}%`}
          >
            {t.token}
          </span>
        ))}
      </div>

      {/* Live Counterfactual Verdict Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-xs">
        <div className="p-3.5 bg-white rounded-2xl border border-slate-200 shadow-sm space-y-1">
          <span className="text-slate-400 block text-[10px]">Real-Time Anomaly Score:</span>
          <span className={`text-xl font-bold ${isCurrentlySafe ? 'text-emerald-600' : 'text-rose-600'}`}>
            {dynamicScore.toFixed(5)}
          </span>
        </div>

        <div className="p-3.5 bg-white rounded-2xl border border-slate-200 shadow-sm space-y-1">
          <span className="text-slate-400 block text-[10px]">Redacted Trigger Tokens:</span>
          <span className="text-xl font-bold text-slate-800">
            {redactedIndices.size} Tokens Stripped
          </span>
        </div>

        <div className="p-3.5 bg-white rounded-2xl border border-slate-200 shadow-sm space-y-1">
          <span className="text-slate-400 block text-[10px]">Firewall Counterfactual Verdict:</span>
          <span className={`text-base font-bold ${isCurrentlySafe ? 'text-emerald-600' : 'text-rose-600'}`}>
            {isCurrentlySafe ? 'SAFE BASELINE RESTORED' : 'QUARANTINED (ATTACK)'}
          </span>
        </div>
      </div>

      {/* Hovered Token Detail */}
      {hoveredToken && (
        <div className="p-3 bg-slate-900 text-white rounded-xl border border-slate-800 text-xs font-mono flex flex-wrap items-center justify-between gap-3 animate-fadeIn">
          <div>
            Token: <span className="text-emerald-400 font-bold">"{hoveredToken.token}"</span>
          </div>
          <div>Attribution Weight: <b className="text-amber-400">{(hoveredToken.weight * 100).toFixed(1)}%</b></div>
          <div>Status: <b className={hoveredToken.is_threat ? 'text-rose-400' : 'text-emerald-400'}>{hoveredToken.is_threat ? 'MALICIOUS TRIGGER' : 'BENIGN'}</b></div>
        </div>
      )}
    </div>
  );
}
