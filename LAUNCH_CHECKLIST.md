# Vuemorphic Launch Checklist

Target: Ship to Reddit/HN with confidence. Priority: verification integrity → feature completeness → documentation polish.

## Phase 1: Verification Integrity (Critical Path)

### 1.1 Cross-Tier Smoke Test (Blocker for Phases 2–3)
**Status:** ❌ Not Started  
**Scope:** Create `tests/test_verify_tiers.py` with fixtures for each tier.

Tests must verify:
- **Tier 1 (Remnants):** `className=` → REMNANT, clean SFC → PASS (false positive check)
- **Tier 1.5 (Postfilter):** `TODO(vuemorphic):` → POSTFILTER, `// TODO:` → POSTFILTER, prose preamble → POSTFILTER, clean → PASS
- **Tier 1.6 (Missing imports):** `./does-not-exist` → POSTFILTER, `../parent/file` → POSTFILTER, existing import → PASS
- **Tier 2 (Compile):** Malformed SFC → COMPILE, valid → PASS
- **Tier 3 (TSC):** Type error in target file → TSC, cascade error → CASCADE, type-clean → PASS
- **Tier 4 (ESLint):** ESLint violation → **ESLINT** (not TSC), clean → PASS
- **Tier 5 (Visual):** Render diff → VISUAL, identical → PASS (once wired)

**Multi-tier fixture:** Component with both REMNANT + POSTFILTER issues should fail at REMNANT (cheapest-first ordering).

**Estimate:** 4 hours  
**Deliverable:** Full test coverage, all tiers exercised on known-bad and known-good inputs.

---

### 1.2 Wire Up Regression Check + Visual Tier
**Status:** ❌ Not Started  
**Scope:** `src/vuemorphic/graph/nodes.py` call site integration.

**1.2a) Add `check_project_regression` call after PASS**
- After `verify_vue_file` returns PASS, invoke `check_project_regression(target_dir)`
- If regression detected, return new status `VerifyStatus.REGRESSION` (not CASCADE)
- Handle REGRESSION in state machine: escalate to manual review (don't requeue this node, flag the broken downstream)

**1.2b) Wire Tier 5 into call site**
- Pass `vue_url`, `baseline_dir`, `myopex_dir` from config to `verify_vue_file`
- Add config keys: `"vue_dev_server": "http://localhost:5173"`, `"myopex_baseline": "baseline-dir/path"`, `"myopex_dir": "project/path"`
- Tier 5 becomes a real tier, not a phantom

**1.2c) Update VerifyStatus enum**
- Add `REGRESSION = "REGRESSION"` for post-pass regression detection
- Add `ESLINT = "ESLINT"` (separate from TSC for telemetry clarity)

**Estimate:** 2 hours  
**Deliverable:** Regression check runs + returns clear status; Tier 5 executes on configured projects.

---

### 1.3 Bug Fixes (In Order of Impact)
**Status:** ❌ Not Started

**Bug #1: Tier 3 Speculative Write Rollback** (verify.py:273)
- Add `.bak` backup: before `vue_path.write_text()`, save `original_content = vue_path.read_text() if vue_path.exists() else None`
- In `_check_tsc` exception/failure path, restore: `if original_content: vue_path.write_text(original_content)`
- **Estimate:** 15 min

**Bug #2: Cascade Error Format Mismatch** (verify.py:252)
- Fix `_first_error_with_context` regex: change `:(\d+):\d+:` to handle both `:line:col:` and `(line,col):` formats
- Test against actual vue-tsc output from a failing project
- **Estimate:** 20 min

**Bug #3: Missing `../` Import Detection** (verify.py:156-163)
- Extend `_check_missing_imports` to handle `../relative/path`
- Parse `../` relative to the component's directory, not always `src/components/`
- **Estimate:** 15 min

**Bug #4: ESLint Stderr Swallowing** (verify.py:341)
- Split error handling: check `proc.stderr` for config errors before skipping gracefully
- If ESLint config error detected, return ESLINT status with hint
- **Estimate:** 10 min

**Bug #5: Tier 2 CWD Brittleness** (verify.py:206)
- Replace hardcoded `parent.parent.parent` with explicit `cwd=target_dir` parameter
- Add startup check that `@vue/compiler-sfc` resolves in the target directory
- **Estimate:** 20 min

**Bug #6: Tier 5 Capture Failure Returns None** (verify.py:378)
- Instead of `return None`, return `VerifyResult(VerifyStatus.VISUAL_CAPTURE_FAILED, ...)`
- Add `VISUAL_CAPTURE_FAILED` to enum (distinct from VISUAL)
- State machine can then escalate or retry
- **Estimate:** 10 min

**Total Bug Fixes Estimate:** ~1.5 hours

---

## Phase 2: Feature Completeness

### 2.1 Startup Tooling Self-Check
**Status:** ❌ Not Started  
**Scope:** `src/vuemorphic/verification/verify.py` → add `check_tier_availability()` function.

On first call to `verify_vue_file`, log which tiers are available:
- Tier 2: `@vue/compiler-sfc` installed? ✓/✗
- Tier 3: `vue-tsc` available? ✓/✗
- Tier 4: `eslint` configured? ✓/✗
- Tier 5: `myopex` available? ✓/✗

