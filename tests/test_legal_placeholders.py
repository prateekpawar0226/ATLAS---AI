"""Tests verifying customer-facing legal placeholders and publishing hooks."""

import os
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LEGAL_DIR = os.path.join(ROOT_DIR, "frontend", "src", "components", "legal")


def test_legal_modal_components_exist():
    """Validates existence of all four customer legal placeholder components."""
    expected_files = [
        "LegalModal.tsx",
        "PrivacyPolicyModal.tsx",
        "TermsOfServiceModal.tsx",
        "AcceptableUsePolicyModal.tsx",
        "SecurityOverviewModal.tsx",
    ]
    for filename in expected_files:
        path = os.path.join(LEGAL_DIR, filename)
        assert os.path.exists(path), f"Legal component {filename} must exist"


def test_legal_modal_disclaimer_notice():
    """Validates that LegalModal explicitly contains legal review disclaimers."""
    legal_modal_path = os.path.join(LEGAL_DIR, "LegalModal.tsx")
    with open(legal_modal_path, "r", encoding="utf-8") as f:
        content = f.read()

    assert "legal and regulatory review" in content.lower() or "legal review" in content.lower()
    assert "technical placeholder" in content.lower()
