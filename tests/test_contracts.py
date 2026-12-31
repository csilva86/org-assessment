"""Org Assessment as an engine of salesforce-delivery: its input and output contracts."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from checks.report import gaps
from checks.requirements import load
from checks.runner import run

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
SCHEMA = json.loads((ROOT / "contracts" / "gaps.schema.json").read_text(encoding="utf-8"))


def errors(data):
    return [e.message for e in Draft202012Validator(SCHEMA).iter_errors(data)]


def test_reads_the_requirements_file_salesforce_delivery_writes():
    """The product's requirements.yaml (rules with an `origin` field, ids BR-01.1) loads as approved."""
    req = load(FIXTURES / "delivery-requirements.yaml")
    assert req["project"] == "exemplo-biblioteca"
    assert [c["id"] for r in req["rules"] for c in r["checks"]] == ["BR-01.1", "BR-01.2", "BR-02.1"]


def test_gaps_json_follows_the_product_contract():
    report = run(FIXTURES / "delivery-requirements.yaml", FIXTURES / "snapshot-basic")
    out = gaps(report)
    assert errors(out) == []
    assert out["gaps"], "the fixture org misses something the example asks for"
    rules = {r["id"] for r in load(FIXTURES / "delivery-requirements.yaml")["rules"]}
    assert {g["business_rule_id"] for g in out["gaps"]} <= rules, "every gap points back to a rule"


def test_gaps_json_of_the_original_fixture_follows_it_too():
    assert errors(gaps(run(FIXTURES / "requirements-approved.yaml", FIXTURES / "snapshot-basic"))) == []
