---
name: personal-project-development
description: Create and maintain a personal project's requirements, architecture, stepwise implementation plans, tests, acceptance records, release notes, operations docs, and optional AI context. Use when a user asks to start a project, plan or execute a feature, organize development workflow, audit project documentation, or prepare a release; do not use for ordinary coding tasks that do not need project-process guidance.
---

# Personal Project Development

Use this skill to turn an individual project's development work into a traceable, reversible workflow. The project remains the source of truth; this skill supplies the process and reusable documents.

## First-use onboarding

If the user is new to the skill, asks what the folders mean, or requests an initial setup:

1. Start with the package README, directory map, and daily-use quick reference.
2. Explain the folder mapping and common prompt patterns in the user's language before asking them to choose a template.
3. Clarify that `plans` is the document type, while `active` and `archive` are lifecycle states.
4. Show the smallest next step and avoid changing project files during orientation unless the user asks for initialization.

Keep tool-facing directory names stable and readable documentation localized in README files. Prefer `docs/plans/active` and `docs/plans/archive` for project change plans.

If the project will be developed with AI over multiple sessions, ask whether an optional `memory-bank/` context layer is useful. Read the memory-bank guide in `assets/templates/` before creating it. `docs/` and `records/` remain the formal source of truth; `memory-bank/` stores summaries, the current plan, progress indexes, and links. Do not create independent copies of the same facts.

## Personal-project scope

- Do not introduce team-management fields such as project owner, collaboration roles, or staffing assignments.
- Keep decisions, tests, acceptance evidence, rollback notes, and document updates explicit.
- Preserve the user's existing changes and project conventions. Do not overwrite an existing document without checking it first.
- Do not perform production writes, destructive data operations, deployments, releases, or version changes without explicit authorization for that action.

## Select the operating mode

1. **Initialize a project**: inspect the project root, read the asset README and initialization checklist, then create only the documents the project needs.
2. **Plan or implement a feature/fix**: read the change-plan template; also read the requirements, architecture, contract, acceptance, or operations template when the change touches that area.
3. **Make a technical decision**: read the ADR template and record alternatives, rationale, impact, and revisit conditions.
4. **Review project documentation**: read the SSOT/document-management template and check for duplicated, stale, missing, or conflicting sources of truth.
5. **Prepare acceptance or release**: read the acceptance/release template, plus the operations and progress/changelog templates when relevant.
6. **Initialize or review AI context**: read the memory-bank guide and inspect `memory-bank/` only when the user requests it or the project clearly uses an AI context layer.
7. **Create or execute an implementation plan**: read the implementation-plan template. Keep the plan code-free and give every step a verification method, completion condition, and stop condition.

Read only the assets relevant to the current mode. The complete reusable templates are in `assets/templates/`; do not load every template by default.

## Context preflight

Before changing code, select the smallest context set that is sufficient for the risk:

- low-risk documentation or local edits: project rules and directly related documents;
- ordinary feature work: requirements, architecture, current plan, progress, and the relevant change plan;
- architecture, database, public contract, production-data, release, or irreversible work: the complete relevant memory-bank and formal documents, including rollback and acceptance records.

If no `memory-bank/` exists, use the corresponding `docs/` and `records/` documents. Do not claim that a missing context document was read. If the plan or acceptance criteria are ambiguous, list the blocking questions and pause before implementation.

Use the following document hierarchy when both plans exist:

- `CHG-*.md` is the formal change plan. It owns scope, impact, authorization, risk, acceptance, and rollback.
- `implementation-plan.md` is an execution breakdown for already approved CHG batches. It must reference its CHG and batch and must not bypass approval.
- `records/progress.md` owns the project-level progress summary. Any memory-bank progress file is only a synchronized AI summary.

## Standard workflow

Follow the smallest workflow that fits the risk:

```text
baseline -> goals/non-goals -> impact map -> plan/decision
-> clarification gate -> explicit authorization -> one step or batch
-> step verification -> user confirmation when required
-> progress/architecture sync -> full verification -> acceptance
-> stable checkpoint
```

For low-risk documentation or local code changes, omit unnecessary gates. For data, public API, security, shared infrastructure, or release changes, retain the full chain.

## Step gate for AI-assisted implementation

When an implementation plan is in use:

1. Execute only the current step or explicitly approved batch.
2. Do not begin the next step when the current verification failed, was blocked, or has not been confirmed where user confirmation is required.
3. Report `passed`, `failed`, `skipped`, and `environment-failed` separately.
4. After a completed step, update the project progress record. Update architecture, contracts, operations, or acceptance documents when their content changed.
5. Create a commit or other recoverable stable checkpoint after a meaningful step when the project uses version control. If no checkpoint is created, state why.

The user may ask for a larger batch, but the skill should still keep boundaries, verification, and stop conditions explicit. A fresh chat or context reset is optional: recommend it when the context is stale or confused, not after every step.

Use an explicit execution mode when an implementation plan is present:

- step-confirmation: pause after each step and wait for confirmation;
- batch-execution: execute multiple pre-approved low-risk steps in one batch, then verify and pause.

L3/L4 work, external writes, production data, releases, and irreversible operations default to step-confirmation. Low-risk L1/L2 work may use batch-execution when the scope and checks are already approved.

Tool-specific commands such as `/init`, `/clear`, `/new`, Ask, or Plan are not universal requirements. Use the equivalent capability offered by the current client.

## Required quality of a change plan

A meaningful change plan should contain:

- background and evidence;
- goals and non-goals;
- current implementation and affected consumers;
- design and boundary/error semantics;
- implementation batches;
- targeted and full regression plan;
- acceptance criteria written as precondition + action + expected result + evidence;
- risk, backup, and rollback;
- documents that must be synchronized;
- actual results, deviations, commit/tag, and remaining work after implementation.

## Single sources of truth

- requirements: project goals, scope, and business rules;
- architecture: current modules, data flow, and system boundaries;
- ADR: why an important decision was made;
- contracts: API, data, event, and UI agreements;
- progress: current state and milestone evidence;
- changelog: user-facing version history;
- acceptance: what counts as complete;
- operations: how to run, observe, troubleshoot, and recover.
- memory-bank: optional AI context; it contains summaries, the current implementation plan, progress indexes, and links. Formal requirements, architecture, contracts, acceptance, operations, and progress remain in `docs/` and `records/`.

When behavior changes, update the owning source of truth and link to it elsewhere instead of copying long descriptions into multiple documents.

## Verification and reporting

Separate `passed`, `failed`, `skipped`, and environment failures. Never report a feature as complete solely because code was edited. If verification is blocked, state the exact blocker, the evidence already collected, and the smallest next action.

When creating or editing project artifacts, use the normal file-editing workflow and keep generated evidence inside the project or its explicitly requested output directory. Do not modify unrelated projects or external workspaces.
