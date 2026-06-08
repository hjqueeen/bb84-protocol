"""
Simple Qiskit demo: measuring quantum properties.

This script runs three small experiments on a single qubit to illustrate
properties that distinguish quantum systems from classical bits. The same
ideas appear in the BB84 quantum key distribution protocol.

Experiments:
  1. Classical-like state  |0>  measured in Z basis -> always 0
  2. Superposition           H|0> = |+> measured in Z -> ~50% 0, ~50% 1
  3. Basis dependence        same |+>, but Z vs X measurement -> different stats

Basis convention used throughout this file:
  - Z basis (computational): states |0> and |1>; measure directly
  - X basis (Hadamard):      states |+> and |->; apply H before Z measurement

Run:
    python3 examples/measure_quantum_properties.py
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# Number of independent circuit executions (measurement samples).
# More shots -> estimated probabilities converge closer to theory (e.g. 50/50).
SHOTS = 1000

# AerSimulator emulates an ideal quantum device locally (no hardware noise).
sim = AerSimulator()


def run(qc: QuantumCircuit, shots: int = SHOTS) -> dict[str, int]:
    """
    Execute a circuit on the simulator and return measurement histogram.

    Each "shot" prepares the circuit from |0...0>, runs gates, then measures.
    The returned dict maps bitstrings to how often they were observed, e.g.
    {'0': 493, '1': 507} means outcome 0 appeared 493 times out of 1000 shots.
    """
    job = sim.run(qc, shots=shots)
    return job.result().get_counts()


def ratio(counts: dict[str, int], bit: str) -> float:
    """Convert raw counts into an empirical probability for one bit value."""
    total = sum(counts.values())
    return counts.get(bit, 0) / total if total else 0.0


def demo_classical_state() -> None:
    """
    Demo 1: deterministic measurement of a basis state.

    Qiskit initializes every qubit to |0> by default. If we measure immediately
    in the Z (computational) basis, the outcome is always 0 with probability 1.

    This behaves like a classical bit stored as 0: repeated measurements never
    flip the result (in an ideal simulator without noise).
    """
    # 1 quantum register (the qubit), 1 classical register (stores readout bit)
    qc = QuantumCircuit(1, 1)

    # Collapse qubit 0 and store result in classical bit 0
    qc.measure(0, 0)

    counts = run(qc)
    print("1) Classical state |0> (Z basis)")
    print(f"   counts (shots={SHOTS}): {counts}")
    print(f"   P(0) = {ratio(counts, '0'):.1%}  -> always 0\n")


def demo_superposition() -> None:
    """
    Demo 2: superposition and probabilistic measurement.

    The Hadamard gate maps:
        H|0> = |+> = (|0> + |1>) / sqrt(2)
        H|1> = |-> = (|0> - |1>) / sqrt(2)

    State |+> is NOT "sometimes 0, sometimes 1" before measurement. It is a
    genuine superposition: a single run yields 0 OR 1 at random, but over many
    shots the frequencies approach 50% / 50% in the Z basis.

    This randomness-with-fixed-probability is central to quantum cryptography.
    """
    qc = QuantumCircuit(1, 1)

    # Put the qubit into equal superposition of |0> and |1>
    qc.h(0)

    # Z-basis measurement collapses |+> to |0> or |1> with equal probability
    qc.measure(0, 0)

    counts = run(qc)
    print("2) Superposition |+> = H|0> (measure in Z basis)")
    print(f"   counts (shots={SHOTS}): {counts}")
    print(f"   P(0) = {ratio(counts, '0'):.1%}, P(1) = {ratio(counts, '1'):.1%}")
    print("   -> outcomes are random, but probabilities are fixed (~50/50)\n")


def demo_measurement_basis() -> None:
    """
    Demo 3: measurement outcomes depend on the chosen basis.

    Both circuits start from |0>, apply one H to prepare |+>, then measure
    differently:

    Z-basis measurement (computational):
        Measure |+> directly -> 50% see 0, 50% see 1

    X-basis measurement (Hadamard):
        Hardware only performs Z-basis readout, so we rotate the measurement
        axis with H before measuring. For |+>:
            H|+> = H H |0> = |0>
        So X-basis measurement of |+> always yields 0 (deterministic here).

    BB84 uses this: Alice encodes in Z or X, Bob measures in Z or X. They keep
    bits only when bases match; mismatched bases produce uncorrelated outcomes.
    """
    # --- Z-basis readout of |+> ---
    qc_z = QuantumCircuit(1, 1)
    qc_z.h(0)          # prepare |+>
    qc_z.measure(0, 0)  # measure in Z (no extra rotation)
    counts_z = run(qc_z)

    # --- X-basis readout of the same |+> ---
    qc_x = QuantumCircuit(1, 1)
    qc_x.h(0)          # prepare |+>
    qc_x.h(0)          # rotate measurement from Z to X: H before measure
    qc_x.measure(0, 0)
    counts_x = run(qc_x)

    print("3) Same state |+>, different measurement bases")
    print(f"   Z basis counts: {counts_z}")
    print(f"      P(0) = {ratio(counts_z, '0'):.1%}, P(1) = {ratio(counts_z, '1'):.1%}")
    print(f"   X basis counts: {counts_x}")
    print(f"      P(0) = {ratio(counts_x, '0'):.1%}, P(1) = {ratio(counts_x, '1'):.1%}")
    print("   -> measurement basis changes what you observe\n")


def main() -> None:
    """Run all three demos in order and print a short summary."""
    print("=== Quantum measurement demo (Qiskit) ===\n")
    demo_classical_state()
    demo_superposition()
    demo_measurement_basis()
    print("Takeaway: quantum states can be superpositions,")
    print("and measurement outcomes depend on the chosen basis.")


if __name__ == "__main__":
    main()
