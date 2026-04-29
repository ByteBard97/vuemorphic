---
name: vuemorphic-usage
description: Step-by-step guide to setting up and running vuemorphic React→Vue translation harness with real-time feedback and troubleshooting
type: skill
triggers:
  - convert React to Vue
  - run vuemorphic
  - set up translation
  - translate my components
  - use vuemorphic
---

# Vuemorphic Usage Guide

This skill guides you through automated React-to-Vue 3 SFC translation using the vuemorphic harness.

## What You'll Do

1. ✓ Verify your environment is ready
2. ✓ Prepare your React codebase (if needed)
3. ✓ Configure vuemorphic for your project
4. ✓ Extract and analyze your components (Phase A)
5. ✓ Translate them to Vue 3 SFCs (Phase B)
6. ✓ Review results and fix any blockers

**Estimated time:** 30 min (Phase A) + 5–15 min per 10 components (Phase B)

---

## Prerequisites Checklist

Before starting, confirm you have:

- [ ] Python 3.11+ (check: `python3 --version`)
- [ ] `uv` package manager installed (check: `uv --version` or install from `https://docs.astral.sh/uv/getting-started/`)
- [ ] A React codebase to translate (JSX components, ideally from Claude Artifacts)
- [ ] Git repo initialized in your project (check: `ls -la .git`)
- [ ] If using Claude CLI: `claude` command available (check: `which claude`)

---

## Step 1: Clone or Set Up Vuemorphic

**Option A: Fresh install** (if you haven't already)

```bash
# Clone the vuemorphic repository
git clone https://github.com/ByteBard97/vuemorphic.git
cd vuemorphic

# Install dependencies
uv sync
```

**Option B: Already installed** 

```bash
cd /path/to/vuemorphic
uv sync --refresh  # Make sure deps are up-to-date
```

---

## Step 2: Prepare Your React Codebase

Vuemorphic expects a directory structure like:

```
your-project/
├── src/
│   ├── components/
│   │   ├── Button.jsx
│   │   ├── Slider.jsx
│   │   └── ...
│   ├── App.jsx
│   └── ...
├── package.json
└── tsconfig.json
```

**If your project doesn't match this layout:**

1. Move your React components to `src/components/` (rename `.jsx` → `.jsx` if needed)
2. Ensure imports use relative paths (`./Button.jsx` or `@/components/Button.jsx`)
3. Create a `tsconfig.json` at the root if missing:

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "ESNext",
    "lib": ["ES2020", "DOM"],
    "jsx": "react-jsx",
    "strict": true,
    "esModuleInterop": true
  },
  "include": ["src"]
}
```

---

## Step 3: Set Up Your Output Vue Project

Vuemorphic needs an empty (or initialized) Vue 3 project to write converted components to:

```bash
# Create the target Vue directory (vuemorphic will write here)
mkdir -p target-vue/src/components

# Initialize git in the target directory
cd target-vue
git init
git config user.email "translation@example.com"
git config user.name "Vuemorphic Bot"

# Create minimal package.json + tsconfig.json for Vue
cat > package.json << 'EOF'
{
  "name": "translated-app",
  "version": "1.0.0",
  "dependencies": {
    "vue": "^3.5.0",
    "typescript": "^5.0.0"
  }
}
EOF

git add .
git commit -m "Initial setup for Vue translation"
```

---

## Step 4: Configure Vuemorphic

Edit `vuemorphic.config.json` at the vuemorphic project root:

```json
{
  "source_language": "react",
  "target_language": "vue",
  "source_repo": "/absolute/path/to/your/react/src",
  "target_repo": "/absolute/path/to/target-vue",
  "tsconfig": "phase_a_scripts/tsconfig.json",
  "package_inventory": ["vue", "typescript"],
  "architectural_decisions": {
    "state_management": "pinia",
    "component_api": "composition",
    "styling": "scoped_css"
  },
  "model_tiers": {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-6"
  },
  "max_attempts": {
    "haiku": 1,
    "sonnet": 1
  },
  "start_tier": "haiku",
  "no_escalate": true,
  "parallelism": 1,
  "review_mode": "auto"
}
```

**Key fields:**
- `source_repo`: Absolute path to React `src/` directory
- `target_repo`: Absolute path to Vue project root
- `start_tier`: Start with Haiku (fast, cheap). Upgrade to Sonnet if too many failures.
- `parallelism`: Set to 1 for testing, 5–10 for real runs
- `package_inventory`: What Vue packages your project uses (for import validation)

---

## Step 5: Run Phase A (Analysis & Extraction)

Phase A analyzes your React codebase and generates a manifest of components to translate.

```bash
cd /path/to/vuemorphic

# Run Phase A with heuristic tier assignment
uv run vuemorphic phase-a --heuristic-tiers

