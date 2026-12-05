# Problem 1 – High-Precision Bond Pricing Engine

**Candidate Name:** Renuka Devi  
**Institution & Roll Identifier:** Vellore Institute of Technology | 23BCE8150  
**GitHub Repository Link:** https://github.com/Renuka-798/Yubi  
**Target Commit Hash:** 0f2853474bc4fbdf8762f3e46be30725110bc5c6

## 1. Problem Definition

BondIQ is a deterministic bond valuation engine for fixed-rate bullet bonds. It handles contractual cash flows, day-count conventions, yield-based discounting, accrued interest, clean and dirty prices, and interest-rate risk measures.

## 2. Solution Approach with Use Case

A user supplies bond details, including face value, coupon rate, issue date, maturity date, settlement date, payment frequency, day-count convention, and yield.

The engine generates coupon and principal cash flows, discounts future payments, calculates clean and dirty prices, accrued interest, yield to maturity (YTM), Macaulay duration, modified duration, and convexity.

A constant-elasticity function provides an illustrative demand scenario based on price changes. It is not presented as an empirically calibrated market-impact model.

## 3. User Interface Design

The MVP provides a JSON-based input interface and command-line execution. The CLI processes three representative bonds and displays structured JSON containing valuation and risk metrics.

Execution commands:

`set PYTHONPATH=src`

`python -m bondiq.cli`

## 4. System Architecture & Technical Approach

The implementation is modular, with separate components for bond models, day-count calculations, coupon schedule generation, pricing and risk calculations, elasticity, CLI execution, automated tests, and benchmarks.

Python Decimal arithmetic is used for financial calculations. YTM is solved using the bisection method, providing a bracketed and robust numerical approach.

Discounting uses scheduled coupon-period units consistent with nominal yield compounding frequency. Day-count fractions are used for accrued interest and stub-period calculations.

## 5. Invariants, Concurrency & Edge Conditions

The automated test suite contains 19 tests, all passing locally.

Verified cases include:
- ACT/ACT-ISDA, ACT/365F, ACT/360, and 30E/360 day-count calculations.
- Zero-coupon and par-bond pricing.
- Clean price plus accrued interest equals dirty price.
- Principal repayment occurs at maturity.
- Bond prices decrease when yields increase.
- YTM round-trip consistency.
- Positive duration and valid price-shock calculations.
- Short first-stub coupon proration.
- Invalid dates, yields, and price inputs.
- Negative elasticity reduces modeled demand when price increases.

The current implementation is single-process and does not claim service-level concurrency guarantees.

## 6. Empirical Benchmarks & Performance Metrics

A local benchmark executed 1,000 combined pricing and risk calculations.

**Environment:** Python 3.14.7, Windows 11.

| Metric | Result |
|---|---:|
| Iterations | 1,000 |
| Total execution time | 5.149903 seconds |
| Throughput | 194.18 valuations/second |
| Mean latency | 5.149 ms |
| P50 latency | 5.053 ms |
| P95 latency | 5.535 ms |
| P99 latency | 7.294 ms |

This is a local microbenchmark of pricing and risk calculations. It excludes API, network, database, and distributed-system overhead. These results should not be interpreted as production load-test capacity.

## 7. Trade-Off Analysis & Scalability Limits

The standard-library-based implementation minimizes external dependencies and startup overhead. Bisection prioritizes numerical robustness over the potentially faster convergence of derivative-based methods.

The current scope is limited to fixed-rate bullet bonds. It does not yet implement a complete institutional term-sheet platform, including business-day calendars, callable bonds, floating-rate instruments, or amortizing structures.

For 10x throughput, the next improvements would include profiling, caching immutable coupon schedules, batching valuations, and optimizing repeated cash-flow construction. Distributed processing would be considered only when measured workload requirements justify it.

## 8. AI Assistance Audit Log

ChatGPT assisted with architecture, code drafting, test design, and debugging.

During initial validation, an early generated pricing approach used raw ACT/ACT-ISDA year fractions directly as coupon-period discount exponents. This caused a par bond spanning a leap year to price at approximately 100.0008003 instead of 100.

The issue was identified through the par-bond invariant test. The discount-time calculation was corrected to use scheduled coupon-period units consistent with the nominal compounding frequency, while retaining day-count fractions for accrued interest and stub handling.

The regression test `test_par_bond_prices_at_par` now passes. The complete 19-test suite was executed locally and passed.