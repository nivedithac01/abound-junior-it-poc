"""
tests/test_onboarding_runner.py — Tests for onboarding_runner.py

Tests the Entra ID + MDM + M365 onboarding checklist runner.
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from onboarding_runner import OnboardingRunner, M365_LICENCES, DEPARTMENT_GROUPS
from models import OnboardingStepStatus


class TestOnboardingRunner:
    """Tests for the OnboardingRunner class."""

    def _make_runner(self, department="Engineering"):
        return OnboardingRunner(
            name="Test User",
            email="test.user@abound.com",
            department=department,
            job_title="Software Engineer"
        )

    def test_full_onboarding_run_completes_successfully(self):
        runner = self._make_runner("Engineering")
        result = runner.run()
        assert result is True

    def test_entra_id_account_created(self):
        runner = self._make_runner("Engineering")
        runner.run()
        assert runner.user is not None
        assert runner.user.email == "test.user@abound.com"
        assert runner.user.is_active is True

    def test_mfa_enabled_after_onboarding(self):
        runner = self._make_runner("Finance")
        runner.run()
        assert runner.user.mfa_enabled is True

    def test_m365_licence_assigned_for_engineering(self):
        runner = self._make_runner("Engineering")
        runner.run()
        assert runner.user.m365_licence == M365_LICENCES["Engineering"]
        assert "E3" in runner.user.m365_licence

    def test_m365_licence_assigned_for_sales(self):
        runner = self._make_runner("Sales")
        runner.run()
        assert runner.user.m365_licence == M365_LICENCES["Sales"]

    def test_user_added_to_correct_groups(self):
        runner = self._make_runner("HR")
        runner.run()
        expected_groups = DEPARTMENT_GROUPS["HR"]
        assert all(g in runner.user.groups for g in expected_groups)

    def test_all_staff_group_included_for_all_departments(self):
        for dept in ["Engineering", "Finance", "Operations", "HR", "Sales"]:
            runner = self._make_runner(dept)
            runner.run()
            assert "All-Staff" in runner.user.groups, f"All-Staff missing for {dept}"

    def test_checklist_has_eight_steps(self):
        runner = self._make_runner("Operations")
        assert len(runner.steps) == 8

    def test_all_steps_completed_after_run(self):
        runner = self._make_runner("Engineering")
        runner.run()
        for step in runner.steps:
            assert step.status == OnboardingStepStatus.COMPLETED, (
                f"Step {step.step_number} ({step.name}) not completed"
            )

    def test_checklist_status_returns_list_of_dicts(self):
        runner = self._make_runner("Finance")
        runner.run()
        statuses = runner.get_checklist_status()
        assert isinstance(statuses, list)
        assert len(statuses) == 8
        for s in statuses:
            assert "step" in s
            assert "name" in s
            assert "status" in s

    def test_no_errors_after_successful_run(self):
        runner = self._make_runner("Operations")
        runner.run()
        assert len(runner.errors) == 0

    def test_user_id_is_set(self):
        runner = self._make_runner("Engineering")
        runner.run()
        assert runner.user.user_id is not None
        assert len(runner.user.user_id) > 0