# You should see output like:
# ✓ Extracted 42 components
# ✓ Detected idioms: useState (12), useEffect (8), ...
# ✓ Generated Vue skeletons
# ✓ Created vuemorphic.db manifest
# ✓ Topological sort: 42 components, 0 unreachable
```

**What happened:**
- Extracted all React JSX components using ts-morph
- Analyzed React idioms (hooks, inline styles, etc.)
- Generated Vue 3 SFC skeletons as templates
- Created a SQLite database (`vuemorphic.db`) with component graph
- Sorted components by dependency order (dependencies first)

**If you see errors:**
- **"Could not find tsconfig.json"**: Make sure `tsconfig` in config points to a valid file
- **"No components found"**: Check that your React files are in `src/components/` and end in `.jsx`
- **"Module resolution failed"**: Ensure imports in your React code use standard paths (`./` or `@/`)

---

## Step 6: Review the Manifest (Optional)

```bash
# See which components are queued for translation
uv run vuemorphic manifest --db vuemorphic.db list

# Inspect a specific component
uv run vuemorphic manifest --db vuemorphic.db show Button

# You'll see:
#   Complexity: SIMPLE | MEDIUM | COMPLEX
#   Tier: haiku | sonnet | opus
#   Dependencies: [other components it imports]
#   Idioms: [detected React patterns]
```

---

## Step 7: Run Phase B (Translation)

Phase B translates components one by one, verifying each step.

```bash
# Dry-run: translate first 3 components (safe for testing)
uv run vuemorphic phase-b --max-nodes 3

# Or full run (translates all)
uv run vuemorphic phase-b
```

**As it runs, you'll see:**

```
[1/42] Translating Button...
  → Haiku attempt 1... PASS ✓
  → Committing to git

[2/42] Translating Slider...
  → Haiku attempt 1... FAIL (vue-tsc error)
  → Escalating to Sonnet...
  → Sonnet attempt 1... PASS ✓
  → Committing to git

[3/42] Translating TweakPanel...
  → Haiku attempt 1... FAIL (blocked for review)
  → Queuing for manual fix
```

**Verify status meanings:**

| Status | Meaning | Action |
|--------|---------|--------|
| ✓ PASS | Component verified and committed | Continue |
| CASCADE | Type errors in OTHER components | Requeue (dependency issue) |
| REMNANT | Found React code (className=, etc.) | Escalate or review |
| POSTFILTER | TODO markers left in output | Escalate or review |
| COMPILE | Vue SFC parse error | Escalate or review |
| TSC | TypeScript type errors | Escalate or review |
| VISUAL | Render diff from baseline | Escalate or review |

**If a node gets blocked:**
```bash
# See what blocked
uv run vuemorphic blocked --db vuemorphic.db

# Manually escalate one to Sonnet
uv run vuemorphic escalate Button --db vuemorphic.db --tier sonnet

# Continue translation (will retry Button at Sonnet)
uv run vuemorphic phase-b
```

---

## Step 8: Inspect Results

Once Phase B finishes:

```bash
# See final stats
uv run vuemorphic manifest --db vuemorphic.db stats

# Should show something like:
#   Total: 42 components
#   Converted: 39 (93%)
#   Blocked: 3 (7%)
#   Pass rate: 93%

# Look at the generated Vue files
ls -la /path/to/target-vue/src/components/

# Review git log in target
cd /path/to/target-vue
git log --oneline | head -20
```

**Expected output structure:**

```
target-vue/
└── src/components/
    ├── Button.vue       ✓ Converted
    ├── Slider.vue       ✓ Converted
    ├── TweakPanel.vue   ✗ Blocked (in BLOCKED form in DB)
    └── ...
```

---

## Step 9: Troubleshooting & Fixing Blockers

### Scenario A: React Remnant Found (className=, React import, etc.)

The model didn't fully translate to Vue. Usually fixable with retry:

```bash
# Check what failed
uv run vuemorphic blocked --db vuemorphic.db | grep -A 3 "Button"

# Escalate to Sonnet for a second attempt
uv run vuemorphic escalate Button --db vuemorphic.db --tier sonnet

# Re-run Phase B (will retry Button)
uv run vuemorphic phase-b --max-nodes 1  # Just Button
```

### Scenario B: vue-tsc Type Errors

The conversion is syntactically correct but has type mismatches. Check the error:

```bash
# See the full error
uv run vuemorphic blocked --db vuemorphic.db show Button --full-error

# If it's a missing import (e.g., Button imports Slider which hasn't been converted yet):
# → Requeue and let it retry after Slider is done
uv run vuemorphic requeue Button --db vuemorphic.db