If tiers skip silently, user should see a warning at startup, not discover it mid-run.

**Estimate:** 1 hour

### 2.2 Verify Retry Context Branching
**Status:** ⚠️ In Progress  
**Note:** Check `nodes.py` to see if `route_after_verify()` or retry context builders branch on `verify_status`. If yes, ESLint status conflation (#4 above) is critical; if no, it's polish.

**Estimate:** 30 min (research only)

---

## Phase 3: Documentation & Launch

### 3.1 Quick Start for New Users
**File:** `docs/pages/getting-started.md` (new)
- Install (Python 3.11+, uv)
- Set up a React source project (using example project or own)
- Run Phase A
- Run Phase B (first 3 nodes for testing)
- Inspect results
- Common gotchas

**Estimate:** 1 hour

### 3.2 Troubleshooting FAQ
**File:** `docs/pages/troubleshooting.md` (new)
- "vue-tsc timeout — what's happening?"
- "My component fails with REMNANT — what do I fix?"
- "Cascade errors keep requeuing — how do I debug?"
- "Phase A extraction failed on my project — what could be wrong?"
- "How do I manually fix a blocked node?"

**Estimate:** 1 hour

### 3.3 Configuration Reference
**File:** `docs/pages/configuration.md` (new)
- Annotated `vuemorphic.config.json` with all possible keys
- Backend selection (claude CLI vs Anthropic API vs Ollama)
- Parallelism tuning
- Model tier selection per component class
- Review mode options

**Estimate:** 1 hour

### 3.4 Claude Code Skill: "How to Use Vuemorphic"
**Status:** ❌ Not Started  
**Scope:** Skill for users who want to run vuemorphic in Claude Code terminal.

- Skill file: `vuemorphic-usage.md` (see separate design below)
- Triggers: "convert React to Vue", "run vuemorphic", "set up translation", "translate my components"
- Provides: Step-by-step walkthrough with Claude Code integration

**Estimate:** 2 hours (design + skill authoring)

### 3.5 Example Walkthrough
**File:** `docs/pages/walkthrough.md` (new)
- Pick one of the three projects (argus, jj-canvas, signal-canvas)
- Screenshot Phase A output (manifest structure)
- Show sample converted components with before/after
- Highlight one interesting conversion (complex component)
- Show failure diagnosis on a blocked node

**Estimate:** 1.5 hours

### 3.6 Contribution Guide (if OSS)
**File:** `CONTRIBUTING.md` (new)
- Code style (ruff, mypy, pytest)
- How to add a new tier
- How to test a new prompt template
- How to file a bug vs a feature request

**Estimate:** 1 hour

---

## Phase 4: End-to-End Validation

### 4.1 Run Full Conversion on a Real Example
**Scope:** Pick one small-to-medium example (jj-canvas: 30 components, ~30% complex).
- Run Phase A, inspect manifest
- Run Phase B with `--max-nodes 10` to see a mix of passes, failures, cascades
- Document success rate, failure patterns, time taken
- Screenshot a complex component conversion (before/after)

**Estimate:** 2 hours (including any quick fixes found)

### 4.2 Verify Documentation Against Live Example
- Does the Quick Start guide work?
- Does troubleshooting FAQ cover errors we see?
- Are config keys correctly documented?

**Estimate:** 1 hour

---

## Timeline & Blockers

| Phase | Effort | Blocker | Notes |
|-------|--------|---------|-------|
| **1.1 Smoke Test** | 4h | **NONE** (start here) | Unblocks 1.2 & 1.3 verification |
| **1.2 Wire-Up** | 2h | 1.1 must pass | Unblocks end-to-end validation |
| **1.3 Bug Fixes** | 1.5h | 1.1 must pass | Bugs validate via smoke test |
| **2.1 Tooling Self-Check** | 1h | None | Nice-to-have, not critical |
| **2.2 Retry Context Check** | 0.5h | None | Informs priority of Bug #4 |
| **3.1–3.6 Docs** | 7h | 1.1–1.3 complete | Can parallel with Phase 2 |
| **4.1–4.2 E2E Validation** | 3h | 1.1–1.3, 3.1–3.6 complete | Final gate before launch |

**Total:** ~20 hours

**Recommended Sequence:**
1. Start 1.1 (smoke test) — this is the load-bearing item
2. Once 1.1 is green, run 1.2 & 1.3 in parallel
3. Once verification is solid, run docs (3.1–3.6) in parallel with 2.1
4. Run 4.1–4.2 as final gate

---

## Definition of Done

✅ All verification tiers tested on known-good and known-bad inputs  
✅ Regression check + Tier 5 wired into call site  
✅ All 6 bugs fixed and covered by smoke test  
✅ Tooling availability checked at startup  
✅ Quick start guide tested and working  
✅ Troubleshooting FAQ covers common failure modes  
✅ Configuration reference complete  
✅ Claude Code skill published  
✅ E2E walkthrough on a real example (with screenshots)  
✅ Zero known silent failures (all tiers visible or explicitly skipped with reason)

---

## Post-Launch Monitoring

After posting to Reddit/HN:
- Monitor Issues for common setup problems
- Track telemetry (verify_status distribution) for unexpected failure modes
- Collect user feedback on documentation gaps
- Plan Phase 1 bug fixes if any surface
