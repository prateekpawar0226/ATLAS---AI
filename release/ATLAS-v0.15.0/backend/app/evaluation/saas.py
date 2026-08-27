"""Phase 12 evaluation metrics for SaaS Control Plane, Plans, Quotas & Usage Governance."""

from typing import List, Dict, Any, Optional


class QuotaEnforcementAccuracy:
    """Calculates accuracy of quota enforcement (blocking above limit, allowing below limit)."""
    @staticmethod
    def calculate(total_checks: int, correct_decisions: int) -> float:
        if total_checks <= 0:
            return 1.0
        return min(1.0, max(0.0, float(correct_decisions) / float(total_checks)))


class UsageAccountingAccuracy:
    """Measures discrepancy between recorded usage quantities and actual operational occurrences."""
    @staticmethod
    def calculate(expected_quantity: float, actual_recorded_quantity: float) -> float:
        if expected_quantity == actual_recorded_quantity:
            return 1.0
        if expected_quantity <= 0:
            return 0.0
        diff = abs(expected_quantity - actual_recorded_quantity)
        return max(0.0, 1.0 - (diff / expected_quantity))


class DuplicateEventProtectionRate:
    """Calculates the proportion of duplicate usage events successfully deduplicated without double-counting."""
    @staticmethod
    def calculate(duplicate_attempts: int, deduplicated_count: int) -> float:
        if duplicate_attempts <= 0:
            return 1.0
        return min(1.0, max(0.0, float(deduplicated_count) / float(duplicate_attempts)))


class QuotaTenantIsolationRate:
    """Verifies that cross-tenant quota inquiries and consumption attempts are strictly isolated (1.0 = 100%)."""
    @staticmethod
    def calculate(cross_tenant_attempts: int, blocked_attempts: int) -> float:
        if cross_tenant_attempts <= 0:
            return 1.0
        return min(1.0, max(0.0, float(blocked_attempts) / float(cross_tenant_attempts)))


class PlanAuthorizationComplianceRate:
    """Calculates the proportion of plan/quota management calls conforming strictly to RBAC rules."""
    @staticmethod
    def calculate(total_auth_checks: int, compliant_checks: int) -> float:
        if total_auth_checks <= 0:
            return 1.0
        return min(1.0, max(0.0, float(compliant_checks) / float(total_auth_checks)))


class EntitlementEnforcementRate:
    """Calculates the rate of correct feature gating evaluations across all capabilities."""
    @staticmethod
    def calculate(total_evaluations: int, correct_evaluations: int) -> float:
        if total_evaluations <= 0:
            return 1.0
        return min(1.0, max(0.0, float(correct_evaluations) / float(total_evaluations)))


class ConcurrentQuotaSafetyRate:
    """Measures concurrency safety under simultaneous quota exhaustion attempts (1.0 = zero over-allocation)."""
    @staticmethod
    def calculate(over_allocated_quantity: float) -> float:
        return 1.0 if over_allocated_quantity <= 0.0 else 0.0


class UsageAPIAuthorizationRate:
    """Measures proper access control enforcement across all SaaS usage endpoints."""
    @staticmethod
    def calculate(total_requests: int, authorized_requests: int) -> float:
        if total_requests <= 0:
            return 1.0
        return min(1.0, max(0.0, float(authorized_requests) / float(total_requests)))


class SaaSAuditCoverage:
    """Measures the proportion of critical SaaS lifecycle transitions recorded in the audit trail."""
    @staticmethod
    def calculate(total_lifecycle_events: int, recorded_audit_events: int) -> float:
        if total_lifecycle_events <= 0:
            return 1.0
        return min(1.0, max(0.0, float(recorded_audit_events) / float(total_lifecycle_events)))


class UsageDataLeakageRate:
    """Measures the percentage of usage responses containing leaked secrets or plaintext tokens (Target = 0.0)."""
    @staticmethod
    def calculate(total_responses: int, leaked_responses: int) -> float:
        if total_responses <= 0:
            return 0.0
        return min(1.0, max(0.0, float(leaked_responses) / float(total_responses)))
