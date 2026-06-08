# BB84 Protocol Implementation with Qiskit

This guide explains how to implement the **BB84 quantum key distribution (QKD) protocol** using [Qiskit](https://qiskit.org/). It covers Python installation, required packages, environment setup, and a step-by-step implementation plan.

---

## 1. What Is BB84?

BB84 is a protocol proposed by Bennett and Brassard (1984) for distributing a shared secret key between two parties:

| Party | Role |
|-------|------|
| **Alice** | Sender — prepares qubits and sends them |
| **Bob** | Receiver — measures qubits in randomly chosen bases |
| **Eve** (optional) | Eavesdropper — intercepts and re-sends qubits |

**Core idea:** Alice encodes random bits using random bases (Z or X). Bob measures in random bases. They keep only bits where bases matched (sifting). An eavesdropper introduces detectable errors (QBER), allowing Alice and Bob to estimate security.

---

## 2. Install Python

Qiskit requires **Python 3.10 or newer**. Start here if Python is not installed or `python` / `python3` is not found in your terminal.

### 2.1 Check whether Python is already installed

Open a terminal and run:

```bash
python3 --version
```

If you see something like `Python 3.10.x`, `3.11.x`, or `3.12.x`, you are ready — skip to [Section 3](#3-required-packages).

Also verify that `pip` is available:

```bash
python3 -m pip --version
```

If `pip` is missing, install it with:

```bash
python3 -m ensurepip --upgrade
```

On some systems, the command is `python` instead of `python3`. Use whichever works on your machine consistently in the rest of this guide.

### 2.2 macOS

**Option A — Official installer (recommended for beginners)**

1. Go to [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Download the latest **Python 3** installer for macOS
3. Run the `.pkg` file and follow the wizard
4. Reopen Terminal and confirm:

```bash
python3 --version
python3 -m pip --version
```

**Option B — Homebrew**

If you use [Homebrew](https://brew.sh/):

```bash
brew install python
python3 --version
```

### 2.3 Windows

1. Go to [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
2. Download the latest **Python 3** installer (64-bit)
3. Run the installer
4. **Important:** check **"Add python.exe to PATH"** at the bottom of the first screen
5. Choose **"Install Now"** (or customize and ensure `pip` is included)
6. Open **Command Prompt** or **PowerShell** and confirm:

```cmd
python --version
python -m pip --version
```

On Windows, use `python` (not `python3`) in later commands unless your setup uses `python3`.

### 2.4 Linux (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
python3 -m pip --version
```

Other distributions:

- **Fedora:** `sudo dnf install python3 python3-pip`
- **Arch:** `sudo pacman -S python python-pip`

### 2.5 Troubleshooting

| Problem | What to try |
|---------|-------------|
| `command not found: python3` | Install Python using the steps above, then restart the terminal |
| `python` opens Python 2.x | Use `python3` explicitly, or install Python 3 and adjust PATH |
| `pip` not found | Run `python3 -m ensurepip --upgrade` or reinstall Python with pip enabled |
| Permission errors on `pip install` | Use a virtual environment (Section 4) — do **not** use `sudo pip` |

---

## 3. Required Packages

### Minimum (simulator-only)

```bash
pip install qiskit qiskit-aer
```

| Package | Purpose |
|---------|---------|
| `qiskit` | Quantum circuits, gates, transpilation, execution API |
| `qiskit-aer` | High-performance local simulator (`AerSimulator`) |

### Recommended (full workflow)

```bash
pip install qiskit qiskit-aer matplotlib numpy
```

| Package | Purpose |
|---------|---------|
| `numpy` | Random bit generation, array operations, statistics |
| `matplotlib` | Plot QBER vs. number of qubits, basis-match rates |

### Optional (advanced)

```bash
pip install qiskit-ibm-runtime   # Run on IBM Quantum hardware
pip install qiskit-visualization # Bloch sphere, circuit diagrams (often bundled)
```

| Package | Purpose |
|---------|---------|
| `qiskit-ibm-runtime` | Submit jobs to real IBM quantum backends |
| `jupyter` / `ipython` | Interactive notebooks for step-by-step debugging |

### Pin versions (recommended for reproducibility)

Create `requirements.txt`:

```text
qiskit>=1.0.0
qiskit-aer>=0.13.0
numpy>=1.24.0
matplotlib>=3.7.0
```

Check your install:

```bash
python3 -c "import qiskit; print(qiskit.__version__)"
python3 -c "from qiskit_aer import AerSimulator; print('Aer OK')"
```

---

## 4. Environment Setup

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

Suggested project layout:

```text
04_Quantum-Algorythm/
├── requirements.txt
├── BB84_QISKIT_GUIDE.md          # this file
├── bb84/
│   ├── __init__.py
│   ├── protocol.py               # Alice/Bob classical + quantum logic
│   ├── circuits.py               # Qiskit circuit builders
│   └── utils.py                  # random bits, basis encoding
├── run_bb84.py                   # CLI entry point
└── notebooks/
    └── bb84_demo.ipynb           # optional interactive demo
```

---

## 5. BB84 Protocol Flow

```text
Alice                          Quantum channel                    Bob
  |                                  |                            |
  |-- random bits b[i]               |                            |
  |-- random bases a[i] in {Z, X}    |                            |
  |-- encode |b[i], a[i]>            |                            |
  |--------------------------------->|---------------------------->|
  |                                  |     measure in random      |
  |                                  |     bases b'[i] in {Z, X}   |
  |                                  |                            |
  |<-------- public: a[i], b'[i] --- (classical channel) -------->|
  |                                  |                            |
  |-- Sifting: keep i where a[i] == b'[i]                         |
  |-- Raw key: sifted measurement outcomes                        |
  |-- (Optional) error estimation, privacy amplification          |
```

### Basis convention (standard mapping)

| Basis | Name | Prepare / measure |
|-------|------|-------------------|
| **Z** | Computational | `|0>`, `|1>` — use `I`, `X` (bit flip) |
| **X** | Hadamard | `|+>`, `|->` — use `H`, then `X` if bit is 1 |

**Alice encoding (one qubit):**

- Bit `0`, basis Z → `|0>`
- Bit `1`, basis Z → `|1>` (apply `X`)
- Bit `0`, basis X → `|+>` (apply `H`)
- Bit `1`, basis X → `|->` (apply `H`, then `X`)

**Bob measurement:**

- Basis Z → measure in computational basis (default)
- Basis X → apply `H`, then measure in computational basis

---

## 6. Implementation Steps

### Step 1 — Classical random data

Implement helpers to generate:

- `alice_bits`: list of random 0/1 (length `n`)
- `alice_bases`: list of random 0/1 where `0 → Z`, `1 → X`
- `bob_bases`: same for Bob (independent of Alice)

Use `numpy.random.default_rng(seed)` for reproducible tests.

### Step 2 — Build single-qubit encoding circuit

For each `(bit, basis)` pair, build a 1-qubit circuit:

```python
from qiskit import QuantumCircuit

def encode_qubit(bit: int, basis: int) -> QuantumCircuit:
    qc = QuantumCircuit(1, 1)
    if basis == 1:      # X basis
        qc.h(0)
    if bit == 1:
        qc.x(0)
    qc.measure(0, 0)
    return qc
```

For **transmission**, omit `measure` on Alice's side; Bob adds basis rotation + measurement.

### Step 3 — Bob's measurement circuit

```python
def measure_qubit(basis: int) -> QuantumCircuit:
    qc = QuantumCircuit(1, 1)
    if basis == 1:
        qc.h(0)
    qc.measure(0, 0)
    return qc
```

In a full simulation, Alice's state preparation and Bob's measurement are composed (or simulated as statevectors).

### Step 4 — Batch simulation with Aer

Two common approaches:

**A. One circuit per qubit (simple, clear)**

- Loop over `n` qubits
- Build Alice prep → (optional Eve) → Bob measure
- Run with `AerSimulator`, collect measurement counts

**B. Single n-qubit circuit (efficient for large n)**

- `n` quantum registers
- Encode each qubit independently
- Measure all at end

Start with **A** for learning; refactor to **B** if performance matters.

Example execution pattern:

```python
from qiskit_aer import AerSimulator

sim = AerSimulator()
job = sim.run(circuit, shots=1)
result = job.result()
counts = result.get_counts()
```

### Step 5 — Sifting (classical post-processing)

After simulation, Bob has measurement outcomes `bob_results[i]`.

Keep index `i` only when `alice_bases[i] == bob_bases[i]`:

```python
sifted_alice = [alice_bits[i] for i in range(n) if alice_bases[i] == bob_bases[i]]
sifted_bob   = [bob_results[i] for i in range(n) if alice_bases[i] == bob_bases[i]]
```

Without an eavesdropper, `sifted_alice == sifted_bob` (ideal simulator).

### Step 6 — Error rate (QBER)

When Eve is present (or under noise), compare sifted keys:

```python
errors = sum(a != b for a, b in zip(sifted_alice, sifted_bob))
qber = errors / len(sifted_alice) if sifted_alice else 0.0
```

Typical threshold: if QBER is too high (~11% for BB84 under ideal attack models), abort the protocol.

### Step 7 — Optional: Eve (intercept–resend attack)

1. Eve measures each qubit in a random basis.
2. Eve re-prepares a qubit from her measurement result and sends it to Bob.
3. This introduces ~25% QBER when bases are mismatched — detectable by Alice and Bob.

Implement Eve as a middle layer between Alice's encoding and Bob's measurement.

### Step 8 — Optional: privacy amplification & authentication

For a complete QKD story (beyond basic BB84 demo):

- **Error correction** (e.g., Cascade, LDPC) — reconcile remaining errors
- **Privacy amplification** (e.g., universal hashing) — remove Eve's partial information
- **Authentication** — prevent man-in-the-middle on the classical channel

These are classical post-processing steps; Qiskit is only needed for the quantum part.

---

## 7. Suggested Module API

Design a small, testable API:

```python
# bb84/protocol.py

def run_bb84(n_qubits: int, seed: int | None = None, eve: bool = False) -> dict:
    """
    Returns:
        alice_bits, alice_bases, bob_bases, bob_results,
        sifted_key, qber, basis_match_fraction
    """
    ...
```

```python
# run_bb84.py
if __name__ == "__main__":
    result = run_bb84(n_qubits=100, seed=42, eve=False)
    print(f"Sifted key length: {len(result['sifted_key'])}")
    print(f"QBER: {result['qber']:.2%}")
```

---

## 8. Testing Checklist

| Test | Expected outcome |
|------|------------------|
| No Eve, same bases | Sifted keys match 100% |
| No Eve, random bases | ~50% of qubits survive sifting |
| With Eve (intercept–resend) | QBER ≈ 25% (statistical) |
| `seed` fixed | Reproducible results |
| `n_qubits = 1` | Edge case runs without error |

---

## 9. Common Pitfalls

1. **Basis label confusion** — Be consistent: document whether `0 = Z`, `1 = X` everywhere.
2. **Measuring too early** — Alice must not measure; only Bob measures after receiving the qubit.
3. **Forgetting Hadamard on X-basis measure** — Bob must apply `H` before measure when basis is X.
4. **Comparing unsifted keys** — Always sift before computing QBER or key equality.
5. **Qiskit 1.x API changes** — Use `qiskit_aer.AerSimulator`; older `qiskit.BasicAer` is deprecated.

---

## 10. References

- C. H. Bennett and G. Brassard, *Quantum cryptography: Public key distribution and coin tossing*, 1984.
- [Qiskit Textbook — Quantum Key Distribution](https://qiskit.org/learn/intro-qc-qkd)
- [Qiskit Aer documentation](https://qiskit.github.io/qiskit-aer/)

---

## 11. Quick Start Summary

1. Install **Python 3.10+** and verify with `python3 --version`.
2. Create a virtual environment and install `qiskit`, `qiskit-aer`, `numpy` (and optionally `matplotlib`).
3. Generate random bits and bases for Alice and Bob.
4. Encode qubits with Z/X bases using `I`, `X`, `H` gates.
5. Simulate transmission; Bob measures in his chosen bases.
6. Sift keys where bases match.
7. Compute QBER; optionally add Eve to verify detection.
8. Visualize and document results.

Next step: implement `bb84/protocol.py` and `run_bb84.py` following this guide.
