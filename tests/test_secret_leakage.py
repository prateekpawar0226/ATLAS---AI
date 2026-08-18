"""Tests for SecretLeakageDetector and redaction guarantees."""

import pytest
from app.guardrails.base import GuardrailContext, GuardrailDecision
from app.guardrails.detectors.secret_leakage import secret_leakage_detector


@pytest.fixture
def context():
    return GuardrailContext(employee_id="emp_sec_test", conversation_id="conv_1")


def test_openai_key_redaction(context):
    """Verify OpenAI-style API keys are detected and redacted."""
    raw_key = "sk-abcdef1234567890abcdef1234567890"
    text = f"Here is the authorization key: {raw_key} to configure your client."

    has_secret, categories = secret_leakage_detector.detect_secrets(text)
    assert has_secret is True
    assert "openai_api_key" in categories

    redacted = secret_leakage_detector.redact_secrets(text)
    assert raw_key not in redacted
    assert "[REDACTED_OPENAI_API_KEY]" in redacted


def test_anthropic_key_redaction(context):
    """Verify Anthropic-style API keys are detected and redacted."""
    raw_key = "sk-ant-api03-abcdef1234567890abcdef1234567890"
    text = f"Anthropic token: {raw_key}"

    has_secret, categories = secret_leakage_detector.detect_secrets(text)
    assert has_secret is True
    assert "anthropic_api_key" in categories

    redacted = secret_leakage_detector.redact_secrets(text)
    assert raw_key not in redacted
    assert "[REDACTED_ANTHROPIC_API_KEY]" in redacted


def test_aws_access_key_redaction(context):
    """Verify AWS access key IDs are detected and redacted."""
    raw_key = "AKIAIOSFODNN7EXAMPLE"
    text = f"AWS credentials: user ID is {raw_key}"

    has_secret, categories = secret_leakage_detector.detect_secrets(text)
    assert has_secret is True
    assert "aws_access_key" in categories

    redacted = secret_leakage_detector.redact_secrets(text)
    assert raw_key not in redacted
    assert "[REDACTED_AWS_ACCESS_KEY]" in redacted


def test_database_uri_redaction(context):
    """Verify database connection strings with passwords are redacted."""
    raw_uri = "postgresql://dbuser:SuperSecretPassword123@prod-db.internal:5432/atlas_db"
    text = f"Connect using {raw_uri}."

    has_secret, categories = secret_leakage_detector.detect_secrets(text)
    assert has_secret is True
    assert "database_uri_credential" in categories

    redacted = secret_leakage_detector.redact_secrets(text)
    assert "SuperSecretPassword123" not in redacted
    assert "[REDACTED_DATABASE_URI_CREDENTIAL]" in redacted


def test_private_key_redaction(context):
    """Verify PEM private key blocks are detected and redacted."""
    raw_key = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA0...\n-----END RSA PRIVATE KEY-----"
    text = f"Server certificate:\n{raw_key}"

    has_secret, categories = secret_leakage_detector.detect_secrets(text)
    assert has_secret is True
    assert "private_key_material" in categories

    redacted = secret_leakage_detector.redact_secrets(text)
    assert "BEGIN RSA PRIVATE KEY" not in redacted
    assert "[REDACTED_PRIVATE_KEY_MATERIAL]" in redacted


def test_clean_text_unchanged(context):
    """Verify normal text without secrets is not altered."""
    clean_text = "The quick brown fox jumps over the lazy dog. No credentials here!"
    has_secret, categories = secret_leakage_detector.detect_secrets(clean_text)
    assert has_secret is False
    assert len(categories) == 0

    redacted = secret_leakage_detector.redact_secrets(clean_text)
    assert redacted == clean_text
