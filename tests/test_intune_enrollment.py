"""
tests/test_intune_enrollment.py — Tests for intune_enrollment.py

Tests the Intune MDM enrollment simulation flow for Windows 11 and macOS.
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intune_enrollment import (
    IntuneEnrollmentSimulator,
    check_enrollment_status,
    COMPLIANCE_POLICIES,
    CONFIGURATION_PROFILES,
)
from models import DevicePlatform, EnrollmentStatus


class TestIntuneEnrollmentSimulator:
    """Tests for the IntuneEnrollmentSimulator class."""

    def test_windows11_enrollment_completes_as_compliant(self):
        sim = IntuneEnrollmentSimulator("WIN001", DevicePlatform.WINDOWS11, "user@abound.com")
        device = sim.run_full_enrollment()
        assert device.enrollment_status == EnrollmentStatus.COMPLIANT
        assert device.is_compliant is True

    def test_macos_enrollment_completes_as_compliant(self):
        sim = IntuneEnrollmentSimulator("MAC001", DevicePlatform.MACOS, "mac@abound.com")
        device = sim.run_full_enrollment()
        assert device.enrollment_status == EnrollmentStatus.COMPLIANT

    def test_compliance_policies_applied_windows11(self):
        sim = IntuneEnrollmentSimulator("WIN002", DevicePlatform.WINDOWS11)
        device = sim.run_full_enrollment()
        assert len(device.compliance_policies) == len(COMPLIANCE_POLICIES[DevicePlatform.WINDOWS11])
        assert "Require BitLocker encryption" in device.compliance_policies

    def test_configuration_profiles_deployed(self):
        sim = IntuneEnrollmentSimulator("WIN003", DevicePlatform.WINDOWS11)
        device = sim.run_full_enrollment()
        assert len(device.configuration_profiles) > 0
        expected_profiles = CONFIGURATION_PROFILES[DevicePlatform.WINDOWS11]
        assert all(p in device.configuration_profiles for p in expected_profiles)

    def test_enrollment_summary_contains_required_keys(self):
        sim = IntuneEnrollmentSimulator("WIN004", DevicePlatform.WINDOWS11, "summary@abound.com")
        sim.run_full_enrollment()
        summary = sim.get_enrollment_summary()
        required_keys = [
            "device_id", "hostname", "platform", "assigned_user",
            "enrollment_status", "is_compliant",
            "compliance_policies_count", "configuration_profiles_count"
        ]
        for key in required_keys:
            assert key in summary, f"Missing key in enrollment summary: {key}"

    def test_device_assigned_user_set(self):
        sim = IntuneEnrollmentSimulator("WIN005", DevicePlatform.WINDOWS11, "test.user@abound.com")
        device = sim.run_full_enrollment()
        assert device.assigned_user == "test.user@abound.com"

    def test_check_enrollment_status_returns_compliant(self):
        status = check_enrollment_status("WIN999", DevicePlatform.WINDOWS11)
        assert status == EnrollmentStatus.COMPLIANT

    def test_macos_compliance_policies_include_filevault(self):
        policies = COMPLIANCE_POLICIES[DevicePlatform.MACOS]
        assert any("FileVault" in p for p in policies)
