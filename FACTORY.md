# FACTORY.md — Tri-Seat Autonomous Dark Factory (Small-Model Optimized)

## 1. Architecture Overview
This dark factory coordinates **three specialized coding-agent seats** inside a single **BAND Desktop** room using strict role separation, compact token budgets (< 600 tokens per stage handoff), and a mandatory air-gapped container verification gate.

```text
Incoming Multi-Stage Task
          │
          ▼
┌──────────────────────────────┐
│ Seat 01: Architect           │  Decomposes stages, writes handoffs/stage-XX-spec.md,
│ (Planner & Re-Planner)       │  defines deterministic tests & container contract
└──────────────┬───────────────┘
               │ [HANDOFF -> SEAT-02]
               ▼
┌──────────────────────────────┐
│ Seat 02: Builder             │  Implements minimal zero-egress modules + Dockerfile,
│ (Zero-Egress Engineer)       │  runs local smoke tests, fixes Seat 03 bug reports
└──────────────┬───────────────┘
               │ [HANDOFF -> SEAT-03]
               ▼
┌──────────────────────────────┐
│ Seat 03: Verifier            │  Runs adversarial + regression tests & offline
│ (Adversarial & Container Gate)│  clean-container boot check (--network none)
└──────┬───────────────┬───────┘
       │ FAIL (<=2)    │ PASS
       ├─► Seat 02     └─► Seat 01 (Next Stage / Final Release)
       │ FAIL (>2)
       └─► Seat 01 (Escalate & Re-Plan)
```

## 2. Why This Factory Excels with Open-Weight Small Models
Targeting the **Small-Model Prize Pool ($2,000)** requires compensating for smaller context windows and weaker long-horizon planning:
1. **Bounded Handoff Artifacts:** Every stage spec (`handoffs/stage-XX-spec.md`) is capped at < 600 tokens with exact file paths, schemas, and test commands so 7B–32B open-weight models (e.g., `Qwen2.5-Coder-14B/32B`, `Qwen3-Coder`, `DeepSeek-R1-Distill-Qwen-14B`) stay laser-focused without context drift.
2. **Role Isolation Prevents Confirmation Bias:** Seat 02 never certifies its own code; Seat 03 independently tests every acceptance criterion and enforces regression sweeps.
3. **2-Retry Circuit Breaker:** If Seat 02 fails the same Seat 03 test twice, Seat 03 automatically escalates to Seat 01 to simplify or re-architect the interface—preventing infinite small-model repair loops.

## 3. Clean-Container & Zero-Egress Verification
Every stage milestone passes an offline container check before completion:
- All dependencies are installed during `docker build` (never at runtime).
- The final image is verified with `docker run --network none` (or isolated loopback) to guarantee zero outbound network calls and instant clean startup.

## 4. Preflight & Quality Gates
Run `python3 scripts/factory_preflight.py` before submission to verify:
1. All 3 seat mandates exist, define explicit handoff tags, and pass the **genericity audit** (no task-specific hardcoding).
2. Zero committed secrets or API keys across the repository.
3. Required submission artifacts (`FACTORY.md`, `mandates/`, `.env.example`) are present.
