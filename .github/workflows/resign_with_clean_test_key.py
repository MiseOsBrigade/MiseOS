def apply_mutation(vault_path: Path, mutator: str):
    if mutator != "mismatch_cross_gate_dependency":
        return

    d1_path = vault_path / "d1-evidence" / "d1_manifest.json"
    d2_path = vault_path / "d2-evidence" / "d2_manifest.json"

    actual_d1_digest = hashlib.sha256(d1_path.read_bytes()).hexdigest()

    fake_d1_digest = hashlib.sha256(
        b"synthetic-but-valid-wrong-d1-reference"
    ).hexdigest()

    assert fake_d1_digest != actual_d1_digest

    d2 = json.loads(d2_path.read_text())

    # Mutate ONLY the cross-gate reference.
    d2["payload"]["dependencies"]["d1_schema_digest"] = fake_d1_digest

    # Recompute any D2 manifest digest fields that are legitimately
    # internal to the D2 artifact, but preserve the trusted signing key.
    #
    # The important property is:
    #   D2 signature remains cryptographically valid.
    #
    # Do NOT generate a new unrelated key here.
    resign_with_clean_test_key(d2)

    d2_path.write_text(
        json.dumps(d2, indent=2),
        encoding="utf-8",
    )

    mutated = json.loads(d2_path.read_text())

    assert (
        mutated["payload"]["dependencies"]["d1_schema_digest"]
        == fake_d1_digest
    )
    assert fake_d1_digest != actual_d1_digest
