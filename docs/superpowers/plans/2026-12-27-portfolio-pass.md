# Cipher Portfolio Pass Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Clean-history, portfolio-grade copy of Cipher with per-user isolation, env CORS, refreshed deps, seed data, README; no public push without Kevin's approval.
**Architecture:** Ownership = case.created_by OR assigned_to; helper `app/ownership.py` returns 404 for non-owners (no existence leak); all case-scoped routers gate through it; stats/global analytics filter to owned cases.
**Tech:** FastAPI, SQLAlchemy 2 (portable Uuid/JSON-variant so tests run on SQLite, prod Postgres), PyJWT, bcrypt direct.

Baseline (27 Dec 2026): suite needs Postgres; with SQLite compile shim 19 passed / 7 failed / 71 errors (UUID binding) — root cause: PG-only types.

- [ ] Portable model types + SQLAlchemy 2 + dep refresh (python-jose→PyJWT, passlib→bcrypt)
- [ ] conftest: SQLite default + env defaults; suite green baseline
- [ ] RED: tests/test_isolation.py — user B cannot see/modify user A's case/entities/intel/alerts/relationships/osint/analytics/stats/notes
- [ ] GREEN: ownership helper applied to all routers; CORS env-configured
- [ ] Seed script (fictional data), README, .env.example complete
- [ ] Ruff + Biome, frontend build, Betterleaks 0 findings, fresh git init + initial commit
- [ ] Screenshots if frontend+seed run locally; else honest note
- [ ] Reviewer subagent (requesting-code-review) + verification-before-completion
