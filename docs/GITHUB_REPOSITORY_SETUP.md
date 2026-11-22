# PROJECT Q-VERITAS — GITHUB REPOSITORY SETUP & ENGINEERING PROTOCOL

**Document Version:** 1.0.0  
**Security Classification:** Restricted / Internal Scientific Engineering  
**Target Audience:** Core Research, ML, Quantum, and Fullstack Contributors  

---

## 1. Overview & Setup Prerequisites

Project Q-Veritas is structured as a private, research-grade hybrid classical-quantum media forensics monorepo. This document establishes the official repository provisioning protocol, branching model, pull request gating, and secrets management rules.

---

## 2. Private Repository Provisioning

### 2.1 Creation Steps on GitHub
1. Create a new repository under the designated organization or account:
   - **Repository Name:** `q-veritas` (or `project-q-veritas`)
   - **Visibility:** **Private** (Strict requirement — never public without formal review).
   - **Initialize with README:** No (local repository will be linked).
   - **Default Branch:** `main`.

2. Link Local Repository to Remote:
   ```bash
   git init
   git branch -M main
   git remote add origin git@github.com:<organization>/q-veritas.git
   ```

3. Configure Local Committer Identity:
   ```bash
   git config user.name "Your Name"
   git config user.email "your.email@organization.org"
   git config core.autocrlf false
   ```

---

## 3. Branching Strategy

The repository adheres to a strict Git-Flow based branch governance model:

```
main (Production / Tagged Releases / Formal Verifications)
  │
  └── develop (Integration & Research Consolidation)
        │
        ├── feature/phase-2-dataset-ingestion
        ├── feature/phase-3-enhanced-vit
        ├── feature/phase-5-variational-training
        └── fix/api-concurrency-timeout
```

### 3.1 Branch Roles & Protection Rules
| Branch | Role | Protection Rules |
| :--- | :--- | :--- |
| `main` | Production-ready, peer-reviewed releases. | Require pull request reviews (minimum 1 approval), require status checks to pass (`Backend CI`, `Frontend CI`, `Security Checks`), enforce linear history, disallow force-pushes, disallow deletions. |
| `develop` | Active integration branch for complete phases. | Require status checks to pass, disallow direct commits by non-admins. |
| `feature/*` | Individual phase implementation or module development. | Branched from `develop`, merged back via PR with squash-and-merge. |
| `fix/*` | Critical bug fixes or audit remediation. | Branched from `develop` (or `hotfix/*` from `main`). |

---

## 4. Commit Message Conventions

All commits must follow the **Conventional Commits** specification:

```
<type>(<scope>): <short description in present tense>

[optional body explaining motivation, scientific justification, or mathematical derivation]

[optional footer: Resolves: #issue, Verified-By: test_suite]
```

### Types:
- `feat`: A new feature (e.g. `feat(quantum): implement 2-layer StronglyEntanglingLayers ansatz`).
- `fix`: A bug fix (e.g. `fix(api): correct constant-time comparison for empty keys`).
- `docs`: Documentation only changes (e.g. `docs(math): clarify single-variable sensitivity calculus`).
- `test`: Adding or correcting tests (e.g. `test(vision): add deterministic projection reload test`).
- `refactor`: A code change that neither fixes a bug nor adds a feature.
- `perf`: A code change that improves performance.
- `chore`: Maintenance tasks, dependencies, CI updates.

---

## 5. Pull Request (PR) Checklist & Quality Gates

Every Pull Request must satisfy the following checklist before merge approval:

- [ ] **Architecture & Design:** Aligned with `structure.md`, `design.md`, and `security.md`.
- [ ] **No Secret Exposure:** Zero real API keys, tokens, credentials, or private file paths in diffs.
- [ ] **Automated Tests:** All unit, integration, and security tests pass locally (`pytest tests/`).
- [ ] **Frontend Production Build:** `npm run build` succeeds with zero TypeScript or ESLint errors.
- [ ] **Scientific Integrity:** No fabricated benchmark claims; empirical disclaimers present for exploratory features.
- [ ] **Temporary Files & Artifacts:** Zero `.pt`, `.pyc`, `.log`, `.pid`, or temporary media files included in commit.
- [ ] **Documentation Updated:** Corresponding specification or tracking document updated in `docs/`.

---

## 6. Secrets Management Rules

1. **Zero Hardcoded Secrets:**
   - No API keys, passwords, bearer tokens, or cloud credentials may ever be committed.
   - All components must load configuration from environment variables via Pydantic (`backend/core/config.py`) or server-side Next.js environment (`frontend/.env.local`).

2. **Backend-For-Frontend (BFF) Boundary:**
   - The browser client MUST NEVER receive privileged backend API keys.
   - Client components interact strictly with `/api/analyze`.
   - Never use the `NEXT_PUBLIC_` prefix for secrets.

3. **Gitleaks CI Pre-Commit & Action Enforcement:**
   - Secret scanning is executed automatically on all PRs via `.github/workflows/security-checks.yml`.
   - Any commit detected with an active secret will be rejected by CI.
