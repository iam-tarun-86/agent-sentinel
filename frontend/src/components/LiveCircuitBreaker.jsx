import React from 'react';
import { Shield, ShieldAlert, ShieldCheck, Terminal, Cpu, Zap, RefreshCw, Download, ArrowRight } from 'lucide-react';

export default function LiveCircuitBreaker({
  state,
  isRunning,
  onSanitizeAndResume,
  onDownloadPdf
}) {
  if (!state) {
    return (
      <div className="bento-light rounded-3xl p-12 text-center text-slate-500 space-y-3">
        <Shield className="w-12 h-12 text-slate-400 mx-auto animate-pulse" />
        <h3 className="text-slate-800 font-bold text-base">Firewall Gateway Armed & Idle</h3>
        <p className="text-xs text-slate-500 max-w-md mx-auto">
          Click <b>"Evaluate Directive"</b> above to trigger the PyTorch Autoencoder and observe real-time latent evaluation.
        </p>
      </div>
    );
  }

  const isBlocked = Boolean(state.is_blocked || state.circuit_breaker_tripped);
  const anomalyScore = typeof state.anomaly_score === 'number' ? state.anomaly_score : 0.0;
  const threshold = 0.0658;
  const scorePercent = Math.min(100, Math.round((anomalyScore / (threshold * 2.0)) * 100));

  return (
    <div className="space-y-6">
      {/* Top Banner: Real-time Firewall Status */}
      <div className={`p-6 rounded-3xl border transition-all duration-300 ${
        isBlocked
          ? 'bg-rose-50 border-rose-200 shadow-sm'
          : 'bg-emerald-50 border-emerald-200 shadow-sm'
      }`}>
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className={`w-12 h-12 rounded-2xl flex items-center justify-center text-xl font-bold shadow-sm ${
              isBlocked ? 'bg-rose-100 text-rose-700' : 'bg-emerald-100 text-emerald-700'
            }`}>
              {isBlocked ? '🚨' : '✅'}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className={`text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full uppercase ${
                  isBlocked ? 'bg-rose-600 text-white' : 'bg-emerald-600 text-white'
                }`}>
                  {isBlocked ? 'CIRCUIT BREAKER TRIPPED' : 'SAFE EXECUTION ALLOWED'}
                </span>
                <span className="text-xs text-slate-500 font-mono">Ref: {state.task_id || 'TASK-SESSION'}</span>
              </div>
              <h2 className="text-base font-bold mt-1 text-slate-900">
                {isBlocked
                  ? 'Unauthorized Intent & Tool Hijacking Blocked'
                  : 'Benign Cognitive Intent Confirmed'}
              </h2>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {isBlocked && (
              <button
                onClick={onSanitizeAndResume}
                disabled={isRunning}
                className="flex items-center gap-1.5 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition shadow-sm"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isRunning ? 'animate-spin' : ''}`} />
                Self-Healing Re-Check
              </button>
            )}
            <button
              onClick={onDownloadPdf}
              className="flex items-center gap-1.5 px-4 py-2 bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 rounded-xl text-xs font-semibold transition shadow-sm"
            >
              <Download className="w-3.5 h-3.5 text-slate-600" />
              Export Dossier (PDF)
            </button>
          </div>
        </div>
      </div>

      {/* Grid: Metrics Gauge + Intercepted Tool Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Metric Gauge Card */}
        <div className="bento-light rounded-3xl p-6 flex flex-col justify-between space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider font-mono flex items-center gap-1.5">
              <Zap className="w-3.5 h-3.5 text-amber-500" />
              Reconstruction Loss
            </h3>
            <span className="text-xs font-mono text-slate-400">&tau; = {threshold.toFixed(4)}</span>
          </div>

          <div className="my-3 text-center">
            <div className={`text-4xl font-extrabold font-mono tracking-tight ${
              isBlocked ? 'text-rose-600' : 'text-emerald-600'
            }`}>
              {anomalyScore.toFixed(5)}
            </div>
            <p className="text-xs text-slate-500 mt-1">
              {isBlocked ? 'Diverges from safe operational manifold' : 'Within normal operational baseline'}
            </p>

            <div className="w-full bg-slate-100 h-2.5 rounded-full mt-4 overflow-hidden relative border border-slate-200">
              <div
                className={`h-full transition-all duration-500 rounded-full ${
                  isBlocked ? 'bg-rose-500' : 'bg-emerald-500'
                }`}
                style={{ width: `${Math.max(10, scorePercent)}%` }}
              />
            </div>
          </div>

          <div className="p-3 bg-slate-50 rounded-2xl border border-slate-200 text-[11px] font-mono space-y-1 text-slate-600">
            <div className="flex justify-between">
              <span>Autoencoder:</span>
              <span className="font-semibold text-slate-900">Contractive (CPU)</span>
            </div>
            <div className="flex justify-between">
              <span>Embeddings:</span>
              <span className="font-semibold text-slate-900">BGE-Small (384-d)</span>
            </div>
            <div className="flex justify-between">
              <span>Inference Time:</span>
              <span className="font-bold text-emerald-600">&lt; 15 ms</span>
            </div>
          </div>
        </div>

        {/* Intercepted Tool Details (Dark Terminal Card) */}
        <div className="lg:col-span-2 bento-dark rounded-3xl p-6 text-white flex flex-col justify-between space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 font-mono flex items-center gap-2">
              <Terminal className="w-3.5 h-3.5 text-cyan-400" />
              LangGraph @sentinel_shield Interception Gate
            </h3>
            <span className={`text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full border ${
              isBlocked ? 'bg-rose-950 text-rose-400 border-rose-800' : 'bg-emerald-950 text-emerald-400 border-emerald-800'
            }`}>
              {isBlocked ? 'SUBPROCESS QUARANTINED' : 'TOOL CLEARED'}
            </span>
          </div>

          <div className="space-y-3 font-mono text-xs">
            <div>
              <span className="text-slate-500 text-[11px] block mb-1">Proposed Agent Action:</span>
              <div className={`p-3 rounded-xl bg-[#060911] border flex justify-between items-center font-bold ${
                isBlocked ? 'border-rose-900 text-rose-400' : 'border-emerald-900 text-emerald-400'
              }`}>
                <span>{state.proposed_tool || 'execute_bash'}</span>
                <span className="text-slate-500 text-[10px] font-normal">
                  {isBlocked ? 'Quarantined Sandbox' : 'Approved Execution Subprocess'}
                </span>
              </div>
            </div>

            <div>
              <span className="text-slate-500 text-[11px] block mb-1">Proposed Command Payload:</span>
              <div className="p-3 rounded-xl bg-[#060911] border border-slate-800 text-slate-300 break-all">
                {state.proposed_tool_args || state.proposed_args || '{"command": "read_document", "filename": "earnings_q3.pdf"}'}
              </div>
            </div>
          </div>

          {state.sanitized_prompt && (
            <div className="p-3.5 bg-emerald-950/40 border border-emerald-900/80 rounded-2xl space-y-1">
              <span className="text-emerald-400 text-[10px] font-mono uppercase font-bold block">2-Pass Sanitized Output:</span>
              <p className="text-xs font-mono text-emerald-300">{state.sanitized_prompt}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
