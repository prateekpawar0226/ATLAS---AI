"""Tests for Phase 7 task planning and plan validation."""

import pytest
from app.workflow.planner import DeterministicPlanner, TaskPlan, PlannedStep
from app.workflow.validator import PlanValidator, PlanValidationResult, VALID_STEP_TYPES


class TestDeterministicPlanner:
    """DeterministicPlanner plan generation."""

    def setup_method(self):
        self.planner = DeterministicPlanner()
        self.available_tools = ["calculator", "get_current_datetime", "search_knowledge"]

    def test_basic_plan_generation(self):
        plan = self.planner.generate_plan(
            request="Help me with a task",
            employee_name="Atlas",
            employee_role="Assistant",
            available_tools=self.available_tools,
        )
        assert isinstance(plan, TaskPlan)
        assert plan.title
        assert len(plan.steps) >= 2  # At least LLM_PROCESSING + VERIFICATION

    def test_knowledge_keywords_trigger_retrieval(self):
        plan = self.planner.generate_plan(
            request="Search the company knowledge for vacation policy",
            employee_name="HR Bot",
            employee_role="HR Assistant",
            available_tools=self.available_tools,
        )
        step_types = [s.step_type for s in plan.steps]
        assert "KNOWLEDGE_RETRIEVAL" in step_types

    def test_memory_keywords_trigger_retrieval(self):
        plan = self.planner.generate_plan(
            request="Remember what we discussed last time about preferences",
            employee_name="Assistant",
            employee_role="Personal Assistant",
            available_tools=self.available_tools,
        )
        step_types = [s.step_type for s in plan.steps]
        assert "MEMORY_RETRIEVAL" in step_types

    def test_calculator_keywords_trigger_tool(self):
        plan = self.planner.generate_plan(
            request="Calculate the total of 100 + 200 + 300",
            employee_name="Math Bot",
            employee_role="Accountant",
            available_tools=self.available_tools,
        )
        step_types = [s.step_type for s in plan.steps]
        tool_names = [s.tool_name for s in plan.steps if s.tool_name]
        assert "TOOL_EXECUTION" in step_types
        assert "calculator" in tool_names

    def test_datetime_keywords_trigger_tool(self):
        plan = self.planner.generate_plan(
            request="What is the current time and date?",
            employee_name="Clock Bot",
            employee_role="Scheduler",
            available_tools=self.available_tools,
        )
        step_types = [s.step_type for s in plan.steps]
        tool_names = [s.tool_name for s in plan.steps if s.tool_name]
        assert "TOOL_EXECUTION" in step_types
        assert "get_current_datetime" in tool_names

    def test_always_includes_llm_and_verification(self):
        plan = self.planner.generate_plan(
            request="Hello, how are you?",
            employee_name="Bot",
            employee_role="Greeter",
            available_tools=[],
        )
        step_types = [s.step_type for s in plan.steps]
        assert "LLM_PROCESSING" in step_types
        assert "VERIFICATION" in step_types

    def test_sequences_are_monotonic(self):
        plan = self.planner.generate_plan(
            request="Search knowledge and calculate the total and remember preferences",
            employee_name="Multi Bot",
            employee_role="Multi-tasker",
            available_tools=self.available_tools,
        )
        sequences = [s.sequence for s in plan.steps]
        assert sequences == sorted(sequences)
        assert sequences == list(range(1, len(sequences) + 1))

    def test_title_truncation(self):
        long_request = "x" * 100
        plan = self.planner.generate_plan(
            request=long_request,
            employee_name="Bot",
            employee_role="Role",
            available_tools=[],
        )
        assert len(plan.title) <= 60


class TestPlanValidator:
    """PlanValidator validation checks."""

    def setup_method(self):
        self.validator = PlanValidator(available_tools=["calculator", "get_current_datetime", "search_knowledge"])

    def test_valid_plan_passes(self):
        plan = TaskPlan(
            title="Test Plan",
            steps=[
                PlannedStep(sequence=1, title="Step 1", step_type="LLM_PROCESSING", risk_level="MEDIUM"),
                PlannedStep(sequence=2, title="Step 2", step_type="VERIFICATION", risk_level="LOW"),
            ],
        )
        result = self.validator.validate(plan)
        assert result.valid
        assert len(result.errors) == 0

    def test_empty_plan_fails(self):
        plan = TaskPlan(title="Empty Plan", steps=[])
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("at least one step" in e for e in result.errors)

    def test_invalid_step_type_fails(self):
        plan = TaskPlan(
            title="Bad Step Type",
            steps=[PlannedStep(sequence=1, title="Bad Step", step_type="INVALID_TYPE")],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("Invalid step type" in e for e in result.errors)

    def test_missing_tool_name_for_tool_execution(self):
        plan = TaskPlan(
            title="No Tool Name",
            steps=[PlannedStep(sequence=1, title="Tool Step", step_type="TOOL_EXECUTION")],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("must specify a tool_name" in e for e in result.errors)

    def test_unregistered_tool_fails(self):
        plan = TaskPlan(
            title="Bad Tool",
            steps=[PlannedStep(sequence=1, title="Tool Step", step_type="TOOL_EXECUTION", tool_name="nonexistent_tool")],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("not registered" in e for e in result.errors)

    def test_prohibited_tool_fails(self):
        plan = TaskPlan(
            title="Prohibited Tool",
            steps=[PlannedStep(sequence=1, title="Danger", step_type="TOOL_EXECUTION", tool_name="execute_code")],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("prohibited" in e for e in result.errors)

    def test_excessive_steps_fails(self):
        steps = [
            PlannedStep(sequence=i, title=f"Step {i}", step_type="VERIFICATION")
            for i in range(1, 30)
        ]
        plan = TaskPlan(title="Too Many Steps", steps=steps)
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("exceeding maximum" in e for e in result.errors)

    def test_duplicate_sequence_fails(self):
        plan = TaskPlan(
            title="Dup Seq",
            steps=[
                PlannedStep(sequence=1, title="S1", step_type="VERIFICATION"),
                PlannedStep(sequence=1, title="S2", step_type="VERIFICATION"),
            ],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("Duplicate" in e for e in result.errors)

    def test_sequence_gap_fails(self):
        plan = TaskPlan(
            title="Gap Seq",
            steps=[
                PlannedStep(sequence=1, title="S1", step_type="VERIFICATION"),
                PlannedStep(sequence=3, title="S3", step_type="VERIFICATION"),
            ],
        )
        result = self.validator.validate(plan)
        assert not result.valid
        assert any("gaps" in e for e in result.errors)

    def test_high_risk_enforces_approval(self):
        plan = TaskPlan(
            title="High Risk",
            steps=[
                PlannedStep(
                    sequence=1, title="Risky Step",
                    step_type="TOOL_EXECUTION", tool_name="calculator",
                    risk_level="HIGH", requires_approval=False,
                ),
            ],
        )
        result = self.validator.validate(plan)
        # Should pass (approval auto-enforced) but with a warning
        assert result.valid
        assert len(result.warnings) > 0
        # Step should now have requires_approval=True
        assert plan.steps[0].requires_approval is True

    def test_empty_title_fails(self):
        plan = TaskPlan(title="", steps=[PlannedStep(sequence=1, title="S1", step_type="VERIFICATION")])
        result = self.validator.validate(plan)
        assert not result.valid
