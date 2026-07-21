# Delivery Graph

A portable, guardrailed software-delivery pipeline built with LangGraph, Amazon
Bedrock, GitHub, optional Playwright RPA, and AWS Step Functions/ECS.

## Safety model

The graph requires acceptance criteria, enforces token/file budgets, defaults
to dry-run, and requires human approval. It stops when work is missing or
validation fails. Planner output is schema-validated before it reaches the
policy gate: unknown fields, negative token estimates, blank plans, and paths
that escape the repository are rejected. Failure audit events include only the
exception type so provider responses and secrets cannot leak into logs.

## Resume on another PC

1. Copy this entire folder from the USB drive to an SSD/HDD.
2. Install Python 3.11+, Git, GitHub CLI, and optionally AWS CLI.
3. Run `powershell -ExecutionPolicy Bypass -File .\bootstrap.ps1`.
4. Copy `.env.example` to `.env` and fill in non-secret configuration.
5. Authenticate with `gh auth login` and your normal AWS credential provider.

Secrets are excluded. Git history, tests, infrastructure, and source travel
with the folder.

Some USB filesystems do not record file ownership. If Git reports `dubious
ownership` while working directly on the USB, run commands with the exact
current path, for example:

```powershell
git -c safe.directory="$PWD" status
```

Do not add a broad wildcard safe-directory exception. After copying the folder
to a normal SSD/HDD filesystem, Git should use the destination's ownership.

## Architecture

`backlog -> LangGraph plan -> policy/approval gate -> implementation -> tests -> PR`

Step Functions runs the worker on ECS/Fargate with retries. Bedrock uses the
Converse API. Playwright is optional for systems without an API.

## Local validation

```powershell
python -m pip install -e ".[dev]"
ruff check .
pytest
```

## Local policy check

The installed package exposes a deterministic policy checker. It does not call
AWS, GitHub, a model, or an RPA adapter, so a plan can be inspected before any
external side effect is possible.

```powershell
delivery-graph check `
  --objective "Add a tested CLI" `
  --criterion "tests pass" `
  --planned-file "src/delivery_graph/cli.py" `
  --estimated-tokens 500 `
  --approved
```

The command prints JSON and exits with code `0` when the plan is allowed. It
exits with code `1` and lists every policy violation when approval, acceptance
criteria, or configured budgets are missing.
