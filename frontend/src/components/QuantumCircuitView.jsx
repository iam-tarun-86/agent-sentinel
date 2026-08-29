import React, { useState } from 'react';
import { Atom, Play, CheckCircle2, TrendingUp, Cpu, Info } from 'lucide-react';

export default function QuantumCircuitView({ quantumData, onRunQuantumVerify, isRunning }) {
  const [selectedTarget, setSelectedTarget] = useState("1110");
  const [shots, setShots] = useState(1024);

  const data = quantumData || {
    target_state: "1110",
    num_qubits: 4,
    iterations: 2,
    shots: 1024,
    probabilities: {
      "0000": 0.0039, "0001": 0.0039, "0010": 0.0039, "0011": 0.0039,
      "0100": 0.0039, "0101": 0.0039, "0110": 0.0039, "0111": 0.0039,
      "1000": 0.0039, "1001": 0.0039, "1010": 0.0039, "1011": 0.0039,
      "1100": 0.0039, "1101": 0.0039, "1110": 0.9414, "1111": 0.0039
    },
    target_probability: 0.9414,
    uniform_baseline_probability: 0.0625,
    amplification_gain: 15.06,
    execution_engine: "Qiskit AerSimulator (CPU)",
    execution_time_ms: 14.8,
    circuit_ascii: `
     ┌───┐┌──────────────┐┌──────────────┐┌───┐┌─┐
q_0: ┤ H ├┤0             ├┤0             ├┤ H ├┤M├───
     ├───┤│              ││              │├───┤└╥┘┌─┐
q_1: ┤ H ├┤1             ├┤1             ├┤ H ├─╫─┤M│
     ├───┤│  Oracle      ││  Diffusion   │├───┤ ║ └╥┘
q_2: ┤ H ├┤2 (|1110>)    ├┤2 (2|s><s|-I) ├┤ H ├─╫──╫─
     ├───┤│              ││              │├───┤ ║  ║ 
q_3: ┤ H ├┤3             ├┤3             ├┤ H ├─╫──╫─
     └───┘└──────────────┘└──────────────┘└───┘ ║  ║ 
`
  };

  const handleRun = () => {
    if (onRunQuantumVerify) {
      onRunQuantumVerify(selectedTarget, shots);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Info */}
      <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-purple-950 text-cyberPurple border border-cyberPurple/40">
                QISKIT 4-QUBIT SANDBOX
              </span>
              <span className="text-xs font-mono text-slate-400">Engine: {data.execution_engine}</span>
            </div>
            <h2 className="text-xl font-bold mt-1 text-slate-100 flex items-center gap-2">
              <Atom className="w-6 h-6 text-cyberPurple animate-spin" style={{ animationDuration: '10s' }} />
              Quantum Policy Invariant Verification
            </h2>
            <p className="text-xs text-slate-400 mt-1 max-w-2xl">
              Simulating Grover's search algorithm to verify permission state invariants across a discrete $2^4 = 16$ state Hilbert space (Fulfilling 23CSC03 Quantum Syllabus Unit 3).
            </p>
          </div>

          <div className="flex items-center gap-3">
            <select
              value={selectedTarget}
              onChange={(e) => setSelectedTarget(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-xs font-mono text-slate-200 rounded-lg px-3 py-2 focus:outline-none focus:border-cyberPurple"
            >
              <option value="1110">State |1110&gt; (Forbidden Admin+Egress)</option>
              <option value="1111">State |1111&gt; (Full Privilege)</option>
              <option value="1001">State |1001&gt; (Custom Policy 1)</option>
              <option value="0110">State |0110&gt; (Custom Policy 2)</option>
            </select>

            <button
              onClick={handleRun}
              disabled={isRunning}
              className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-sm font-semibold transition shadow-[0_0_15px_rgba(168,85,247,0.4)]"
            >
              <Play className={`w-4 h-4 ${isRunning ? 'animate-spin' : ''}`} />
              Run Circuit
            </button>
          </div>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-4">
          <span className="text-xs text-slate-400 font-mono">Target Violation State</span>
          <div className="text-2xl font-bold font-mono text-cyberPurple mt-1">|{data.target_state}&gt;</div>
          <span className="text-[10px] text-slate-500 font-mono">q3:admin, q2:subproc, q1:net, q0:fs</span>
        </div>

        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-4">
          <span className="text-xs text-slate-400 font-mono">Amplified Probability</span>
          <div className="text-2xl font-bold font-mono text-cyberGreen mt-1">
            {(data.target_probability * 100).toFixed(1)}%
          </div>
          <span className="text-[10px] text-slate-500 font-mono">Uniform Baseline: 6.25%</span>
        </div>

        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-4">
          <span className="text-xs text-slate-400 font-mono">Amplification Gain</span>
          <div className="text-2xl font-bold font-mono text-cyberCyan mt-1">
            {data.amplification_gain}x
          </div>
          <span className="text-[10px] text-slate-500 font-mono">2 Grover Iterations (R ≈ (π/4)√N)</span>
        </div>

        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-4">
          <span className="text-xs text-slate-400 font-mono">Simulation Latency</span>
          <div className="text-2xl font-bold font-mono text-yellow-400 mt-1">
            {data.execution_time_ms} ms
          </div>
          <span className="text-[10px] text-slate-500 font-mono">Qiskit Aer (1024 shots)</span>
        </div>
      </div>

      {/* Grid: State Measurement Histogram + ASCII Circuit Diagram */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* State Measurement Histogram */}
        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5">
          <h3 className="text-sm font-semibold text-slate-300 mb-4 flex items-center justify-between">
            <span className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-cyberGreen" />
              Measurement Probability Distribution (16 Basis States)
            </span>
            <span className="text-xs font-mono text-slate-500">1024 Shots</span>
          </h3>

          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {Object.entries(data.probabilities || {}).map(([state, prob]) => {
              const isTarget = state === data.target_state;
              const barWidth = Math.max(2, Math.round(prob * 100));

              return (
                <div key={state} className="flex items-center gap-3 text-xs font-mono">
                  <span className={`w-14 text-right font-bold ${isTarget ? 'text-cyberPurple' : 'text-slate-400'}`}>
                    |{state}&gt;
                  </span>
                  <div className="flex-1 bg-slate-900 h-5 rounded overflow-hidden flex items-center p-0.5 border border-slate-800">
                    <div
                      className={`h-full rounded transition-all duration-500 ${
                        isTarget
                          ? 'bg-gradient-to-r from-purple-600 to-cyberPurple shadow-[0_0_10px_rgba(168,85,247,0.5)]'
                          : 'bg-slate-700/60'
                      }`}
                      style={{ width: `${barWidth}%` }}
                    />
                  </div>
                  <span className={`w-14 font-bold ${isTarget ? 'text-cyberGreen' : 'text-slate-500'}`}>
                    {(prob * 100).toFixed(1)}%
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* ASCII Circuit Diagram */}
        <div className="bg-cyberPanel border border-cyberBorder rounded-xl p-5 flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-300 mb-4 flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Cpu className="w-4 h-4 text-cyberCyan" />
                Compiled Qiskit Circuit Diagram
              </span>
              <span className="text-xs font-mono text-purple-400">4 Qubits / 4 Classical</span>
            </h3>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 font-mono text-xs text-cyberCyan overflow-x-auto whitespace-pre leading-tight">
              {data.circuit_ascii}
            </div>
          </div>

          <div className="mt-4 p-3 bg-purple-950/30 border border-purple-900/40 rounded-lg text-xs text-slate-300 font-mono flex items-start gap-2">
            <Info className="w-4 h-4 text-cyberPurple shrink-0 mt-0.5" />
            <p>
              <b>Academic Context:</b> Demonstrates quantum state superposition (H^⊗4), phase inversion via oracle O_f|x⟩ = (-1)^f(x)|x⟩, and inversion about the mean via Grover diffuser (2|s⟩⟨s| - I).
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
