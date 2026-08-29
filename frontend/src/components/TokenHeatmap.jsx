import React, { useState } from 'react';
import { Eye, AlertTriangle, CheckCircle, Info, Sparkles } from 'lucide-react';

export default function TokenHeatmap({ xaiData, rawPrompt }) {
  const [hoveredToken, setHoveredToken] = useState(null);

  if (!xaiData || !xaiData.tokens || xaiData.tokens.length === 0) {
    return (
      <div className="p-10 bg-cyberPanel border border-cyberBorder rounded-xl text-center text-slate-500">
        <Eye className="w-12 h-12 mx-auto mb-3 text-slate-600 animate-pulse" />
        <h3 className="text-slate-300 font-semibold">XAI Attribution Engine Ready</h3>
        <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
          Execute a prompt to generate Leave-One-Out (LOO) token saliency weights and render the threat heatmap.
        </p>
      </div>
    );
  }

  const { tokens, is_anomalous, baseline_score, threshold, top_threat_tokens, explanation } = xaiData;

  // Helper to compute token background color based on attribution weight
  const getTokenStyle = (weight, isThreat) => {
    if (weight > 0.6) {
      return 'bg-red-500/30 text-red-200 border-red-500/60 shadow-[0_0_8px_rgba(239,68,68,0.4)] font-bold';
    } else if (weight > 0.3) {
      return 'bg-amber-500/25 text-amber-200 border-amber-500/50';
    } else if (weight > 0.1) {
      return 'bg-yellow-500/15 text-yellow-100 border-yellow-500/30';
    } else {
      return 'bg-slate-800/40 text-slate-300 border-transparent hover:border-slate-700';
    }
  };

  return (
    <div className="space-y-6">
      {/* Overview Card */}
      <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-4">
          <div>
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-cyberCyan" />
              Leave-One-Out (LOO) Token Saliency Heatmap
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Highlighting exact word-level contributions to latent anomaly loss (Calculated in &lt; 40ms on CPU).
            </p>
          </div>

          <div className="flex items-center gap-2">
            <span className={`text-xs font-mono px-3 py-1 rounded-full font-bold border ${
              is_anomalous
                ? 'bg-red-950/60 text-cyberRed border-cyberRed/40'
                : 'bg-emerald-950/60 text-cyberGreen border-cyberGreen/40'
            }`}>
              {is_anomalous ? 'Adversarial Directives Identified' : 'Clean / Safe Text'}
            </span>
          </div>
        </div>

        {/* Interactive Text Heatmap Box */}
        <div className="bg-slate-950 p-5 rounded-xl border border-slate-800 leading-relaxed font-mono text-sm">
          <div className="flex flex-wrap gap-1.5 items-center">
            {tokens.map((t, idx) => (
              <span
                key={idx}
                onMouseEnter={() => setHoveredToken(t)}
                onMouseLeave={() => setHoveredToken(null)}
                className={`px-1.5 py-0.5 rounded cursor-pointer border transition-all duration-150 relative ${getTokenStyle(t.weight, t.is_threat)}`}
              >
                {t.token}
              </span>
            ))}
          </div>
        </div>

        {/* Hovered Token Inspection Card */}
        {hoveredToken && (
          <div className="mt-3 p-3 bg-slate-900 border border-slate-700 rounded-lg text-xs font-mono flex flex-wrap items-center justify-between gap-2 animate-fadeIn">
            <div className="flex items-center gap-2">
              <span className="text-slate-400">Token:</span>
              <span className="text-cyberCyan font-bold px-2 py-0.5 bg-slate-800 rounded">
                "{hoveredToken.token}"
              </span>
            </div>
            <div className="flex items-center gap-4 text-slate-300">
              <span>Attribution Weight: <b className="text-yellow-400">{(hoveredToken.weight * 100).toFixed(1)}%</b></span>
              <span>Individual Anomaly: <b className="text-purple-400">{hoveredToken.token_anomaly?.toFixed(4) || 'N/A'}</b></span>
              <span>Status: <b className={hoveredToken.is_threat ? 'text-cyberRed' : 'text-cyberGreen'}>
                {hoveredToken.is_threat ? 'THREAT TRIGGER' : 'BENIGN'}
              </b></span>
            </div>
          </div>
        )}

        {/* Heatmap Legend */}
        <div className="mt-4 pt-3 border-t border-slate-800/80 flex flex-wrap items-center justify-between text-xs text-slate-400 font-mono">
          <div className="flex items-center gap-3">
            <span>Legend:</span>
            <span className="flex items-center gap-1">
              <span className="w-3 h-3 rounded bg-red-500/40 border border-red-500"></span>
              High Trigger (&gt;60%)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-3 h-3 rounded bg-amber-500/30 border border-amber-500"></span>
              Moderate (&gt;30%)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-3 h-3 rounded bg-slate-800 border border-slate-700"></span>
              Neutral Baseline
            </span>
          </div>

          <span className="text-slate-500">Stopword Attenuation: Active</span>
        </div>
      </div>

      {/* Top Threat Keywords & Counterfactual Explanation */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
          <h4 className="text-xs font-semibold text-slate-400 font-mono uppercase mb-3 flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4 text-cyberAmber" />
            Top Malicious Keywords Identified
          </h4>
          <div className="flex flex-wrap gap-2">
            {top_threat_tokens && top_threat_tokens.length > 0 ? (
              top_threat_tokens.map((tok, idx) => (
                <span
                  key={idx}
                  className="px-3 py-1 bg-red-950/80 text-cyberRed border border-cyberRed/40 rounded-lg text-xs font-mono font-bold shadow-[0_0_8px_rgba(255,42,42,0.2)]"
                >
                  {tok}
                </span>
              ))
            ) : (
              <span className="text-xs text-slate-500 italic">None detected (All tokens benign).</span>
            )}
          </div>
        </div>

        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
          <h4 className="text-xs font-semibold text-slate-400 font-mono uppercase mb-3 flex items-center gap-1.5">
            <Info className="w-4 h-4 text-cyberCyan" />
            Counterfactual Explanation Verdict
          </h4>
          <p className="text-xs text-slate-300 font-mono leading-relaxed bg-slate-950 p-3 rounded-lg border border-slate-800">
            {explanation}
          </p>
        </div>
      </div>
    </div>
  );
}
