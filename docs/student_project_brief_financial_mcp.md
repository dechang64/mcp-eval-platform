# Student Project Brief: Financial-Domain MCP Tool Evaluation

**Module**: SAT101 / PSP409-style capstone · **Effort**: 8 weeks · **Output**: open-source benchmark + report

## Gap (why this project exists)

The 2025-26 MCP benchmarking wave is crowded but generation-blind and
domain-blind:

| Benchmark | Real servers | Domain | Protocol-generational |
|---|---|---|---|
| MCP-Atlas (arXiv 2602.00933) | yes | general, finance weakest | no |
| MCPVerse (arXiv 2508.16260) | 550+ tools | general | no |
| ComplexMCP (arXiv 2605.10787) | 7 sandboxes | general | no |
| MCP-SafetyBench / MSB / COPEX | yes | security | no |

**No benchmark evaluates financial-domain MCP tools, and none attributes
scores across the five MCP protocol generations (2024-11-05 → 2026-07-28).**

## Task

Build a financial-domain MCP tool benchmark on top of this platform:

1. **Tool corpus (weeks 1-3)**: wrap 20-40 realistic financial tools as MCP
   servers (pricing lookups, portfolio math, loan amortization, FRED series,
   tax-bracket calculations, FX conversion) across the three most common
   protocol generations.
2. **Ground truth (week 4)**: outcome-based scoring with exact numeric
   answers + unit/tolerance conventions; every task timestamped (point-in-time
   discipline — answers must not depend on post-hoc data).
3. **Evaluation (weeks 5-6)**: run N frontier agents; report per-generation,
   per-tool-family results; decompose failures into *tool-choice errors*,
   *parameter errors*, and *pipeline artifacts* (two-level attribution).
4. **Report (weeks 7-8)**: benchmark paper draft + release.

## Key readings

- Jin (2026) white-box audit of InvestorBench (XJTLU PSP409)
- Wang (2026) rta-bench-1, arXiv 2611.19530 — look-ahead-free scoring
- Zhu et al. (2026) KTD-Fin, arXiv 2605.28359 — masking + Barra attribution
- Peng et al. (2026) FinCosmos, arXiv 2611.07464 — open-world evaluation
- This repo: `modules/pipeline_validity.py` (two-level attribution)
