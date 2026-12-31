"""
The org gate: an assessment never reads a production org (salesforce-delivery G6).

    python -m collect gate --alias <alias> --snapshot <snapshot folder>

Runs the read-only Organization query once and writes <snapshot>/_org_gate.json with what it
found and the decision. `python -m collect area` refuses to collect into a snapshot without an
allowed gate for the same alias, so the check cannot be skipped.

Allowed: a sandbox (IsSandbox), a Developer Edition, or a trial or scratch org (TrialExpirationDate
set). Everything else is treated as production and refused.
"""
import json
import shlex
from pathlib import Path

from .plan import ALIAS, PlanError
from .runner import CollectError, REPO, _load_guard, run_sf, utc_now

GATE_FILE = "_org_gate.json"
QUERY = ["sf", "data", "query", "--file", "queries/objects-config/organization.soql"]


def decide(org):
    """(allowed, reason) for one Organization record."""
    kind = org.get("OrganizationType") or "unknown"
    if org.get("IsSandbox") is True:
        return True, "sandbox"
    if kind == "Developer Edition":
        return True, "Developer Edition"
    if org.get("TrialExpirationDate"):
        return True, "trial or scratch org"
    return False, (f"{kind}, not a sandbox: treated as production. The assessment never reads production; "
                   "assess a sandbox of the client instead.")


def gate(alias, snapshot, run=None, repo=REPO):
    if not ALIAS.match(alias or ""):
        raise PlanError(f"invalid org alias '{alias}'")
    run = run or run_sf
    snapshot = Path(snapshot)
    if (snapshot / GATE_FILE).exists():
        raise CollectError(f"{snapshot} already has an org gate. Never reuse a snapshot: start a new one.")
    args = QUERY + ["--target-org", alias, "--json"]
    reason = _load_guard().check_command(shlex.join(args))
    if reason:
        raise CollectError(f"refused by the read-only guardrail: {reason}")
    code, out, err = run(args, repo)
    try:
        data = json.loads(out.decode("utf-8"))
        org = data["result"]["records"][0]
    except (ValueError, KeyError, IndexError, TypeError):
        lines = [l for l in err.decode("utf-8", errors="replace").splitlines() if l.strip()]
        raise CollectError("could not read the Organization record: "
                           + (lines[-1].strip() if lines else f"sf exited with code {code}"))
    allowed, why = decide(org)
    record = {
        "alias": alias, "checked_at": utc_now(), "allowed": allowed, "reason": why,
        "org": {k: org.get(k) for k in ("Id", "Name", "OrganizationType", "IsSandbox", "TrialExpirationDate",
                                         "InstanceName")},
    }
    snapshot.mkdir(parents=True, exist_ok=True)
    (snapshot / GATE_FILE).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def require(alias, snapshot):
    """Raise unless <snapshot>/_org_gate.json allowed this alias."""
    path = Path(snapshot) / GATE_FILE
    if not path.exists():
        raise CollectError(f"no org gate in {snapshot}. Run `python -m collect gate --alias {alias} "
                           f"--snapshot {Path(snapshot).as_posix()}` first (production is never read).")
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("alias") != alias:
        raise CollectError(f"the org gate of {snapshot} is for '{record.get('alias')}', not '{alias}'.")
    if not record.get("allowed"):
        raise CollectError(f"the org gate refused '{alias}': {record.get('reason')}")
