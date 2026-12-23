import pytest

from notion_client.webhooks import sign_webhook_payload, verify_webhook_signature


def test_sign_webhook_payload():
    body = '{"verification_token":"abc"}'
    token = "secret"
    signature = sign_webhook_payload(body, token)
    assert signature.startswith("sha256=")
    assert len(signature) == len("sha256=") + 64

    assert sign_webhook_payload(body.encode("utf-8"), token) == signature


def test_verify_webhook_signature():
    body = '{"verification_token":"abc"}'
    token = "secret"
    signature = sign_webhook_payload(body, token)

    assert verify_webhook_signature(body, signature, token)
    assert verify_webhook_signature(body.encode("utf-8"), signature, token)

    assert not verify_webhook_signature(body, signature, "wrong-token")
    assert not verify_webhook_signature("tampered" + body, signature, token)
    assert not verify_webhook_signature(body, None, token)
    assert not verify_webhook_signature(body, "missing-prefix", token)
    assert not verify_webhook_signature(body, "sha256=not-hex", token)


def test_verify_webhook_signature_accepts_uppercase_hex():
    body = '{"id":"evt_1"}'
    digest = sign_webhook_payload(body, "secret")[len("sha256=") :]

    assert verify_webhook_signature(body, f"sha256={digest.upper()}", "secret")


@pytest.mark.parametrize(
    "signature",
    [
        "sha256=",
        "sha256=abcdef",
        "sha256=" + "g" * 64,
        "sha256=" + "é" * 64,
        "sha256=" + "１" * 64,
    ],
    ids=["empty", "too short", "not hex", "non-ASCII", "non-ASCII digits"],
)
def test_verify_webhook_signature_rejects_malformed_signature(signature):
    assert verify_webhook_signature('{"id":"evt_1"}', signature, "secret") is False


def test_verify_webhook_signature_rejects_extra_characters():
    body = '{"id":"evt_1"}'
    signature = sign_webhook_payload(body, "secret")

    assert verify_webhook_signature(body, f"{signature}\n", "secret") is False
    assert verify_webhook_signature(body, f"{signature}0", "secret") is False
