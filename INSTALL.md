# 📦 Installation Guide — Test Case Agent (for a new user / new machine)

This guide installs **Agent 2** (`feature-testcase-agent`) on any new system.
Follow the steps **in order**. Every step tells you exactly what to type and what you should see.

---

## What you are installing (in plain English)

| Thing | What it does |
|---|---|
| **Skill folder** | Teaches Cursor "when the user asks for test cases, follow these rules" |
| **Template folder** | Contains blank files + a script that creates a new feature workspace |
| **Validator** | A script that automatically checks your test-case CSV for mistakes |

> ⚠️ This installer **only creates a new folder**. It never modifies or deletes
> any skill you already have.

---

## Step 0 — Check prerequisites

Open a terminal and run these one by one:

```bash
# 1. Do you have the template folder?
ls ~/testcase-agent-template
```
✅ Expected: you see files like `bootstrap.sh`, `install.sh`, `SKILL.md`, `README.md`

If you do NOT see it, copy it to this machine first (see "Getting the folder onto a new machine" below).

```bash
# 2. Do you have Python? (needed by the validator)
python3 --version
```
✅ Expected: something like `Python 3.11.x`

❌ If it says `command not found`:
```bash
# Debian/Ubuntu
sudo apt update && sudo apt install -y python3

# macOS
brew install python3

# Any Linux with nix (alternative)
nix-shell -p python312 --run 'python3 --version'
```

```bash
# 3. Do you have Cursor installed?
```
Just confirm the Cursor app is installed. You'll restart it in Step 3.

---

## Step 1 — Run the installer

```bash
~/testcase-agent-template/install.sh
```

✅ Expected output (approximately):
```
== Agent 2 installer ==
Skill installed: /home/<you>/.cursor/skills/feature-testcase-agent
Validator present and runnable.
== Installed agents ==
  - feature-testcase-agent
  - ieee829-istqb-testcases

== Next steps ==
1. Restart Cursor ...
```

**What just happened:**
- ✅ Created `~/.cursor/skills/feature-testcase-agent/` (the skill)
- ✅ Copied the validator script inside it
- ✅ Listed all agents currently installed

---

## Step 2 — Verify the installation

```bash
ls ~/.cursor/skills/feature-testcase-agent/
```
✅ Expected: `SKILL.md` and a `scripts/` folder

```bash
ls ~/.cursor/skills/
```
✅ Expected: your new folder plus any skills you had before (both listed)

---

## Step 3 — Restart Cursor

Close Cursor completely and open it again.
This forces Cursor to load the new skill.

**How to confirm it's loaded:** in Cursor chat, type:
> Create test cases for a feature using AGENTS.md

If the agent responds asking which feature workspace / tells you it needs a
`domain-spec.md` → ✅ it's working.

---

## Step 4 — Create your first feature workspace

```bash
~/testcase-agent-template/bootstrap.sh <slug> <TASK_ID> "<Feature Name>"
```

Real example:
```bash
~/testcase-agent-template/bootstrap.sh checkout CHK "Checkout"
```

✅ Expected:
```
Created feature workspace: /home/<you>/checkout-tests
Next steps:
  1. Paste the raw user story into  .../story.md
  ...
```

This creates a folder like this:
```
checkout-tests/
  AGENTS.md         ← rules (already filled in)
  story.md          ← paste the user story here (you do this)
  domain-spec.md    ← write the clean requirements here (you do this)
  checkout_TestCases_IEEE829.csv   ← empty for now (AI fills it)
  SKILL.md
  scripts/validate_csv.py
```

---

## Step 5 — Do your first test-case generation

1. Open `story.md` → paste the full user story text → save
2. Open `domain-spec.md` → write the clean rules + acceptance criteria (AC-01, AC-02...)
   → **check**: does it cover everything the story asked? (human checkpoint)
3. In Cursor chat, from inside that workspace folder:
   > Generate test cases from domain-spec using AGENTS.md
4. The AI writes the CSV, runs the validator until it says `OK`, and reports:
   - which test IDs were added
   - counts (Positive/Negative/Edge, Priority, Test Level)
   - **Open Questions** (anything marked `TBD`, including ACs marked
     `Incomplete — missing/non-comparable expected criteria`)
5. **You review** the CSV in Excel/Google Sheets and approve.

> 💡 Expected-result rule: every expected outcome must be **comparable** with the
> actual result. If the story says only "looks good" / "user friendly" / "subject
> to agreed behavior", the agent marks the AC `Incomplete — …` instead of
> inventing an outcome.

---

# 🔄 Repeat for every new user story

```bash
~/testcase-agent-template/bootstrap.sh <new-slug> <NEW_TASK_ID> "<New Feature Name>"
```
Then repeat Step 5. Nothing else to install.

---

# 🚚 Getting the folder onto a new machine

Pick ONE method:

```bash
# Method A — copy over the network (run on THIS machine)
scp -r ~/testcase-agent-template <user>@<new-machine>:~/

# Method B — via git (best for teams)
#   push this folder to a repo, then on the new machine:
git clone <repo-url> ~/testcase-agent-template

# Method C — zip and transfer manually
zip -r template.zip ~/testcase-agent-template
#   copy template.zip to the new machine, then:
unzip template.zip -d ~/
```

Then go back to **Step 1**.

---

# 🆘 Troubleshooting

| Problem | Fix |
|---|---|
| `install.sh: command not found` | Run with full path: `bash ~/testcase-agent-template/install.sh` |
| `Permission denied` on `.sh` files | `chmod +x ~/testcase-agent-template/*.sh` |
| `python3: command not found` | Install Python (Step 0) or use `nix-shell -p python312 --run 'python3 ...'` |
| Skill doesn't trigger in Cursor | Fully quit Cursor (not just close the tab) and restart; check `SKILL.md` exists in the skill folder |
| `destination exists and is not empty` | Choose a different `<slug>` or delete the old workspace folder first |
| Validator says `Header mismatch` | Your CSV header must match exactly the 15 columns in `csv-header.csv` — copy that file over your header row |
| Validator says `CSV has no data rows` | Normal for a brand-new workspace — happens until the AI writes the first test case |
| Two skills with similar names | Expected: `ieee829-istqb-testcases` (accessories project) + `feature-testcase-agent` (everything else) |

---

# ✅ Installation checklist (copy/paste and tick off)

```
[ ] 1. Template folder exists:  ls ~/testcase-agent-template
[ ] 2. Python works:            python3 --version
[ ] 3. Installer ran:           ~/testcase-agent-template/install.sh
[ ] 4. Skill installed:         ls ~/.cursor/skills/feature-testcase-agent/
[ ] 5. Cursor restarted
[ ] 6. First workspace:         ~/testcase-agent-template/bootstrap.sh demo DEMO "Demo Feature"
[ ] 7. Story pasted into        <workspace>/story.md
[ ] 8. Spec written in          <workspace>/domain-spec.md  (+ gap check)
[ ] 9. Generation prompt run in Cursor chat
[ ] 10. Validator says OK + you reviewed the CSV
```

**All boxes ticked = installation successful. 🎉**
