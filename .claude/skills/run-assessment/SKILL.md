---
name: run-assessment
description: Runs an Org Assessment end to end for an approved requirements file and an org alias. Use when the consultant asks to assess an org.
disable-model-invocation: true
arguments: [requirements, alias]
argument-hint: <requirements-file> <org-alias>
---

# Run an Org Assessment

Requirements file: `$requirements` · Org alias: `$alias`

1. **Check the inputs.**
   - The requirements file exists and has `status: approved`. If not, stop: the consultant
     approves first (guardrail 3).
   - The alias is given explicitly. Never guess it, never use a default org.
2. **Choose the snapshot folder** (a new one, never reused):
   - **Client mode** — the requirements file is `<client>/requisitos/requirements.yaml` of a
     salesforce-delivery client folder (it has an `autorizacao.md`): the snapshot is
     `<client>/avaliacao/snapshots/<alias>/<YYYY-MM-DD_HHMM>/`, and the results go to
     `<client>/avaliacao/reports/<alias>/<YYYY-MM-DD_HHMM>/results.json` (pass `--out` in step 5).
     Never read `entrada/`, `privado/` or `entrega/` (the hook blocks them).
   - Otherwise: `snapshots/<alias>/<YYYY-MM-DD_HHMM>/` in this repository.
3. **Gate the org (never production).** Run
   `python -m collect gate --alias $alias --snapshot <snapshot>`. It prints the org name, Id, type
   and whether it is a sandbox, and refuses production (guardrail 6). If it refuses, stop and tell
   the consultant to assess a sandbox. If it allows, show the consultant what it printed and wait
   for a yes before collecting. Never use `sf org display`: it prints the access token (the hook
   blocks it).
4. **Collect in parallel.** Start these five subagents at the same time, each with the alias and
   the snapshot folder:
   `collector-licenses-users`, `collector-permissions`, `collector-objects-config`,
   `collector-automations`, `collector-limits`.
   Give `collector-objects-config` the list of objects the approved checks mention (every object in
   `objects_exist` and `object_access` rules); it also describes every custom object
   (`--describe-custom`). Each subagent runs `python -m collect area ...` once.
5. **Check the snapshot.** Every area has a `_manifest.json`. List any errors for the
   consultant before going on.
6. **Analyse.** Run the deterministic checks:
   `python -m checks run $requirements <snapshot>` (in client mode add `--out <client>/avaliacao/reports/<alias>/<timestamp>/results.json`).
   It writes `reports/<alias>/<timestamp>/results.json`. Show the consultant the summary it prints.
   Checks marked `needs_judgement` are for the consultant; you may add your reading of the
   evidence, clearly labelled as judgement.
7. **Report.** Step 6 already wrote, next to `results.json`: `client-summary.md` and `.html`,
   `consultant-detail.md` and `.html`, and `gaps.json`. If the consultant wants PDFs, run
   `python -m checks report <results.json> --pdf`. Show the consultant the client summary and list the
   gaps. Do not rewrite or "improve" the reports: they are built by code on purpose.

8. **Org documentation.** Run `python -m orgdoc build <snapshot>` (add `--pdf` for a PDF; in client mode
   add `--out <client>/avaliacao/reports/<alias>/<timestamp>`). It writes
   `org-documentation.md` and `.html` next to the reports. Tell the consultant where they are.

Never skip steps 1 and 3. Never run a check on the live org: only on the snapshot.
