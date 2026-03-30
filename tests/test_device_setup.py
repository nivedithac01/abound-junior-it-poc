"""
tests/test_device_setup.py — Tests for device_setup.py

Tests Windows 11/macOS device setup pre-flight checks and provisioning steps.
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from device_setup import (
    run_device_setup,
    check_os_version,
    check_disk_space,
    check_network_connectivity,
    check_windows_update_status,
    check_tpm_status,
    check_secure_boot,
    check_existing_mdm_enrollment,
    get_provisioning_steps,
    DeviceSetupReport,
)
from models import DevicePlatform


class TestDeviceSetupChecks:
    """Tests for individual device setup pre-flight checks."""

    def test_os_version_windows11_passes(self):
        result = check_os_version(DevicePlatform.WINDOWS11)
        assert result.passed is True
        assert result.severity == "error"
        assert "Windows 11" in result.message

    def test_os_version_macos_passes(self):
        result = check_os_version(DevicePlatform.MACOS)
        assert result.passed is True
        assert "macOS" in result.message

    def test_disk_space_above_minimum_passes(self):
        result = check_disk_space(DevicePlatform.WINDOWS11, min_gb=10)
        assert result.passed is True
        assert "GB" in result.message

    def test_network_connectivity_passes(self):
        result = check_network_connectivity()
        assert result.passed is True
        assert "login.microsoftonline.com" in result.message

    def test_tpm_check_windows11(self):
        result = check_tpm_status(DevicePlatform.WINDOWS11)
        assert result.passed is True
        assert "TPM 2.0" in result.message
        assert result.severity == "error"

    def test_tpm_check_not_applicable_macos(self):
        result = check_tpm_status(DevicePlatform.MACOS)
        assert result.passed is True
        assert "not applicable" in result.message

    def test_secure_boot_windows11_passes(self):
        result = check_secure_boot(DevicePlatform.WINDOWS11)
        assert result.passed is True

    def test_no_existing_mdm_enrollment(self):
        result = check_existing_mdm_enrollment()
        assert result.passed is True
        assert "clean" in result.message.lower() or "No existing" in result.message


class TestRunDeviceSetup:
    """Tests for the full device setup run."""

    def test_full_setup_windows11_passes(self):
        report = run_device_setup("ABOUND-TEST-01", "test@abound.com", DevicePlatform.WINDOWS11)
        assert report.passed is True
        assert len(report.checks) > 0
        assert report.hostname == "ABOUND-TEST-01"

    def test_full_setup_macos_passes(self):
        report = run_device_setup("ABOUND-MAC-01", "mac@abound.com", DevicePlatform.MACOS)
        assert report.passed is True

    def test_report_summary_contains_hostname(self):
        report = run_device_setup("ABOUND-SUM-01", "summary@abound.com", DevicePlatform.WINDOWS11)
        summary = report.summary()
        assert "ABOUND-SUM-01" in summary

    def test_provisioning_steps_windows_not_empty(self):
        steps = get_provisioning_steps(DevicePlatform.WINDOWS11)
        assert len(steps) >= 5
        assert any("Intune" in s or "Autopilot" in s for s in steps)

    def test_provisioning_steps_macos_not_empty(self):
        steps = get_provisioning_steps(DevicePlatform.MACOS)
        assert len(steps) >= 5
        assert any("Company Portal" in s or "Intune" in s for s in steps)
