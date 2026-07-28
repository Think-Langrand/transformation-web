# Transformation site

The website for Langrand's Transformation practice
(<https://transformation.thinklangrand.com>).

This is a **plain static website** — hand-written HTML, CSS, and JavaScript with
no build step. That means editing it is refreshingly simple: change a file, open
it in your browser, and you see the result. No servers to run, nothing to compile.

This guide is written for **non-developers** who will edit the site with the help
of **Claude Code**. You don't need to know how to code — you'll mostly *ask Claude*
to make changes. But it helps to understand the safe, standard rhythm for getting
changes from GitHub, previewing them, and sending them back. That rhythm is below.

> **The golden rule:** you can ask Claude to do every step here for you. Instead of
> memorizing commands, you can literally say *"pull the latest changes and start a
> new branch called fix-adam-bio"* or *"commit this and open a pull request."*
> The commands are included so you know what's happening under the hood.

---

## One-time setup

You only do this once per computer.

1. **Install Git** (the tool that syncs with GitHub).
   - Mac: open the Terminal app and run `git --version`. If it's not installed,
     macOS will offer to install it — accept.
2. **Install [Claude Code](https://claude.com/claude-code)** and sign in.
3. **Get access** to the GitHub repository
   `Think-Langrand/transformation-web` (ask whoever manages the team's GitHub).
4. **Download the site** to your computer ("clone" it):
   ```bash
   git clone git@github.com:Think-Langrand/transformation-web.git
   cd transformation-web
   ```
   From now on, "the project folder" means this `transformation-web` folder.
5. **Open the project in Claude Code** by running `claude` from inside that folder
   (or opening the folder in your editor and starting Claude Code there).

---

## The everyday editing loop

Every round of edits follows the same five steps. Do them in order.

### 1. Get the latest version

Before you change anything, pull down everyone else's recent changes so you start
from the current state of the site.

```bash
git checkout main
git pull
```

*Or just ask Claude:* **"Switch to main and pull the latest."**

### 2. Start a new branch

A **branch** is your own private copy where you make changes without touching the
live version. **Always work on a branch — never edit directly on `main`.**

Give it a short name describing the work, using dashes:

```bash
git checkout -b fix-adam-bio
```

*Or ask Claude:* **"Start a new branch called fix-adam-bio."**

Good branch names: `fix-adam-bio`, `update-homepage-headline`, `add-new-case-study`.

### 3. Make your changes and preview them

Tell Claude what you want in plain language — for example:
*"On Adam's bio page, add a new article titled X that links to Y."*

**To preview,** you have two easy options:

- **Simplest:** double-click the `.html` file in Finder to open it in your browser.
  (Most pages work fine this way. A few effects that load shared files may look
  slightly off — if so, use the local server below.)
- **Most accurate:** run a tiny local web server so the page behaves exactly like
  the real site. Ask Claude **"open the site in my browser"**, or run:
  ```bash
  python3 -m http.server 8765
  ```
  then visit <http://localhost:8765/adam-cowart.html> (swap in whatever page you're
  editing). Press `Ctrl+C` in the terminal to stop the server when done.

Keep editing and refreshing the browser until it looks right.

### 4. Save your changes to a commit

A **commit** is a labeled snapshot of your changes. Save one when a chunk of work
is done:

```bash
git add -A
git commit -m "Add new article to Adam's bio page"
```

*Or ask Claude:* **"Commit these changes with a message describing what I did."**
Claude will write a clear message for you.

You can make several commits as you go — think of each as a checkpoint.

### 5. Send it back to GitHub and open a Pull Request

A **Pull Request (PR)** is how you propose your changes for review before they
become part of the main site.

```bash
git push -u origin fix-adam-bio
```

Then open a PR — easiest is to ask Claude: **"Open a pull request for this branch."**
(Under the hood Claude uses the `gh` GitHub tool. You can also go to the repo on
GitHub.com and click the **"Compare & pull request"** button that appears.)

Someone reviews the PR, and once approved it gets **merged into `main`** — that's
the official version of the site.

---

## Quick reference

| I want to… | Ask Claude… | Command |
|---|---|---|
| Get the latest | "Switch to main and pull latest" | `git checkout main && git pull` |
| Start new work | "Start a branch called NAME" | `git checkout -b NAME` |
| See my page | "Open the site in my browser" | `python3 -m http.server 8765` |
| Save a checkpoint | "Commit my changes" | `git add -A && git commit -m "…"` |
| Send to GitHub | "Push and open a PR" | `git push -u origin NAME` then open PR |
| See what I changed | "What have I changed?" | `git status` and `git diff` |
| Undo uncommitted edits | "Throw away my uncommitted changes" | `git checkout -- .` |

---

## Good habits & guardrails

- **One topic per branch.** Keep "fix Adam's bio" separate from "update the
  homepage." Smaller PRs are easier to review and safer to undo.
- **Never commit directly to `main`.** Always branch. `main` is the live source of
  truth.
- **Preview before you push.** Look at the page in your browser first.
- **When in doubt, ask Claude** — "is this safe?", "what did I just change?",
  "how do I undo this?" It can explain and fix things for you.
- **Don't hand-edit the `driver-*.html` pages.** Those change-driver pages are
  generated from `drivers.json` (see `CLAUDE.md`). Ask Claude before touching them.

---

## Publishing / going live

Merging a PR into `main` is the point at which a change is considered "final." How
the live site at <https://transformation.thinklangrand.com> actually gets updated
from `main` is handled **outside this repository** — check with whoever set up the
hosting for the exact trigger (it may be automatic on merge, or a manual publish
step). If you're unsure whether your merged change is live yet, ask them.

---

## For a technical deep-dive

See [`CLAUDE.md`](CLAUDE.md) — it documents the project structure, the shared files,
the page families, and the tricky moving parts (the scroll animations, tracking,
and the driver-page generator). Claude Code reads that file automatically, so it
already knows the layout when you ask it for help.
