"""Shared assertions for validator tests."""
from abi_evals.validators import rule_verdict
from fixtures.synthetic import get


def verdict(check, cid):
    return rule_verdict(check(get(cid)))


def failures(check, cid):
    return [f for f in check(get(cid)) if f["verdict"] == "incumple"]
