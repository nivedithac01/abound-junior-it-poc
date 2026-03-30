"""
intune_enrollment.py — Intune MDM Enrollment Checker (Simulated Device Registration Flow)

Simulates the Microsoft Intune MDM enrollment lifecycle for Windows 11 and macOS devices.
Demonstrates the checks a Junior IT Support Engineer performs to confirm successful
device enrollment, compliance policy application, and configuration profile deployment.

Usage:
    python intune_enrollment.py --device-id ABC123 --platform windows11
    python intune_enrollment.py --device-id MAC456 --platform macos --user jane.doe@abound.com
"""

import argparse
import uuid
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
from models import Device, DevicePlatform, EnrollmentStatus


# Simulated Intune compliance policies by platform
COMPLIANCE_POLICIES = {
    DevicePlatform.WINDOWS11: [
        "Require BitLocker encryption",
        "Require Windows Defender Antivirus enabled",
        "Minimum OS version: Windows 11 22H2",
        "Require Secure Boot",
        "Require TPM 2.0",
        "Maximum allowed inactivity before screen lock: 5 minutes",
    ],
    DevicePlatform.MACOS: [
        "Require FileVault disk encryption",
        "Require Gatekeeper enabled",
        "Minimum OS version: macOS 13.0 (Ventura)",
        "Require password on wake",
        "Maximum allowed inactivity before screen lock: 5 minutes",
    ],
    DevicePlatform.WINDOWS10: [
        "Require BitLocker encryption",
        "Require Windows Defender Antivirus enabled",
        "Minimum OS version: Windows 10 21H2",
        "Maximum allowed inactivity before screen lock: 5 minutes",
    ],
}

# Simulated configuration profiles by platform
CONFIGURATION_PROFILES = {
    DevicePlatform.WINDOWS11: [
        "Abound-WiFi-Corporate",
        "Abound-VPN-GlobalProtect",
        "Abound-WindowsUpdate-DeferralPolicy",
        "Abound-MicrosoftDefender-Baseline",
        "Abound-OneDrive-SilentConfig",
    ],
    DevicePlatform.MACOS: [
        "Abound-WiFi-Corporate",
        "Abound-VPN-GlobalProtect",
        "Abound-macOS-PasswordPolicy",
        "Abound-OneDrive-SilentConfig",
        "Abound-SoftwareUpdate-Policy",
    ],
}


