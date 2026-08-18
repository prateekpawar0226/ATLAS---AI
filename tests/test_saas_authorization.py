"""Authorization and RBAC permission tests for SaaS Control Plane."""

from app.auth.permissions import has_permission, Permission


def test_saas_rbac_permissions_matrix():
    """Verify explicit role-to-permission mapping for SaaS Control Plane."""
    # OWNER permissions
    assert has_permission("OWNER", Permission.SAAS_VIEW_PLAN.value) is True
    assert has_permission("OWNER", Permission.SAAS_VIEW_USAGE.value) is True
    assert has_permission("OWNER", Permission.SAAS_MANAGE_PLAN.value) is True
    assert has_permission("OWNER", Permission.SAAS_MANAGE_QUOTAS.value) is True
    assert has_permission("OWNER", Permission.SAAS_MANAGE_TRIAL.value) is True

    # ADMIN permissions
    assert has_permission("ADMIN", Permission.SAAS_VIEW_PLAN.value) is True
    assert has_permission("ADMIN", Permission.SAAS_VIEW_USAGE.value) is True
    assert has_permission("ADMIN", Permission.SAAS_MANAGE_PLAN.value) is True
    assert has_permission("ADMIN", Permission.SAAS_MANAGE_TRIAL.value) is True
    assert has_permission("ADMIN", Permission.SAAS_MANAGE_QUOTAS.value) is False  # Owner only

    # MEMBER permissions
    assert has_permission("MEMBER", Permission.SAAS_VIEW_PLAN.value) is True
    assert has_permission("MEMBER", Permission.SAAS_VIEW_USAGE.value) is True
    assert has_permission("MEMBER", Permission.SAAS_MANAGE_PLAN.value) is False
    assert has_permission("MEMBER", Permission.SAAS_MANAGE_QUOTAS.value) is False

    # VIEWER permissions
    assert has_permission("VIEWER", Permission.SAAS_VIEW_PLAN.value) is True
    assert has_permission("VIEWER", Permission.SAAS_VIEW_USAGE.value) is True
    assert has_permission("VIEWER", Permission.SAAS_MANAGE_PLAN.value) is False
    assert has_permission("VIEWER", Permission.SAAS_MANAGE_QUOTAS.value) is False
