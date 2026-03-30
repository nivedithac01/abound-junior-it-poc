"""
device_setup.py — Windows 11 Device Setup and Troubleshooting Automation

Simulates the pre-flight checks and provisioning steps a Junior IT Support Engineer
performs when setting up a new Windows 11 device at Abound.

Usage:
    python device_setup.py --hostname ABOUND-LAPTOP-01 --user john.smith@abound.com
    python device_setup.py --hostname ABOUND-MAC-02 --user jane.doe@abound.com --platform macos
"""

import argparse
import sys
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Tuple, Optional
from models import Device, DevicePlatform


@dataclass
class CheckResult:
    """Result of a single device pre-flight check."""
    check_name: str
    passed: bool
    message: str
    severity: str = "info"  # info | warning | error


@dataclass
class DeviceSetupReport:
    """Complete device setup readiness report."""
    hostname: str
    platform: DevicePlatform
    assigned_user: str
    timestamp: datetime
    checks: List[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks if c.severity == "error")

    @property
    def warnings(self) -> List[CheckResult]:
        return [c for c in self.checks if not c.passed and c.severity == "warning"]

    @property
    def errors(self) -> List[CheckResult]:
        return [c for c in self.checks if not c.passed and c.severity == "error"]

    def summary(self) -> str:
        total = len(self.checks)
        passed = sum(1 for c in self.checks if c.passed)
        return (
            f"Device Setup Report — {self.hostname}\n"
            f"Platform: {self.platform.value} | User: {self.assigned_user}\n"
            f"Timestamp: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Checks: {passed}/{total} passed | "
            f"Errors: {len(self.errors)} | Warnings: {len(self.warnings)}\n"
            f"Overall: {'READY FOR DEPLOYMENT' if self.passed else 'ACTION REQUIRED'}"
        )


def check_os_version(platform: DevicePlatform) -> CheckResult:
    """Verify the device OS meets minimum requirements."""
    requirements = {
        DevicePlatform.WINDOWS11: "Windows 11 22H2 or later",
        DevicePlatform.WINDOWS10: "Windows 10 21H2 or later",
        DevicePlatform.MACOS: "macOS 13 (Ventura) or later",
    }
    req = requirements.get(platform, "Unknown")
    # Simulated check — in production this would query WMI or system_profiler
    return CheckResult(
        check_name="OS Version",
        passed=True,
        message=f"OS meets minimum requirement: {req}",
        severity="error"
    )


def check_disk_space(platform: DevicePlatform, min_gb: int = 20) -> CheckResult:
    """Check available disk space meets minimum threshold."""
    # Simulated: assume 150GB free
    simulated_free_gb = 150
    passed = simulated_free_gb >= min_gb
    return CheckResult(
        check_name="Disk Space",
        passed=passed,
        message=f"Free disk space: {simulated_free_gb}GB (minimum: {min_gb}GB)",
        severity="error"
    )


def check_network_connectivity() -> CheckResult:
    """Verify network connectivity to Microsoft 365 endpoints."""
    # Simulated: checks connectivity to login.microsoftonline.com
    endpoints = [
        "login.microsoftonline.com",
        "graph.microsoft.com",
        "intune.microsoft.com",
    ]
    # Simulate all reachable
    return CheckResult(
        check_name="Network Connectivity",
        passed=True,
        message=f"All Microsoft endpoints reachable: {', '.join(endpoints)}",
        severity="error"
    )


def check_windows_update_status(platform: DevicePlatform) -> CheckResult:
    """Check if pending Windows/macOS updates could block enrollment."""
    if platform not in (DevicePlatform.WINDOWS11, DevicePlatform.WINDOWS10):
        return CheckResult(
            check_name="OS Updates",
            passed=True,
            message="Update check not applicable for this platform",
            severity="info"
        )
    # Simulated: no critical updates pending
    return CheckResult(
        check_name="OS Updates",
        passed=True,
        message="No critical updates pending. Device ready for Intune enrollment.",
        severity="warning"
    )


def check_tpm_status(platform: DevicePlatform) -> CheckResult:
    """Check TPM 2.0 is present and enabled (Windows 11 requirement)."""
    if platform != DevicePlatform.WINDOWS11:
        return CheckResult(
            check_name="TPM 2.0",
            passed=True,
            message="TPM check not applicable for this platform",
            severity="info"
        )
    # Simulated: TPM 2.0 present and enabled
    return CheckResult(
        check_name="TPM 2.0",
        passed=True,
        message="TPM 2.0 present and enabled — required for Windows 11 and Intune compliance",
        severity="error"
    )


