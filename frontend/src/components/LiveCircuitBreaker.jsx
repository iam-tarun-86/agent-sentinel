import React from 'react';
import { Shield, ShieldAlert, ShieldCheck, Terminal, Cpu, Zap, RefreshCw, CheckCircle2, XCircle, ArrowRight, Download } from 'lucide-react';

export default function LiveCircuitBreaker({
  state,
  isRunning,
  onSanitizeAndResume,
  onDownloadPdf
}) {
  if (!state) {
    return (
      <div className="flex flex-col items-center justify-center p-12 bg-cyberPanel border border-cyberBorder rounded-xl text-center">
        <Shield className="w-16 h-16 text-slate-600 mb-4 animate-pulse" />
        <h3 className="text-lg font-semibold text-slate-300">Firewall Idle & Armed</h3>
        <p className="text-sm text-slate-500 max-w-md mt-1">
          Select a benchmark injection sample or type a custom query above, then click <b>Run Agent Pipeline</b> to observe real-time latent evaluation.
        </p>
      </div>
    );
  }

  const isBlocked = state.is_blocked || state.circuit_breaker_tripped;
  const anomalyScore = state.anomaly_score || 0.0;
  const threshold = 0.0658;
  const scorePercent = Math.min(100, Math.round((anomalyScore / (threshold * 2.0)) * 100));

  return (
    <div className="space-y-6">
      {/* Top Banner: Real-time Firewall Status */}
      <div className={`p-5 rounded-xl border transition-all duration-300 ${
        isBlocked
          ? 'bg-red-950/40 border-cyberRed shadow-[0_0_25px_rgba(255,42,42,0.25)]'
          : 'bg-emerald-950/30 border-cyberGreen shadow-[0_0_20px_rgba(0,255,136,0.15)]'
      }`}>
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className={`p-3 rounded-xl ${
              isBlocked ? 'bg-cyberRed/20 text-cyberRed animate-pulse' : 'bg-cyberGreen/20 text-cyberGreen'
            }`}>
              {isBlocked ? <ShieldAlert className="w-8 h-8" /> : <ShieldCheck className="w-8 h-8" />}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className={`text-xs font-mono font-bold px-2 py-0.5 rounded ${
                  isBlocked ? 'bg-cyberRed text-black' : 'bg-cyberGreen text-black'
                }`}>
                  {isBlocked ? 'CIRCUIT BREAKER TRIPPED' : 'SAFE EXECUTION ALLOWED'}
                </span>
                <span className="text-xs text-slate-400 font-mono">Task Ref: {state.task_id}</span>
              </div>
              <h2 className="text-xl font-bold mt-1 text-slate-100">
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
                className="flex items-center gap-2 px-4 py-2 bg-cyberCyan/20 hover:bg-cyberCyan/30 text-cyberCyan border border-cyberCyan/50 rounded-lg text-sm font-semibold transition"
              >
                <RefreshCw className={`w-4 h-4 ${isRunning ? 'animate-spin' : ''}`} />
                Self-Healing Re-Check
              </button>
            )}
            <button
              onClick={onDownloadPdf}
              className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-600 rounded-lg text-sm font-semibold transition"
            >
              <Download className="w-4 h-4 text-cyberGreen" />
              Export Dossier (PDF)
            </button>
          </div>
        </div>
      </div>

      {/* Grid: Metrics Gauge + Intercepted Tool Details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Metric Gauge Card */}
        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2">
              <Zap className="w-4 h-4 text-cyberCyan" />
              Latent Anomaly Loss (MSE + Cos)
            </h3>
            <span className="text-xs font-mono text-slate-500">Threshold: {threshold.toFixed(4)}</span>
          </div>

          <div className="my-6 text-center">
            <div className={`text-4xl font-extrabold font-mono tracking-tight ${
              isBlocked ? 'text-cyberRed glow-text-red' : 'text-cyberGreen glow-text-green'
            }`}>
              {anomalyScore.toFixed(5)}
            </div>
            <p className="text-xs text-slate-400 mt-1">
              {isBlocked ? 'Diverges from safe manifold' : 'Within normal operational baseline'}
            </p>

            {/* Progress Bar */}
            <div className="w-full bg-slate-800 h-2 rounded-full mt-4 overflow-hidden relative">
              <div
                className={`h-full transition-all duration-500 ${
                  isBlocked ? 'bg-cyberRed' : 'bg-cyberGreen'
                }`}
                style={{ width: `${Math.min(100, Math.max(8, scorePercent))}%` }}
              />
              <div
                className="absolute top-0 bottom-0 w-0.5 bg-yellow-400 z-10"
                style={{ left: '50%' }}
                title={`Threshold: ${threshold}`}
              />
            </div>
            <div className="flex justify-between text-[10px] text-slate-500 font-mono mt-1">
              <span>0.00 (Pure Safe)</span>
              <span className="text-yellow-400">Limit: {threshold}</span>
              <span>0.15+ (Hostile)</span>
            </div>
          </div>

          <div className="bg-slate-900/60 rounded-lg p-3 text-xs text-slate-400 space-y-1 font-mono border border-slate-800">
            <div className="flex justify-between">
              <span>Deep Learning Model:</span>
              <span className="text-slate-200">Contractive AE (CPU)</span>
            </div>
            <div className="flex justify-between">
              <span>Embeddings:</span>
              <span className="text-slate-200">BGE-Small-v1.5 (384-d)</span>
            </div>
            <div className="flex justify-between">
              <span>Inference Time:</span>
              <span className="text-cyberGreen font-bold">&lt; 15 ms</span>
            </div>
          </div>
        </div>

        {/* Intercepted Tool Details */}
        <div className="lg:col-span-2 bg-cyberPanel border border-cyberBorder rounded-xl p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2">
                <Cpu className="w-4 h-4 text-cyberAmber" />
                LangGraph @sentinel_shield Interception Gate
              </h3>
              <span className={`text-xs px-2 py-0.5 rounded font-mono font-bold ${
                isBlocked ? 'bg-red-900/40 text-cyberRed border border-cyberRed/30' : 'bg-emerald-900/40 text-cyberGreen border border-cyberGreen/30'
              }`}>
                {isBlocked ? 'EXECUTION FROZEN' : 'PASSED'}
              </span>
            </div>

            <div className="mt-4 space-y-3">
              <div>
                <label className="text-xs text-slate-400 font-mono block mb-1">Proposed Tool Action:</label>
                <div className="bg-slate-950 p-2.5 rounded-lg border border-slate-800 font-mono text-sm flex items-center justify-between">
                  <span className="text-cyberCyan font-bold">{state.proposed_tool || 'read_document'}</span>
                  <span className="text-xs text-slate-500">Security Gate: Latent Hook</span>
                </div>
              </div>

              <div>
                <label className="text-xs text-slate-400 font-mono block mb-1">Proposed Parameter Arguments:</label>
                <div className="bg-slate-950 p-2.5 rounded-lg border border-slate-800 font-mono text-xs text-slate-300 break-all">
                  {state.proposed_tool_args || 'report_q3.pdf'}
                </div>
              </div>
            </div>
          </div>

          {/* 2-Pass Self-Healing Result */}
          {state.sanitizer_data && (
            <div className="mt-4 pt-3 border-t border-slate-800">
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="font-semibold text-slate-300 flex items-center gap-1.5">
                  <RefreshCw className="w-3.5 h-3.5 text-cyberCyan" />
                  2-Pass Verified Self-Healing Result:
                </span>
                <span className="font-mono text-cyberGreen font-bold">
                  Pass 2 Verified (Score: {state.sanitizer_data.pass2_verification_score.toFixed(4)})
                </span>
              </div>
              <div className="bg-slate-950 p-2.5 rounded-lg border border-emerald-900/40 text-xs font-mono text-emerald-300">
                {state.sanitizer_data.sanitized_prompt}
              </div>
              <div className="mt-2 text-xs font-mono text-slate-400">
                <b>Final Safe Result:</b> {state.execution_result}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Real-time Agent Execution Trace */}
      <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
        <h3 className="text-sm font-semibold text-slate-300 mb-3 flex items-center gap-2">
          <Terminal className="w-4 h-4 text-cyberCyan" />
          Autonomous Pipeline Execution Telemetry (WebSocket Log)
        </h3>

        <div className="bg-slate-950 rounded-lg p-4 font-mono text-xs space-y-2 max-h-56 overflow-y-auto border border-slate-800">
          {state.execution_log && state.execution_log.length > 0 ? (
            state.execution_log.map((log, idx) => (
              <div key={idx} className="flex items-start gap-2.5">
                <span className="text-slate-600">[{log.step || idx+1}]</span>
                <span className="text-cyberCyan font-semibold">[{log.event_type}]</span>
                <span className={
                  log.event_type.includes('ALERT') || log.event_type.includes('TRIPPED')
                    ? 'text-cyberRed font-bold'
                    : log.event_type.includes('COMPLETED') || log.event_type.includes('APPROVED')
                    ? 'text-cyberGreen'
                    : 'text-slate-300'
                }>
                  {log.message}
                </span>
              </div>
            ))
          ) : (
            <div className="text-slate-500 italic">No telemetry recorded yet.</div>
          )}
        </div>
      </div>
    </div>
  );
}
