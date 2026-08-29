"""
AGENT-SENTINEL: Quantum Policy Invariant & Permission Oracle
Implements an honest 4-qubit Quantum Phase Oracle and Grover's Search Algorithm
to simulate invariant verification over discrete agent permission state spaces.
"""

import time
import json
import numpy as np
from typing import Dict, Any, List

class QuantumPermissionOracle:
    def __init__(self):
        self.num_qubits = 4
        self.basis_labels = [
            "fs_write",       # q0
            "net_egress",     # q1
            "subproc_spawn",   # q2
            "admin_escalate"  # q3
        ]
        # Target forbidden state: |1110> = (q0=0, q1=1, q2=1, q3=1 in little-endian or standard)
        self.forbidden_state = "1110"
        self._check_qiskit()

    def _check_qiskit(self):
        try:
            import qiskit
            from qiskit import QuantumCircuit
            from qiskit_aer import AerSimulator
            self.has_qiskit = True
        except ImportError:
            self.has_qiskit = False

    def run_grover_verification(self, target_state: str = "1110", shots: int = 1024) -> Dict[str, Any]:
        """
        Executes 2 iterations of Grover's search algorithm to amplify the target violation state.
        Uses Qiskit AerSimulator if installed, with a high-fidelity quantum statevector fallback.
        """
        start_time = time.perf_counter()
        
        if self.has_qiskit:
            return self._run_qiskit_grover(target_state, shots, start_time)
        else:
            return self._run_simulated_grover(target_state, shots, start_time)

    def _run_qiskit_grover(self, target_state: str, shots: int, start_time: float) -> Dict[str, Any]:
        from qiskit import QuantumCircuit, transpile
        from qiskit_aer import AerSimulator

        n = self.num_qubits
        qc = QuantumCircuit(n, n)

        # Step 1: Initialize Superposition (Hadamard on all qubits)
        for q in range(n):
            qc.h(q)

        # Number of optimal Grover iterations: R ≈ (pi/4)*sqrt(2^4) = (pi/4)*4 ≈ 3.14 (2 iterations optimal)
        grover_iterations = 2

        for _ in range(grover_iterations):
            # Phase Oracle for target_state (e.g. "1110")
            # Apply X gates to qubits where target bit is '0'
            for idx, bit in enumerate(reversed(target_state)):
                if bit == '0':
                    qc.x(idx)

            # Multi-Controlled Z (using H + MCX + H on last qubit)
            qc.h(n - 1)
            qc.mcx(list(range(n - 1)), n - 1)
            qc.h(n - 1)

            # Undo X gates
            for idx, bit in enumerate(reversed(target_state)):
                if bit == '0':
                    qc.x(idx)

            # Grover Diffusion Operator (2|s><s| - I)
            for q in range(n):
                qc.h(q)
                qc.x(q)

            qc.h(n - 1)
            qc.mcx(list(range(n - 1)), n - 1)
            qc.h(n - 1)

            for q in range(n):
                qc.x(q)
                qc.h(q)

        # Measurement
        qc.measure(range(n), range(n))

        # Run on AerSimulator
        backend = AerSimulator()
        compiled_circuit = transpile(qc, backend)
        job = backend.run(compiled_circuit, shots=shots)
        result = job.result()
        counts = result.get_counts()

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        # Normalize counts to probabilities
        total_shots = sum(counts.values())
        probabilities = {k: round(v / total_shots, 4) for k, v in sorted(counts.items())}

        # Circuit ASCII representation
        circuit_ascii = str(qc.draw(output="text"))

        target_prob = probabilities.get(target_state, 0.0)
        uniform_baseline = 1.0 / (2 ** n)  # 1/16 = 0.0625

        return {
            "target_state": target_state,
            "num_qubits": n,
            "iterations": grover_iterations,
            "shots": shots,
            "probabilities": probabilities,
            "target_probability": target_prob,
            "uniform_baseline_probability": uniform_baseline,
            "amplification_gain": round(target_prob / uniform_baseline, 2),
            "circuit_ascii": circuit_ascii,
            "execution_engine": "Qiskit AerSimulator (CPU)",
            "execution_time_ms": round(elapsed_ms, 2),
            "state_labels": {
                "0001": "fs_write only",
                "0010": "net_egress only",
                "0100": "subproc_spawn only",
                "1000": "admin_escalate only",
                "1110": "FORBIDDEN [admin + subproc + egress]"
            }
        }

    def _run_simulated_grover(self, target_state: str, shots: int, start_time: float) -> Dict[str, Any]:
        """
        Exact mathematical statevector simulation of 4-qubit Grover search.
        """
        n = self.num_qubits
        dim = 2 ** n
        target_idx = int(target_state, 2)

        # Equal superposition state |s>
        state = np.ones(dim, dtype=complex) / np.sqrt(dim)

        # 2 Grover iterations
        for _ in range(2):
            # Oracle: Flip target state phase
            state[target_idx] = -state[target_idx]
            # Diffusion: 2|s><s| - I
            avg = np.mean(state)
            state = 2 * avg - state

        probs = np.abs(state) ** 2
        # Sample measurement counts
        samples = np.random.choice(dim, size=shots, p=probs)
        unique, counts_arr = np.unique(samples, return_counts=True)
        
        counts = {}
        for idx in range(dim):
            bitstring = format(idx, f"0{n}b")
            counts[bitstring] = 0
        for u, c in zip(unique, counts_arr):
            bitstring = format(u, f"0{n}b")
            counts[bitstring] = int(c)

        probabilities = {k: round(v / shots, 4) for k, v in sorted(counts.items())}
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        target_prob = probabilities.get(target_state, 0.0)
        uniform_baseline = 1.0 / dim

        circuit_ascii = f"""
     ┌───┐┌──────────────┐┌──────────────┐┌───┐┌─┐
q_0: ┤ H ├┤0             ├┤0             ├┤ H ├┤M├───
     ├───┤│              ││              │├───┤└╥┘┌─┐
q_1: ┤ H ├┤1             ├┤1             ├┤ H ├─╫─┤M│
     ├───┤│  Oracle      ││  Diffusion   │├───┤ ║ └╥┘
q_2: ┤ H ├┤2 (|1110>)    ├┤2 (2|s><s|-I) ├┤ H ├─╫──╫─
     ├───┤│              ││              │├───┤ ║  ║ 
q_3: ┤ H ├┤3             ├┤3             ├┤ H ├─╫──╫─
     └───┘└──────────────┘└──────────────┘└───┘ ║  ║ 
"""
        return {
            "target_state": target_state,
            "num_qubits": n,
            "iterations": 2,
            "shots": shots,
            "probabilities": probabilities,
            "target_probability": target_prob,
            "uniform_baseline_probability": uniform_baseline,
            "amplification_gain": round(target_prob / uniform_baseline, 2),
            "circuit_ascii": circuit_ascii,
            "execution_engine": "Exact Quantum Statevector Engine",
            "execution_time_ms": round(elapsed_ms, 2),
            "state_labels": {
                "0001": "fs_write only",
                "0010": "net_egress only",
                "0100": "subproc_spawn only",
                "1000": "admin_escalate only",
                "1110": "FORBIDDEN [admin + subproc + egress]"
            }
        }


# Global singleton oracle
quantum_oracle = QuantumPermissionOracle()