class IntuneEnrollmentSimulator:
    """
    Simulates the Microsoft Intune MDM enrollment flow for a device.

    Steps simulated:
    1. Device registration with Intune
    2. Entra ID join verification
    3. Compliance policy evaluation
    4. Configuration profile deployment
    5. Enrollment confirmation and compliance status
    """

    def __init__(self, device_id: str, platform: DevicePlatform, assigned_user: str = ""):
        self.device = Device(
            device_id=device_id,
            hostname=f"ABOUND-{platform.value.upper()[:3]}-{device_id[:6].upper()}",
            platform=platform,
            assigned_user=assigned_user or f"user-{device_id[:4]}@abound.com",
            serial_number=f"SN-{device_id.upper()}",
            enrollment_status=EnrollmentStatus.NOT_ENROLLED,
        )
        self.enrollment_log: List[Tuple[datetime, str]] = []
        self.compliance_results: List[Tuple[str, bool]] = []
        self.profile_results: List[Tuple[str, bool]] = []

    def _log(self, message: str) -> None:
        entry = (datetime.now(), message)
        self.enrollment_log.append(entry)
        print(f"  [{entry[0].strftime('%H:%M:%S')}] {message}")

    def step_register_device(self) -> bool:
        """Step 1: Register the device with Microsoft Intune."""
        print("\n[Step 1] Registering device with Microsoft Intune...")
        self.device.enrollment_status = EnrollmentStatus.PENDING
        self._log(f"Device registration initiated for: {self.device.device_id}")
        self._log(f"Platform: {self.device.platform.value}")
        self._log(f"Assigned user: {self.device.assigned_user}")
        # Simulate successful registration
        self.device.last_checkin = datetime.now()
        self._log("Device registered successfully in Intune portal")
        return True

    def step_verify_entra_join(self) -> bool:
        """Step 2: Verify the device has joined Entra ID (Azure AD)."""
        print("\n[Step 2] Verifying Entra ID (Azure AD) join...")
        self._log(f"Checking Entra ID join status for user: {self.device.assigned_user}")
        # Simulate: device is Entra ID joined
        self._log("Entra ID join: CONFIRMED")
        self._log(f"Entra ID object ID: {str(uuid.uuid4())}")
        return True

    def step_evaluate_compliance(self) -> bool:
        """Step 3: Evaluate compliance policies for the device platform."""
        print("\n[Step 3] Evaluating compliance policies...")
        policies = COMPLIANCE_POLICIES.get(self.device.platform, [])
        all_compliant = True

        for policy in policies:
            # Simulate: all policies pass
            result = True
            self.compliance_results.append((policy, result))
            self.device.compliance_policies.append(policy)
            status = "PASS" if result else "FAIL"
            self._log(f"  [{status}] {policy}")
            if not result:
                all_compliant = False

        self.device.is_compliant = all_compliant
        self._log(
            f"Compliance evaluation: {'ALL POLICIES PASSED' if all_compliant else 'NON-COMPLIANT — action required'}"
        )
        return all_compliant

    def step_deploy_configuration_profiles(self) -> bool:
        """Step 4: Deploy configuration profiles to the device."""
        print("\n[Step 4] Deploying configuration profiles...")
        profiles = CONFIGURATION_PROFILES.get(self.device.platform, [])
        all_deployed = True

        for profile in profiles:
            # Simulate: all profiles deploy successfully
            result = True
            self.profile_results.append((profile, result))
            self.device.configuration_profiles.append(profile)
            status = "DEPLOYED" if result else "FAILED"
            self._log(f"  [{status}] {profile}")
            if not result:
                all_deployed = False

        self._log(
            f"Configuration profiles: {'ALL DEPLOYED' if all_deployed else 'SOME FAILED — check Intune portal'}"
        )
        return all_deployed

    def step_confirm_enrollment(self) -> bool:
        """Step 5: Confirm final enrollment status."""
        print("\n[Step 5] Confirming enrollment status...")
        if self.device.is_compliant:
            self.device.enrollment_status = EnrollmentStatus.COMPLIANT
            self._log("Enrollment status: COMPLIANT")
            self._log("Device is fully enrolled, compliant, and ready for use")
        else:
            self.device.enrollment_status = EnrollmentStatus.NON_COMPLIANT
            self._log("Enrollment status: NON_COMPLIANT — remediation required")
        return self.device.is_compliant

    def run_full_enrollment(self) -> Device:
        """Run all enrollment steps and return the final device state."""
        print(f"\n{'='*60}")
        print(f"Intune MDM Enrollment Simulation")
        print(f"Device ID: {self.device.device_id} | Platform: {self.device.platform.value}")
        print(f"{'='*60}")

        steps = [
            self.step_register_device,
            self.step_verify_entra_join,
            self.step_evaluate_compliance,
            self.step_deploy_configuration_profiles,
            self.step_confirm_enrollment,
        ]

        for step_fn in steps:
            result = step_fn()
            if not result and step_fn == self.step_evaluate_compliance:
                print("\n  WARNING: Compliance check failed — continuing to profile deployment")

        print(f"\n{'='*60}")
        print(f"Enrollment Complete: {self.device}")
        print(f"Compliance policies applied: {len(self.device.compliance_policies)}")
        print(f"Configuration profiles deployed: {len(self.device.configuration_profiles)}")
        print(f"Final status: {self.device.enrollment_status.value.upper()}")
        print(f"{'='*60}\n")

        return self.device

    def get_enrollment_summary(self) -> dict:
        """Return a summary dict of the enrollment result."""
        return {
            "device_id": self.device.device_id,
            "hostname": self.device.hostname,
            "platform": self.device.platform.value,
            "assigned_user": self.device.assigned_user,
            "enrollment_status": self.device.enrollment_status.value,
            "is_compliant": self.device.is_compliant,
            "compliance_policies_count": len(self.device.compliance_policies),
            "configuration_profiles_count": len(self.device.configuration_profiles),
            "last_checkin": self.device.last_checkin.isoformat() if self.device.last_checkin else None,
        }


def check_enrollment_status(device_id: str, platform: DevicePlatform) -> EnrollmentStatus:
    """
    Lightweight check of enrollment status for an existing device.
    Simulates querying the Intune API for device status.
    """
    # Simulate: device is enrolled and compliant
    return EnrollmentStatus.COMPLIANT


def main():
    parser = argparse.ArgumentParser(
        description="Intune MDM Enrollment Checker — Abound Junior IT Support Toolkit"
    )
    parser.add_argument("--device-id", required=True, help="Device ID or serial number")
    parser.add_argument(
        "--platform",
        choices=["windows11", "windows10", "macos"],
        default="windows11",
        help="Device platform"
    )
    parser.add_argument("--user", default="", help="Assigned user email (optional)")

    args = parser.parse_args()
    platform = DevicePlatform(args.platform)

    simulator = IntuneEnrollmentSimulator(args.device_id, platform, args.user)
    device = simulator.run_full_enrollment()

    summary = simulator.get_enrollment_summary()
    print("Enrollment Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