# If it's a real type problem (e.g., prop types don't match):
# → Escalate to Sonnet or manually fix in the Vue file
```

### Scenario C: Cascade Error

Type errors are in OTHER components, not the one being translated. Usually means a dependency wasn't converted correctly:

```bash
# Identify the broken dependency
uv run vuemorphic blocked --db vuemorphic.db show Slider

# Re-run just the dependency
uv run vuemorphic escalate Slider --db vuemorphic.db --tier sonnet
uv run vuemorphic phase-b --max-nodes 1

# Then retry downstream
uv run vuemorphic requeue Button --db vuemorphic.db
uv run vuemorphic phase-b --max-nodes 1
```

### Scenario D: Still Failing After Escalation?

```bash
# Look at the component by hand
cat /path/to/target-vue/src/components/Button.vue

# Check the BLOCKED form for hints
uv run vuemorphic blocked --db vuemorphic.db show Button

# Manually edit the .vue file to fix it, then mark as done
git -C /path/to/target-vue add src/components/Button.vue
git -C /path/to/target-vue commit -m "fix(Button): manual fix after translation"

# Update the DB to mark it CONVERTED
uv run vuemorphic mark-converted Button --db vuemorphic.db
```

---

## Step 10: Final Validation

Once all components are either CONVERTED or manually fixed:

```bash
# Run vue-tsc on the whole project to ensure no cascading errors
cd /path/to/target-vue
npx vue-tsc --noEmit

# Should see: No errors!

# (Optional) Run Playwright visual diff if you have baselines
npx myopex diff --old baseline/ --new current/ --state full-app
```

---

## Tips & Tricks

### Tip 1: Start Small
Don't translate all 100 components at once. Start with:
```bash
uv run vuemorphic phase-b --max-nodes 5
```

This lets you debug configuration and see success/failure patterns before running the full harness.

### Tip 2: Inspect a Converted Component
```bash
# See what the model produced
cat /path/to/target-vue/src/components/Button.vue

# Diff vs the original React
diff -u <original-react-jsx> <generated-vue-sfc>
```

### Tip 3: Rerun Phase A if Source Changes
If you add new components to your React codebase:
```bash
# Re-extract to refresh the manifest
uv run vuemorphic phase-a --heuristic-tiers

# Phase B will automatically include new nodes
uv run vuemorphic phase-b
```

### Tip 4: Use Haiku for Batch, Sonnet for Difficult
```json
{
  "start_tier": "haiku",
  "max_attempts": {"haiku": 1, "sonnet": 2}
}
```

This tries each component once with cheap Haiku, then escalates failures to Sonnet (with 2 attempts).

### Tip 5: Parallel Mode for Large Projects
```json
{
  "parallelism": 10  // 10 workers translating in parallel
}
```

Each worker gets isolated git worktrees; results merge cleanly.

---

## Common Error Messages

| Error | Cause | Fix |
|-------|-------|-----|
| `FileNotFoundError: source_repo not found` | Config points to wrong path | Use absolute paths in config |
| `No .git directory in target_repo` | Target not initialized as git repo | Run `git init` in target directory |
| `vue-tsc: command not found` | Vue tooling not installed in target | Run `npm install` in target directory |
| `Cannot find module @/components/...` | Alias path wrong | Fix `@/` mappings in target's `tsconfig.json` |
| `Haiku failed (max attempts reached)` | Component too complex | Escalate to Sonnet manually |

---

## Success Indicators

✅ **You're on track when:**
- Phase A completes with "0 errors"
- Phase B shows >85% pass rate on first 10 components
- Blocked components have clear error messages (not "unknown")
- No "cascade" errors that requeue forever
- Vue files have no syntax errors (`vue-tsc --noEmit` passes)

⚠️ **You need to adjust if:**
- Phase A fails on >20% of components → check React source structure
- Phase B shows <70% pass rate → escalate to Sonnet
- Many "cascade" loops → a dependency wasn't converted correctly, rerun it
- `vue-tsc` still has errors after conversion → check for Vue 3.5 bugs (see README)

---

## Next Steps

Once your components are translated:

1. **Review the Vue code** for any model quirks
2. **Integrate into your Vue app** (router, state management, styling)
3. **Run visual tests** to catch rendering differences
4. **Deploy to production** (congratulations!)

For detailed architecture and research, see:
- `docs/ARCHITECTURE.md` — how the phases work
- `idiom_dictionary.md` — React→Vue translation rules
- `examples/` — real before/after component pairs

---

## Getting Help

- **Stuck on a specific component?** → Run `uv run vuemorphic blocked --db vuemorphic.db show ComponentName --full-error`
- **Understand a failure?** → See `docs/pages/failure-diagnosis.md`
- **Configure for your codebase?** → See `docs/pages/configuration.md`
- **Report a bug?** → Open an issue on GitHub with your config + Phase A output + a minimal example

Good luck! 🚀
