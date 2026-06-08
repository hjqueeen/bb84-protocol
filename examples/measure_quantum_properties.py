"""
Simple Qiskit demo: measuring quantum properties.

Shows three ideas that BB84 also relies on:
  1. Classical bit  |0>  -> always measures 0
  2. Superposition  H|0> -> random 0 or 1 (~50% each)
  3. Basis matters  same |+>, different measurement bases -> different outcomes
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

SHOTS = 1000
sim = AerSimulator()


def run(qc: QuantumCircuit, shots: int = SHOTS) -> dict[str, int]:
    job = sim.run(qc, shots=shots)
    return job.result().get_counts()


def ratio(counts: dict[str, int], bit: str) -> float:
    total = sum(counts.values())
    return counts.get(bit, 0) / total if total else 0.0


def demo_classical_state() -> None:
    """|0> in the Z basis: measurement is deterministic."""
    qc = QuantumCircuit(1, 1)
    qc.measure(0, 0)

    counts = run(qc)
    print("1) Classical state |0> (Z basis)")
    print(f"   counts (shots={SHOTS}): {counts}")
    print(f"   P(0) = {ratio(counts, '0'):.1%}  -> always 0\n")


def demo_superposition() -> None:
    """H|0> = |+>: equal superposition of 0 and 1 in the Z basis."""
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)

    counts = run(qc)
    print("2) Superposition |+> = H|0> (measure in Z basis)")
    print(f"   counts (shots={SHOTS}): {counts}")
    print(f"   P(0) = {ratio(counts, '0'):.1%}, P(1) = {ratio(counts, '1'):.1%}")
    print("   -> outcomes are random, but probabilities are fixed (~50/50)\n")


def demo_measurement_basis() -> None:
    """Same |+> state, two measurement bases (Z vs X)."""
    # Z basis: |+> then measure in computational basis
    qc_z = QuantumCircuit(1, 1)
    qc_z.h(0)
    qc_z.measure(0, 0)
    counts_z = run(qc_z)

    # X basis: |+> then H (X-basis readout) then measure in Z
    qc_x = QuantumCircuit(1, 1)
    qc_x.h(0)
    qc_x.h(0)
    qc_x.measure(0, 0)
    counts_x = run(qc_x)

    print("3) Same state |+>, different measurement bases")
    print(f"   Z basis counts: {counts_z}")
    print(f"      P(0) = {ratio(counts_z, '0'):.1%}, P(1) = {ratio(counts_z, '1'):.1%}")
    print(f"   X basis counts: {counts_x}")
    print(f"      P(0) = {ratio(counts_x, '0'):.1%}, P(1) = {ratio(counts_x, '1'):.1%}")
    print("   -> measurement basis changes what you observe\n")


def main() -> None:
    print("=== Quantum measurement demo (Qiskit) ===\n")
    demo_classical_state()
    demo_superposition()
    demo_measurement_basis()
    print("Takeaway: quantum states can be superpositions,")
    print("and measurement outcomes depend on the chosen basis.")


if __name__ == "__main__":
    main()