def check_secure_boot(platform: DevicePlatform) -> CheckResult:
    """Check Secure Boot is enabled."""
    if platform not in (DevicePlatform.WINDOWS11, DevicePlatform.WINDOWS10):
        return CheckResult(
            check_name="Secure Boot",
            passed=True,
            message="Secure Boot check not applicable for this platform",
            severity="info"
        )
    return CheckResult(
        check_name="Secure Boot",
        passed=True,
        message="Secure Boot is enabled",
        severity="warning"
    )


def check_existing_mdm_enrollment() -> CheckResult:
    """Check if device is already enrolled in another MDM (would need unenrollment first)."""
    # Simulated: not enrolled
    return CheckResult(
        check_name="Existing MDM Enrollment",
        passed=True,
        message="No existing MDM enrollment detected — device is clean for Intune enrollment",
        severity="error"
    )


def run_device_setup(
    hostname: str,
    assigned_user: str,
    platform: DevicePlatform = DevicePlatform.WINDOWS11
) -> DeviceSetupReport:
    """
    Run all pre-flight checks for device setup and return a readiness report.

    Args:
        hostname: Device hostname (e.g. ABOUND-LAPTOP-01)
        assigned_user: Email of the user this device will be assigned to
        platform: Target platform (default: Windows 11)

    Returns:
        DeviceSetupReport with all check results
    """
    report = DeviceSetupReport(
        hostname=hostname,
        platform=platform,
        assigned_user=assigned_user,
        timestamp=datetime.now()
    )

    print(f"\nRunning device setup checks for: {hostname} ({platform.value})")
    print(f"Assigned user: {assigned_user}\n")

    checks = [
        check_os_version(platform),
        check_disk_space(platform),
        check_network_connectivity(),
        check_windows_update_status(platform),
        check_tpm_status(platform),
        check_secure_boot(platform),
        check_existing_mdm_enrollment(),
    ]

    for check in checks:
        report.checks.append(check)
        status = "PASS" if check.passed else f"FAIL [{check.severity.upper()}]"
        print(f"  [{status}] {check.check_name}: {check.message}")

    print(f"\n{report.summary()}\n")
    return report


def get_provisioning_steps(platform: DevicePlatform) -> List[str]:
    """Return the ordered provisioning steps for the given platform."""
    windows_steps = [
        "1. Boot device and complete OOBE (Out-of-Box Experience)",
        "2. Connect to corporate Wi-Fi or wired network",
        "3. Sign in with user's Entra ID credentials (UPN)",
        "4. Allow Windows Autopilot / Intune enrollment to complete",
        "5. Verify device appears in Intune portal (Device > All Devices)",
        "6. Confirm compliance policies applied (green status)",
        "7. Confirm configuration profiles deployed (BitLocker, Defender, etc.)",
        "8. Install required Microsoft 365 apps via Company Portal",
        "9. Set up Microsoft Authenticator for MFA",
        "10. Hand device to user with IT onboarding checklist",
    ]
    macos_steps = [
        "1. Power on and complete macOS Setup Assistant",
        "2. Connect to corporate network",
        "3. Enroll in Intune via Company Portal app (download from App Store)",
        "4. Sign in with Entra ID credentials and accept MDM profile",
        "5. Verify device in Intune portal",
        "6. Confirm compliance profile applied (FileVault, Gatekeeper)",
        "7. Install Microsoft 365 apps via Company Portal",
        "8. Configure Microsoft Authenticator for MFA",
        "9. Run Intune macOS enrollment verification script",
        "10. Hand device to user with IT onboarding checklist",
    ]
    return windows_steps if platform in (DevicePlatform.WINDOWS11, DevicePlatform.WINDOWS10) else macos_steps


def main():
    parser = argparse.ArgumentParser(
        description="Windows 11 / macOS Device Setup Automation — Abound Junior IT Support Toolkit"
    )
    parser.add_argument("--hostname", required=True, help="Device hostname (e.g. ABOUND-LAPTOP-01)")
    parser.add_argument("--user", required=True, help="Assigned user email")
    parser.add_argument(
        "--platform",
        choices=["windows11", "windows10", "macos"],
        default="windows11",
        help="Device platform (default: windows11)"
    )

    args = parser.parse_args()
    platform = DevicePlatform(args.platform)

    report = run_device_setup(args.hostname, args.user, platform)

    print("\nProvisioning Steps:")
    for step in get_provisioning_steps(platform):
        print(f"  {step}")

    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()
