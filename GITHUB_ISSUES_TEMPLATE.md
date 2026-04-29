# GitHub Issues Template for Launch Work

Copy and paste each issue below into GitHub Issues. Reference commit `7c56155` for context.

---

## EPIC: Pre-Launch Verification Integrity (Critical Path)

**Title:** `[EPIC] Pre-launch verification integrity — smoke test, wiring, bug fixes`

**Description:**

Advisor review (commit 7c56155) identified 2 dead-code paths and 8 bugs in the verification pipeline. This epic tracks critical work to ensure verification is bulletproof before public launch.

**Why this matters:**
- `check_project_regression()` and Tier 5 (myopex visual) are defined but never called
- Success rate is measured against a weaker oracle than intended (vue-tsc + eyeballs, not visual verification)
- Smoke test is the only defense against future "function exists but nobody calls it" bugs

**Approach:**
1. Build cross-tier smoke test (validates all tiers run correctly)
2. Wire up regression check + Tier 5 into nodes.py call site
3. Fix 6 identified bugs in verification pipeline

**Estimated effort:** 7.5 hours  
**Blocks:** All other pre-launch work  
**References:** LAUNCH_CHECKLIST.md Phase 1

---

## Issue #1: Build Cross-Tier Smoke Test Suite

**Title:** `test(verify): add cross-tier smoke test with fixtures for all 5 tiers`

**Description:**

Create `tests/test_verify_tiers.py` with fixtures to validate each verification tier executes correctly. This is the blocker for wiring and bug fixes.

**Requirements:**
- [ ] Create 10 test fixtures (one per tier + multi-tier + positive control)
  - REMNANT tier: `className=` in template → fails REMNANT
  - POSTFILTER tier: unfilled `TODO(vuemorphic):` → fails POSTFILTER
  - POSTFILTER tier: model bail-out `// TODO:` → fails POSTFILTER
  - POSTFILTER tier: prose preamble before SFC → fails POSTFILTER
  - POSTFILTER tier (1.6): missing import `./does-not-exist` → fails POSTFILTER
  - POSTFILTER tier (1.6): missing parent import `../does-not-exist` → fails POSTFILTER
  - COMPILE tier: malformed SFC structure → fails COMPILE
  - TSC tier: type error in target file → fails TSC
  - CASCADE tier: errors in other files only → fails CASCADE
  - ESLint tier: lint violation → fails ESLINT
  - Multi-tier fixture: has both REMNANT + POSTFILTER issues → fails at REMNANT (cheapest-first)
  - Clean fixture: valid Vue SFC → passes all tiers → PASS

