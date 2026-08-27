"""Tests for Multi-Key Pool Manager, Owner-Only RBAC, Key Masking, and Failover Routing."""

import pytest
import uuid
from starlette.testclient import TestClient
from sqlalchemy.orm import Session

from app.gateway.key_pool import MultiKeyPoolManager, KeyStatus, KeyEntry
from app.gateway.gateway import AIGateway
from app.gateway.base import BaseAIProvider, AIResponse, AIProviderRateLimitedError
from app.models.organization import Organization
from app.models.user import User
from app.models.membership import Membership
from app.auth.password import get_password_hash
from app.auth.tokens import TokenService


class MockFailoverProvider(BaseAIProvider):
    """Mock provider that simulates primary key 429 rate limit then secondary key success."""

    def __init__(self):
        self.api_key = None
        self.invocations = []

    def generate_response(self, system_instruction, conversation_messages, tools=None):
        self.invocations.append(self.api_key)
        # If using key 1, throw 429
        if self.api_key and "key_1" in self.api_key:
            raise AIProviderRateLimitedError("Primary API key rate limited (HTTP 429)")
        # If using key 2, return success
        return AIResponse(
            content=f"Successful response generated with key {self.api_key}",
        )


def test_key_entry_masking():
    """Verify raw API keys are never exposed in plaintext."""
    entry = KeyEntry(
        key_id="test_key_1",
        provider="gemini",
        raw_key="AQ.Ab8RN6KVanwnA5CmnvFrWP6mmnS3qxq_pJpxrRFZ0UpaNyhD_w",
        label="Production Gemini Key",
    )
    assert "AQ.Ab8R" in entry.masked_key
    assert "hD_w" in entry.masked_key
    assert "VanwnA5CmnvFrWP6mmnS3qxq_pJpxrRFZ0UpaNy" not in entry.masked_key
    assert "••••••••" in entry.masked_key

    # Test serialization does not include raw key by default
    summary = entry.to_dict(include_raw=False)
    assert "raw_key" not in summary
    assert summary["masked_key"] == entry.masked_key


def test_multi_key_automatic_failover():
    """Tests that AIGateway seamlessly fails over to backup key when primary key encounters 429."""
    pool = MultiKeyPoolManager()
    pool.reset_pool()
    pool._keys.clear()

    # Add primary key (will fail) and secondary backup key (will succeed)
    pool.add_key(provider="openai_compatible", raw_key="sk-live-key_1_primary", label="Primary Key", priority=1)
    pool.add_key(provider="openai_compatible", raw_key="sk-live-key_2_backup", label="Backup Key", priority=2)

    mock_provider = MockFailoverProvider()
    gateway = AIGateway(provider=mock_provider, max_retries=1)

    response = gateway.generate_response(
        system_instruction="You are a helpful assistant.",
        conversation_messages=[{"role": "user", "content": "Hello"}],
    )

    assert "Successful response generated with key sk-live-key_2_backup" in response.content
    assert mock_provider.invocations[0] == "sk-live-key_1_primary"
    assert mock_provider.invocations[1] == "sk-live-key_2_backup"


def test_owner_only_key_management_api(client: TestClient, db_session: Session):
    """Tests that only organization OWNER can view and manage API keys."""
    # 1. Create Org, Owner, and Regular Member
    org = Organization(id=str(uuid.uuid4()), name="Vault Corp", slug="vault-corp", status="ACTIVE")
    owner_user = User(
        id=str(uuid.uuid4()),
        email="owner@vault.example",
        password_hash=get_password_hash("OwnerPass123!"),
        display_name="Vault Owner",
        status="ACTIVE",
    )
    member_user = User(
        id=str(uuid.uuid4()),
        email="member@vault.example",
        password_hash=get_password_hash("MemberPass123!"),
        display_name="Team Member",
        status="ACTIVE",
    )
    db_session.add_all([org, owner_user, member_user])
    db_session.flush()

    mem_owner = Membership(organization_id=org.id, user_id=owner_user.id, role="OWNER", status="ACTIVE")
    mem_member = Membership(organization_id=org.id, user_id=member_user.id, role="MEMBER", status="ACTIVE")
    db_session.add_all([mem_owner, mem_member])
    db_session.commit()

    token_svc = TokenService()
    owner_token = token_svc.create_access_token(owner_user.id, extra_claims={"org_id": org.id, "role": "OWNER"})
    member_token = token_svc.create_access_token(member_user.id, extra_claims={"org_id": org.id, "role": "MEMBER"})

    # 2. Member attempt to list keys -> MUST FAIL (403 Forbidden)
    res_member = client.get(
        "/api/v1/gateway/keys",
        headers={"Authorization": f"Bearer {member_token}", "X-Organization-Id": org.id},
    )
    assert res_member.status_code == 403
    assert "Access Restricted" in res_member.json()["detail"]

    # 3. Owner list keys -> MUST SUCCEED (200 OK)
    res_owner = client.get(
        "/api/v1/gateway/keys",
        headers={"Authorization": f"Bearer {owner_token}", "X-Organization-Id": org.id},
    )
    assert res_owner.status_code == 200
    keys_list = res_owner.json()
    assert isinstance(keys_list, list)

    # 4. Owner adds a secondary key to pool
    res_add = client.post(
        "/api/v1/gateway/keys",
        json={
            "provider": "gemini",
            "api_key": "AQ.Ab8RN6KVanwnA5CmnvFrWP6mmnS3qxq_pJpxrRFZ0UpaNyhD_w",
            "label": "Secondary Gemini Key",
            "priority": 2,
        },
        headers={"Authorization": f"Bearer {owner_token}", "X-Organization-Id": org.id},
    )
    assert res_add.status_code == 201
    created_key = res_add.json()
    assert "AQ.Ab8R" in created_key["masked_key"]
    assert "raw_key" not in created_key
    assert created_key["status"] == "ACTIVE"

    # 5. Owner tests the key
    key_id = created_key["key_id"]
    res_test = client.post(
        f"/api/v1/gateway/keys/{key_id}/test",
        headers={"Authorization": f"Bearer {owner_token}", "X-Organization-Id": org.id},
    )
    assert res_test.status_code == 200
    assert res_test.json()["is_operational"] is True
