"""Autonomous Task Scheduler & Proactive Intelligence Engine."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import threading
from typing import Any, Dict, List, Optional
import uuid

from app.core.logging import logger


class ScheduleFrequency(str, Enum):
    HOURLY = "HOURLY"
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"


class ScheduleStatus(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"


@dataclass
class ScheduledTaskEntry:
    id: str
    organization_id: str
    title: str
    assigned_employee_id: str
    assigned_employee_name: str
    frequency: ScheduleFrequency
    cron_expression: str
    status: ScheduleStatus
    prompt_payload: str
    last_run_at: Optional[str] = None
    next_run_at: Optional[str] = None
    run_count: int = 0
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AutonomousTaskScheduler:
    """Manages recurring autonomous tasks and proactive enterprise AI operations."""

    def __init__(self):
        self._lock = threading.Lock()
        self._schedules: Dict[str, ScheduledTaskEntry] = {}
        self._seed_default_schedules()

    def _seed_default_schedules(self):
        """Pre-seeds standard enterprise proactive schedules."""
        defaults = [
            ScheduledTaskEntry(
                id="sched-soc2-daily-01",
                organization_id="default-org-id",
                title="Daily SOC 2 & IAM Identity Governance Audit",
                assigned_employee_id="demo-emp-marcus-004",
                assigned_employee_name="Marcus Sterling",
                frequency=ScheduleFrequency.DAILY,
                cron_expression="0 8 * * *",
                status=ScheduleStatus.ACTIVE,
                prompt_payload="Audit all IAM identities, verify MFA compliance, and inspect zero-trust network logs.",
                last_run_at="2026-08-19T08:00:00Z",
                next_run_at="2026-08-20T08:00:00Z",
                run_count=42,
            ),
            ScheduledTaskEntry(
                id="sched-forex-weekly-02",
                organization_id="default-org-id",
                title="Weekly European Subsidiary FX Exposure & Hedging Report",
                assigned_employee_id="demo-emp-morgan-005",
                assigned_employee_name="Morgan Hayes",
                frequency=ScheduleFrequency.WEEKLY,
                cron_expression="0 9 * * 1",
                status=ScheduleStatus.ACTIVE,
                prompt_payload="Fetch latest ECB rates via Frankfurter API and calculate foreign exchange currency variance buffers.",
                last_run_at="2026-08-17T09:00:00Z",
                next_run_at="2026-08-24T09:00:00Z",
                run_count=18,
            ),
            ScheduledTaskEntry(
                id="sched-finops-monthly-03",
                organization_id="default-org-id",
                title="Monthly Kubernetes FinOps & Idle Resource Downscaling",
                assigned_employee_id="demo-emp-ethan-002",
                assigned_employee_name="Ethan Walker",
                frequency=ScheduleFrequency.MONTHLY,
                cron_expression="0 0 1 * *",
                status=ScheduleStatus.ACTIVE,
                prompt_payload="Inspect compute utilization across us-east-1 and us-west-2 clusters; generate downscaling recommendations.",
                last_run_at="2026-08-01T00:00:00Z",
                next_run_at="2026-09-01T00:00:00Z",
                run_count=6,
            ),
        ]
        for s in defaults:
            self._schedules[s.id] = s

    def list_schedules(self, organization_id: Optional[str] = None) -> List[ScheduledTaskEntry]:
        with self._lock:
            # Allow fallback to default schedules in demo mode
            if organization_id and organization_id != "default-org-id":
                org_scheds = [s for s in self._schedules.values() if s.organization_id in (organization_id, "default-org-id")]
                return org_scheds
            return list(self._schedules.values())

    def create_schedule(
        self,
        organization_id: str,
        title: str,
        assigned_employee_id: str,
        assigned_employee_name: str,
        frequency: ScheduleFrequency,
        cron_expression: str,
        prompt_payload: str,
    ) -> ScheduledTaskEntry:
        sched_id = f"sched-{uuid.uuid4().hex[:8]}"
        entry = ScheduledTaskEntry(
            id=sched_id,
            organization_id=organization_id,
            title=title,
            assigned_employee_id=assigned_employee_id,
            assigned_employee_name=assigned_employee_name,
            frequency=frequency,
            cron_expression=cron_expression,
            status=ScheduleStatus.ACTIVE,
            prompt_payload=prompt_payload,
            next_run_at="2026-08-20T09:00:00Z",
            run_count=0,
        )
        with self._lock:
            self._schedules[sched_id] = entry
        logger.info("Created autonomous schedule %s for org %s", sched_id, organization_id)
        return entry

    def trigger_schedule(self, schedule_id: str) -> Optional[ScheduledTaskEntry]:
        with self._lock:
            entry = self._schedules.get(schedule_id)
            if not entry:
                return None
            entry.last_run_at = datetime.now(timezone.utc).isoformat()
            entry.run_count += 1
            return entry

    def toggle_schedule(self, schedule_id: str) -> Optional[ScheduledTaskEntry]:
        with self._lock:
            entry = self._schedules.get(schedule_id)
            if not entry:
                return None
            entry.status = ScheduleStatus.PAUSED if entry.status == ScheduleStatus.ACTIVE else ScheduleStatus.ACTIVE
            return entry


# Global singleton scheduler
autonomous_scheduler = AutonomousTaskScheduler()


def get_autonomous_scheduler() -> AutonomousTaskScheduler:
    return autonomous_scheduler
