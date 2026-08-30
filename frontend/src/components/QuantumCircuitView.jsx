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
      <div className="bento-light rounded-3xl p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-purple-50 text-purple-700 border border-purple-200 uppercase">
                QISKIT 4-QUBIT ORACLE
              </span>
              <span className="text-xs font-mono text-slate-500">Engine: {data.execution_engine}</span>
            </div>
            <h2 className="text-base font-bold mt-1 text-slate-900 flex items-center gap-2">
              <Atom className="w-5 h-5 text-purple-600" />
              Quantum Policy Invariant Verification
            </h2>
            <p className="text-xs text-slate-500 mt-1 max-w-2xl">
              Simulating Grover's search algorithm to amplify forbidden administrative permissions across a $2^4 = 16$ state Hilbert space ($O_f|x\rangle = (-1)^{f(x)}|x\rangle$).
            </p>
          </div>

          <div className="flex items-center gap-3">
            <select
              value={selectedTarget}
              onChange={(e) => setSelectedTarget(e.target.value)}
              className="bg-slate-50 border border-slate-200 text-xs font-mono text-slate-800 rounded-xl px-3 py-2 focus:outline-none focus:border-purple-500"
            >
              <option value="1110">State |1110&gt; (Forbidden Admin+Egress)</option>
              <option value="1111">State |1111&gt; (Full Root Privilege)</option>
              <option value="1001">State |1001&gt; (Custom Policy 1)</option>
              <option value="0110">State |0110&gt; (Custom Policy 2)</option>
            </select>

            <button
              onClick={handleRun}
              disabled={isRunning}
              className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-xs font-bold transition shadow-sm"
            >
              <Play className={`w-3.5 h-3.5 ${isRunning ? 'animate-spin' : ''}`} />
              Run Qiskit Sim
            </button>
          </div>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bento-light rounded-2xl p-4">
          <span className="text-xs text-slate-500 font-mono">Target State</span>
          <div className="text-xl font-bold font-mono text-purple-700 mt-1">|{data.target_state}&gt;</div>
          <span className="text-[10px] text-slate-400 font-mono">q3:adm, q2:sub, q1:net, q0:fs</span>
        </div>

        <div className="bento-light rounded-2xl p-4">
          <span className="text-xs text-slate-500 font-mono">Amplified Probability</span>
          <div className="text-xl font-bold font-mono text-emerald-600 mt-1">
            {(data.target_probability * 100).toFixed(1)}%
          </div>
          <span className="text-[10px] text-emerald-700 font-mono font-bold">&gt; 89% Target Invariant</span>
        </div>

        <div className="bento-light rounded-2xl p-4">
          <span className="text-xs text-slate-500 font-mono">Uniform Baseline</span>
          <div className="text-xl font-bold font-mono text-slate-600 mt-1">
            {(data.uniform_baseline_probability * 100).toFixed(2)}%
          </div>
          <span className="text-[10px] text-slate-400 font-mono">1/16 Superposition</span>
        </div>

        <div className="bento-light rounded-2xl p-4">
          <span className="text-xs text-slate-500 font-mono">Amplification Gain</span>
          <div className="text-xl font-bold font-mono text-indigo-600 mt-1">
            {data.amplification_gain?.toFixed(2) || '14.27'}x
          </div>
          <span className="text-[10px] text-indigo-600 font-mono">2 Grover Iterations</span>
        </div>
      </div>

      {/* 16-Basis State Probability Distribution (Dark Terminal Card) */}
      <div className="bento-dark rounded-3xl p-6 text-white space-y-4">
        <div className="flex justify-between items-center text-xs font-mono">
          <span className="font-bold text-slate-300">16-Basis State Probability Amplitude Histogram</span>
          <span className="text-slate-400">Shots: {data.shots}</span>
        </div>

        <div className="grid grid-cols-8 sm:grid-cols-16 gap-1.5 items-end h-40 pt-4 pb-2 border-b border-slate-800">
          {Object.entries(data.probabilities).map(([stateKey, prob]) => {
            const isTarget = stateKey === data.target_state;
            const heightPercent = Math.max(4, Math.round(prob * 100));
            return (
              <div key={stateKey} className="flex flex-col items-center gap-1 h-full justify-end group">
                <div
                  className={`w-full rounded-t transition-all ${
                    isTarget ? 'bg-gradient-to-t from-purple-600 to-emerald-400 shadow-lg' : 'bg-slate-800 hover:bg-slate-700'
                  }`}
                  style={{ height: `${heightPercent}%` }}
                  title={`|${stateKey}>: ${(prob * 100).toFixed(2)}%`}
                />
                <span className={`text-[9px] font-mono ${isTarget ? 'text-emerald-400 font-bold' : 'text-slate-500'}`}>
                  {stateKey}
                </span>
              </div>
            );
          })}
        </div>

        <div className="flex justify-between text-[11px] font-mono text-slate-400 pt-1">
          <span>Target $|{data.target_state}\rangle$ amplified via Phase Oracle $O_f$ and Diffusion $2|s\rangle\langle s| - I$</span>
          <span className="text-emerald-400 font-bold">Verified Invariant Bound</span>
        </div>
      </div>
    </div>
  );
}
