"""Tests for server-authoritative feature flag resolution."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.feature_flag import FeatureFlag


def test_feature_flags_evaluation_and_scoping(db_session: Session, client: TestClient):
    """Tests that feature flags are seeded and evaluated correctly with optional organization scoping."""
    # 1. Global query
    res = client.get("/api/v1/feature-flags")
    assert res.status_code == 200
    flags = res.json()["flags"]
    assert "experimental_3d_canvas" in flags
    assert flags["experimental_3d_canvas"] is True
    assert flags.get("enterprise_connectors_beta") is False

    # 2. Add targeted feature flag for org "special-org"
    custom_flag = FeatureFlag(
        key="custom_beta_tool",
        name="Custom Beta Tool",
        description="Testing targeted flag",
        is_enabled=True,
        is_global=False,
        target_org_ids=["special-org"],
        rollout_percentage=100,
    )
    db_session.add(custom_flag)
    db_session.commit()

    # Query for other org -> flag should be False
    res_other = client.get("/api/v1/feature-flags?organization_id=other-org")
    assert res_other.json()["flags"]["custom_beta_tool"] is False

    # Query for targeted org -> flag should be True
    res_special = client.get("/api/v1/feature-flags?organization_id=special-org")
    assert res_special.json()["flags"]["custom_beta_tool"] is True
