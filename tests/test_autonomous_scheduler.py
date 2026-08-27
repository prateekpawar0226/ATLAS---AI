"""Tests for Autonomous Task Scheduler & Proactive Operations."""

import pytest
from app.workflow.scheduler import AutonomousTaskScheduler, ScheduleFrequency, ScheduleStatus


def test_scheduler_initialization_and_listing():
    """Verify default seeded schedules."""
    scheduler = AutonomousTaskScheduler()
    schedules = scheduler.list_schedules()
    assert len(schedules) >= 3
    assert any(s.assigned_employee_name == "Marcus Sterling" for s in schedules)


def test_scheduler_create_and_trigger():
    """Verify creating a new schedule and manually triggering it."""
    scheduler = AutonomousTaskScheduler()
    entry = scheduler.create_schedule(
        organization_id="org-sched-test",
        title="Hourly Cloud SLA Health Check",
        assigned_employee_id="emp-ethan-01",
        assigned_employee_name="Ethan Walker",
        frequency=ScheduleFrequency.HOURLY,
        cron_expression="0 * * * *",
        prompt_payload="Ping P99 latency endpoints and calculate throughput.",
    )

    assert entry.id.startswith("sched-")
    assert entry.status == ScheduleStatus.ACTIVE
    assert entry.run_count == 0

    triggered = scheduler.trigger_schedule(entry.id)
    assert triggered is not None
    assert triggered.run_count == 1
    assert triggered.last_run_at is not None

    toggled = scheduler.toggle_schedule(entry.id)
    assert toggled is not None
    assert toggled.status == ScheduleStatus.PAUSED