- [ ] Verify false positives (clean code doesn't trigger failures)
- [ ] Test tier ordering (cheapest-first is enforced)
- [ ] Validate retry_context is populated with actionable guidance

**Acceptance criteria:**
- All 12 fixtures pass expected assertions
- Tier ordering test fails if tiers run out of order
- Zero silent skips (all tiers execute or log why they skip)

**Effort:** 4 hours  
**Blocks:** #2, #3  
**Related:** LAUNCH_CHECKLIST.md Phase 1.1

---

## Issue #2: Wire Up Regression Check + Tier 5

**Title:** `feat(verify): integrate check_project_regression + visual diff tier into call site`

**Description:**

`check_project_regression()` and Tier 5 (myopex visual) are defined but never invoked. Wire them into the nodes.py call site and add proper status handling.

**Requirements:**

### 2a) Add regression check call
- [ ] In `graph/nodes.py`, after `verify_vue_file()` returns PASS, call `check_project_regression(target_dir)`
- [ ] If regression detected, return new `VerifyStatus.REGRESSION` (not CASCADE)
- [ ] Update state machine routing: REGRESSION → send to manual review (don't requeue this node)
- [ ] Document: regression means "new component is fine but broke a downstream component"

### 2b) Wire Tier 5 into call site
- [ ] Extract `vue_url`, `baseline_dir`, `myopex_dir` from config (if present)
- [ ] Pass these to `verify_vue_file()` so Tier 5 is actually invoked
- [ ] Add to `vuemorphic.config.json` keys:
  - `"vue_dev_server": "http://localhost:5173"`
  - `"myopex_baseline": "path/to/baseline"`
  - `"myopex_dir": "path/to/myopex/project"`

### 2c) Update enum
- [ ] Add `REGRESSION = "REGRESSION"` to `VerifyStatus` enum
- [ ] Add `ESLINT = "ESLINT"` to `VerifyStatus` enum (separate from TSC, for telemetry)
- [ ] Update all state machine routing to handle both

**Acceptance criteria:**
- Regression check runs after every PASS
- Tier 5 executes on projects with vue_url + baseline_dir configured
- State machine routing correct for REGRESSION status
- Config documentation updated

**Effort:** 2 hours  
**Blocks:** #3, #4 (E2E validation)  
**Depends on:** #1 (smoke test must pass first to verify this doesn't break things)  
**Related:** LAUNCH_CHECKLIST.md Phase 1.2

---

## Issue #3: Fix 6 Verification Pipeline Bugs

**Title:** `fix(verify): address 6 identified bugs in verification tiers [1-6 sub-issues]`

**Description:**

Advisor review identified 8 bugs across 5 tiers. This issue tracks 6 critical ones. Each sub-issue should be a separate commit but same PR.

### 3.1 Tier 3: Add Rollback for Speculative Writes

**File:** `src/vuemorphic/verification/verify.py:273`  
**Bug:** `vue_path.write_text()` happens before verification. On failure, broken file stays on disk.  
**Fix:**
- Before write, save original: `original_content = vue_path.read_text() if vue_path.exists() else None`
- On failure, restore: `if original_content: vue_path.write_text(original_content)`
- Test: Verify file is restored even if vue-tsc fails

**Effort:** 15 min

### 3.2 Tier 3: Fix Cascade Error Format Regex

**File:** `src/vuemorphic/verification/verify.py:252`  
**Bug:** `_first_error_with_context()` regex `:(\d+):\d+:` doesn't match vue-tsc's `(line,col):` format. Silently misses line numbers.  
**Fix:**
- Update regex to handle both `:line:col:` and `(line,col):` formats
- Test against real vue-tsc output from a failing project
- Verify line number extraction works for both formats

**Effort:** 20 min

### 3.3 Tier 1.6: Support `../` Relative Imports

**File:** `src/vuemorphic/verification/verify.py:156-163`  
**Bug:** `_check_missing_imports()` only handles `./` and `@/`. Silently skips `../` imports.  
**Fix:**
- Add support for `../relative/path`
- Resolve relative to component's directory, not always `src/components/`
- Test: Import from parent directory should be validated

**Effort:** 15 min

### 3.4 Tier 4: Return `ESLINT` Status, Not `TSC`

**File:** `src/vuemorphic/verification/verify.py:337`  
**Bug:** ESLint failures return `VerifyStatus.TSC`, conflating two failure classes. Breaks telemetry.  
**Fix:**
- Change to return `VerifyStatus.ESLINT` (requires adding enum value in #2c)
- Verify state machine routes ESLINT correctly

**Effort:** 10 min

### 3.5 Tier 2: Replace Hardcoded CWD with Explicit Parameter

**File:** `src/vuemorphic/verification/verify.py:206`  
**Bug:** `cwd=str(vue_path.parent.parent.parent)` assumes fixed directory layout. Brittle.  
**Fix:**
- Replace with explicit `cwd=target_dir` parameter
- Add startup check that `@vue/compiler-sfc` resolves in target directory
- Document: if Tier 2 skips, log reason clearly

**Effort:** 20 min

### 3.6 Tier 5: Return Status on Capture Failure (Don't Skip)

**File:** `src/vuemorphic/verification/verify.py:378`  
**Bug:** `return None` on myopex capture failure skips Tier 5. Component with render errors gets PASS.  
**Fix:**
- Return `VerifyResult(VerifyStatus.VISUAL_CAPTURE_FAILED, ...)` instead
- Add `VISUAL_CAPTURE_FAILED` to enum (distinct from VISUAL)
- State machine can then escalate or retry

**Effort:** 10 min

**Total Effort:** 1.5 hours  
**Depends on:** #1 (smoke test to catch regressions)  
**Related:** LAUNCH_CHECKLIST.md Phase 1.3

---

## Issue #4: E2E Validation on Real Project

**Title:** `test(integration): run full conversion E2E on jj-canvas (30 components)`

**Description:**

Validate that Phase 1 work (smoke test + wiring + bugs) doesn't introduce regressions. Run full Phase A + Phase B on a real project and document results.

**Requirements:**
- [ ] Run Phase A on jj-canvas
  - Verify manifest generation
  - Check idiom detection
  - Confirm topological sort
- [ ] Run Phase B on first 10 components
  - Verify smoke test catches expected failures
  - Check pass/fail distribution
  - Document time taken
- [ ] Run on full 30 components
  - Compare success rate vs. baseline (should be ≥93%)
  - Identify any new failure modes
  - Document failure categories
- [ ] Validate documentation against live example
  - Quick start guide works end-to-end
  - Troubleshooting FAQ covers observed errors
  - Config keys correctly documented

**Acceptance criteria:**
- Success rate ≥93% (matches historical baseline)
- No unexpected failure modes
- Smoke test validates all bugs are fixed
- Documentation tested and working

**Effort:** 3 hours  
**Depends on:** #1, #2, #3 all complete  
**Related:** LAUNCH_CHECKLIST.md Phase 3

---

## Issue #5: Startup Tooling Self-Check (Nice-to-Have)

**Title:** `feat(verify): add startup self-check for tier availability`

**Description:**

Log which verification tiers are available on startup. Prevents silent degradation when tools aren't installed.

**Requirements:**
- [ ] Create `check_tier_availability()` function
- [ ] On first call to `verify_vue_file()`, log:
  - Tier 2: `@vue/compiler-sfc` installed? ✓/✗
  - Tier 3: `vue-tsc` available? ✓/✗
  - Tier 4: `eslint` configured? ✓/✗
  - Tier 5: `myopex` available? ✓/✗
- [ ] If tiers skip, show warning (not silent)
- [ ] Cache result so not checked every run

**Effort:** 1 hour  
**Priority:** Medium (nice-to-have, not blocking)  
**Related:** LAUNCH_CHECKLIST.md Phase 2.1

---

## Issue #6: Documentation Polish (Async, Lower Priority)

**Title:** `docs: add quick start, troubleshooting, configuration reference`

**Description:**

Create user-facing documentation to support public launch. Skill (vuemorphic-usage-skill.md) is done; these are deeper guides.

**Sub-tasks:**
- [ ] **Quick Start Guide** (`docs/pages/getting-started.md`)
  - Install steps, setup, Phase A/B walkthrough, results inspection
- [ ] **Troubleshooting FAQ** (`docs/pages/troubleshooting.md`)
  - Common errors (timeouts, REMNANT, CASCADE loops) + solutions
- [ ] **Configuration Reference** (`docs/pages/configuration.md`)
  - Annotated config.json, backend selection, parallelism tuning
- [ ] **Example Walkthrough** (`docs/pages/walkthrough.md`)
  - Real before/after with screenshots, interesting conversion example
- [ ] **Contribution Guide** (`CONTRIBUTING.md`)
  - Code style, testing, adding tiers, filing bugs

**Effort:** 7 hours total  
**Can parallel:** Phase 1 work (doesn't block critical path)  
**Related:** LAUNCH_CHECKLIST.md Phase 3 (docs)

---

## Dependency Graph

```
#1 (Smoke Test)
  ├→ #2 (Wire-up) → #4 (E2E)
  ├→ #3 (Bug Fixes) → #4 (E2E)
  └→ #5 (Tooling Check) [optional]

#6 (Docs) [can parallel #1-3]

CRITICAL PATH: #1 → #2 → #3 → #4 (7.5 + 3 = 10.5 hours)
TOTAL WITH DOCS: +7 hours → 17.5 hours
```

---

## Timeline After Claude Code is Back

**Sunday EOD or Monday:**
- Start #1 (Smoke Test) — 4 hours
- Parallel: Start #6 docs if desired

**Monday/Tuesday:**
- Complete #1
- Run #2 (Wire-up) — 2 hours
- Run #3 (Bug Fixes) — 1.5 hours
- Start #4 (E2E) — 3 hours

**Wednesday:**
- Complete #4
- Document results
- Finalize docs
- **READY TO POST**

**Total:** ~11 hours of active work + 1–2 hours parallelizable docs work

---

## References

- **Commit:** `7c56155` (docs: add launch readiness plan, checklist, and Claude Code skill)
- **LAUNCH_CHECKLIST.md** — Detailed breakdown of all phases
- **LAUNCH_READINESS_SUMMARY.md** — Executive summary and metrics
- **vuemorphic-usage-skill.md** — Claude Code skill (ready to deploy)
- **Advisor Review:** See commit 7c56155 for advisor's detailed code analysis

---

## Success Criteria for This Work

✅ All verification tiers tested on known-good and known-bad inputs  
✅ Regression check + Tier 5 running and integrated  
✅ All 6 bugs fixed and validated by smoke test  
✅ E2E run on real project shows ≥93% success rate  
✅ Zero known silent failures (all tiers visible or explicitly logged)  
✅ Ready to post to Reddit/HN with confidence

