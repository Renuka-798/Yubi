# BondIQ – High-Precision Bond Pricing & Risk Engine

BondIQ is a deterministic Python fixed-income valuation prototype developed for the **Yubi Engineering Campus Challenge – Problem 1: High-Precision Bond Pricing Engine**.

It calculates bond prices, generates contractual cash flows, handles day-count conventions, solves yield to maturity, and measures interest-rate risk.

## Features

- Coupon schedule generation with calendar-month and end-of-month handling.
- Multiple day-count conventions:
  - ACT/ACT-ISDA
  - ACT/365F
  - ACT/360
  - 30/360-US
  - 30E/360
- Discounted cash flow valuation.
- Clean price, dirty price, and accrued interest calculations.
- Yield to maturity (YTM) solved using the bisection method.
- Macaulay duration and modified duration.
- Convexity calculation.
- Duration-convexity price shock estimation and exact repricing.
- Constant-elasticity demand scenario function.
- Automated unit and invariant-oriented tests.
- Reproducible local performance benchmark.

## Project Structure

```text
bondiq/
│
├── benchmarks/
│   └── benchmark.py
│
├── data/
│   └── sample_bonds.json
│
├── src/
│   └── bondiq/
│       ├── __init__.py
│       ├── cli.py
│       ├── daycount.py
│       ├── elasticity.py
│       ├── engine.py
│       ├── models.py
│       └── schedule.py
│
├── tests/
│   └── test_bondiq.py
│
├── .gitignore
├── Dockerfile
├── Makefile
├── pyproject.toml
├── README.md
├── requirements.txt
└── SUBMISSION.md
```

## Scope and Assumptions

This MVP models fixed-rate bullet bonds with periodic coupon payments and one principal repayment at maturity.

The current implementation does not support:

- Floating-rate notes.
- Callable or putable bonds.
- Amortizing principal.
- Business-day calendars and holiday adjustments.
- Ex-coupon rules and settlement lags.
- Inflation-linked bonds.
- Full market-data ingestion.

The supported 30/360-US implementation is a simplified NASD-style variant and does not implement every February-end special case. ACT/ACT-ISDA is not ACT/ACT-ICMA.

Initial coupon stubs are prorated against the nominal regular coupon period using the selected day-count convention. Discount time is measured in scheduled coupon-period units.

Legal term-sheet conventions must be verified before production use.

Financial calculations use Python `Decimal` arithmetic. Fractional discount exponents use Python Decimal power under the active decimal context. Numerical results should be independently validated against a market-standard reference library before production use.

## Requirements

- Python 3.12 or later.
- No third-party runtime packages required.

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Renuka-798/Yubi.git
cd Yubi
```

Create a virtual environment:

**Windows CMD:**

```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

## Running the Application

### Windows Command Prompt (CMD)

From the repository root:

```cmd
set PYTHONPATH=src
python -m bondiq.cli
```

### Windows PowerShell

```powershell
$env:PYTHONPATH="src"
python -m bondiq.cli
```

### Linux / macOS

```bash
PYTHONPATH=src python -m bondiq.cli
```

The CLI reads the sample bond data and displays structured JSON containing pricing and risk results.

### Using Make

If GNU Make is installed:

```bash
make run
```

On Windows, Make is optional. The direct Python commands above work without installing it.

## Input Data

Edit:

```text
data/sample_bonds.json
```

Each record contains:

- `bond_id`
- `bond`
- `yield_rate`

The bond object contains the contractual bond details, including face value, coupon rate, issue date, maturity date, settlement date, payment frequency, and day-count convention.

Interest rates are represented as decimals.

For example:

```text
5% = 0.05
```

## Running Automated Tests

### Windows CMD

```cmd
set PYTHONPATH=src
python -m unittest discover -s tests -v
```

### Windows PowerShell

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

### Linux / macOS

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The current test suite contains 19 tests covering day-count calculations, pricing invariants, YTM, risk measures, invalid inputs, and elasticity behavior.

**Latest local validation:** 19 tests passed.

## Performance Benchmark

Run the benchmark from the project root:

```cmd
python benchmarks/benchmark.py
```

The benchmark measures combined bond pricing and risk calculations and reports:

- Total execution time.
- Throughput in valuations per second.
- Mean latency.
- P50 latency.
- P95 latency.
- P99 latency.
- Python version and operating system.

### Recorded Local Benchmark

Environment: Python 3.14.7, Windows 11.

| Metric | Result |
|---|---:|
| Iterations | 1,000 |
| Total execution time | 5.149903 seconds |
| Throughput | 194.18 valuations/sec |
| Mean latency | 5.149 ms |
| P50 latency | 5.053 ms |
| P95 latency | 5.535 ms |
| P99 latency | 7.294 ms |

These are machine-dependent local microbenchmark results. The benchmark excludes API, network, database, and distributed-system overhead. It is not a production load test.

## Docker Execution

Build the Docker image:

```bash
docker build -t bondiq:1.0 .
```

Run the application:

```bash
docker run --rm bondiq:1.0
```

## Core Mathematical Approach

### 1. Dirty Price

Dirty price is calculated as the present value of future contractual cash flows:

\[
P_{dirty} = \sum_{i=1}^{n}
\frac{CF_i}{(1+y/m)^{m t_i}}
\]

Where:

- \(CF_i\) = Future coupon or principal cash flow.
- \(y\) = Annual yield.
- \(m\) = Coupon payment frequency per year.
- \(t_i\) = Time to payment in scheduled coupon-period units expressed as years.

### 2. Clean Price

\[
P_{clean} = P_{dirty} - AI
\]

Where \(AI\) is accrued interest.

### 3. Yield to Maturity

YTM is calculated using the bisection method by finding the yield at which the modeled dirty price equals the target clean price plus accrued interest.

### 4. Interest-Rate Risk

The engine calculates:

- Macaulay duration.
- Modified duration.
- Convexity.

It also provides a duration-convexity price shock estimate and exact repricing under a changed yield.

## Important Invariants

The implementation verifies the following properties:

1. Settlement must be on or after the issue date and strictly before maturity.
2. Yield must be greater than negative coupon frequency.
3. Clean price plus accrued interest equals dirty price.
4. Principal is repaid exactly once, at maturity.
5. For positive future cash flows, bond price decreases as yield increases.
6. YTM round-trips a modeled clean price within solver tolerance.
7. Duration and convexity are positive for ordinary positive-cash-flow bonds.

## Trade-Offs and Scalability

The implementation uses Python's standard library to minimize external dependencies and startup overhead.

The bisection method prioritizes numerical robustness and predictable convergence over potentially faster derivative-based methods.

For higher throughput, potential improvements include:

- Caching immutable coupon schedules.
- Batching bond valuations.
- Reducing repeated cash-flow construction.
- Profiling numerical calculations.
- Introducing parallel or distributed processing when workload requirements justify it.

## Limitations and Production Considerations

BondIQ is an engineering challenge prototype, not a production trading or accounting system.

It does not claim universal market-convention parity. A production implementation would require:

- Convention-by-convention reference data.
- Business-day and holiday calendars.
- Settlement and ex-coupon rules.
- Independent price verification.
- Market-data validation and controls.
- Operational risk and audit controls.

## Author

**Renuka Devi**  
Vellore Institute of Technology  
GitHub: [Renuka-798](https://github.com/Renuka-798)

**Challenge:** Yubi Engineering Campus Challenge – Problem 1