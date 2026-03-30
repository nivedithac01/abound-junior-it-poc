"""
onboarding_runner.py — Onboarding Checklist Runner (Entra ID + MDM + M365)

Simulates the full IT onboarding workflow for a new Abound employee:
1. Entra ID (Azure AD) account creation
2. MFA setup
3. Microsoft 365 licence assignment
4. Group and department membership
5. Intune MDM device enrollment trigger
6. Exchange Online mailbox provisioning
7. Welcome email dispatch

Usage:
    python onboarding_runner.py --name "Jane Doe" --email jane.doe@abound.com --department Engineering
"""

import argparse
import uuid
from datetime import datetime
from typing import List, Optional
from models import EntraIDUser, OnboardingStep, OnboardingStepStatus, DevicePlatform


# M365 licence tiers available at Abound
M365_LICENCES = {
    "Engineering": "Microsoft 365 E3",
    "Finance": "Microsoft 365 E3",
    "Operations": "Microsoft 365 Business Premium",
    "HR": "Microsoft 365 Business Premium",
    "Sales": "Microsoft 365 Business Standard",
    "default": "Microsoft 365 Business Premium",
}

# Default security groups by department
DEPARTMENT_GROUPS = {
    "Engineering": ["All-Staff", "Engineering", "GitHub-Access", "AWS-Access"],
    "Finance": ["All-Staff", "Finance", "Finance-Shared-Mailbox"],
    "Operations": ["All-Staff", "Operations"],
    "HR": ["All-Staff", "HR", "HR-Confidential"],
    "Sales": ["All-Staff", "Sales", "CRM-Access"],
    "default": ["All-Staff"],
}


class OnboardingRunner:
    """
    Runs the IT onboarding checklist for a new Abound employee.

    Covers:
    - Entra ID account creation
    - MFA configuration
    - M365 licence assignment
    - Security group membership
    - Intune MDM enrollment trigger
    - Exchange Online mailbox provisioning
    - Welcome email
    """

    def __init__(self, name: str, email: str, department: str, job_title: str = ""):
        self.name = name
        self.email = email
        self.department = department
        self.job_title = job_title
        self.user: Optional[EntraIDUser] = None
        self.steps: List[OnboardingStep] = self._build_checklist()
        self.errors: List[str] = []

    def _build_checklist(self) -> List[OnboardingStep]:
        """Build the ordered IT onboarding checklist."""
        return [
            OnboardingStep(1, "Create Entra ID Account",
                           f"Create user account {self.email} in Entra ID (Azure AD)"),
            OnboardingStep(2, "Set Temporary Password",
                           "Generate and communicate secure temporary password"),
            OnboardingStep(3, "Configure MFA",
                           "Register Microsoft Authenticator app for MFA; enforce MFA sign-in"),
            OnboardingStep(4, "Assign M365 Licence",
                           f"Assign Microsoft 365 licence appropriate for {self.department}"),
            OnboardingStep(5, "Add to Security Groups",
                           f"Add user to department and access groups for {self.department}"),
            OnboardingStep(6, "Provision Exchange Online Mailbox",
                           "Provision Exchange Online mailbox and verify email delivery"),
            OnboardingStep(7, "Trigger Intune MDM Enrolment",
                           "Send MDM enrollment invitation; confirm device registers in Intune"),
            OnboardingStep(8, "Send Welcome Email",
                           "Send welcome email with IT setup guide, helpdesk contacts, and quickstart links"),
        ]

    def _log_step(self, step: OnboardingStep, success: bool, notes: str = "") -> None:
        if success:
            step.complete(notes)
            print(f"  [DONE] Step {step.step_number}: {step.name}")
            if notes:
                print(f"         {notes}")
        else:
            step.fail(notes)
            self.errors.append(f"Step {step.step_number} ({step.name}): {notes}")
            print(f"  [FAIL] Step {step.step_number}: {step.name}")
            if notes:
                print(f"         ERROR: {notes}")

    def step_create_entra_id_account(self) -> bool:
        """Step 1: Create the Entra ID user account."""
        step = self.steps[0]
        step.status = OnboardingStepStatus.IN_PROGRESS

        self.user = EntraIDUser(
            user_id=str(uuid.uuid4()),
            display_name=self.name,
            email=self.email,
            department=self.department,
            job_title=self.job_title or f"{self.department} Team Member",
            is_active=True,
            created_at=datetime.now(),
        )
        self._log_step(step, True, f"Entra ID user created: {self.user.user_id}")
        return True

    def step_set_temporary_password(self) -> bool:
        """Step 2: Generate and set a temporary password."""
        step = self.steps[1]
        step.status = OnboardingStepStatus.IN_PROGRESS
        # Simulated: generate temp password
        temp_pw = f"Abound@{str(uuid.uuid4())[:6].upper()}!"
        self._log_step(step, True, f"Temporary password set (communicated via secure channel)")
        return True

    def step_configure_mfa(self) -> bool:
        """Step 3: Configure MFA for the new user account."""
        step = self.steps[2]
        step.status = OnboardingStepStatus.IN_PROGRESS
        if not self.user:
            self._log_step(step, False, "Cannot configure MFA — user not created yet")
            return False
        self.user.mfa_enabled = True
        self._log_step(step, True, "MFA enforced via Conditional Access policy; Authenticator registration link sent")
        return True

    def step_assign_m365_licence(self) -> bool:
        """Step 4: Assign the appropriate Microsoft 365 licence."""
        step = self.steps[3]
        step.status = OnboardingStepStatus.IN_PROGRESS
        if not self.user:
            self._log_step(step, False, "Cannot assign licence — user not created yet")
            return False
        licence = M365_LICENCES.get(self.department, M365_LICENCES["default"])
        self.user.m365_licence = licence
        self._log_step(step, True, f"Licence assigned: {licence}")
        return True

    def step_add_to_groups(self) -> bool:
        """Step 5: Add user to department security groups."""
        step = self.steps[4]
        step.status = OnboardingStepStatus.IN_PROGRESS
        if not self.user:
            self._log_step(step, False, "Cannot add to groups — user not created yet")
            return False
        groups = DEPARTMENT_GROUPS.get(self.department, DEPARTMENT_GROUPS["default"])
        self.user.groups = groups
        self._log_step(step, True, f"Added to groups: {', '.join(groups)}")
        return True

    def step_provision_mailbox(self) -> bool:
        """Step 6: Provision Exchange Online mailbox."""
        step = self.steps[5]
        step.status = OnboardingStepStatus.IN_PROGRESS
        if not self.user or not self.user.m365_licence:
            self._log_step(step, False, "Cannot provision mailbox — M365 licence not assigned")
            return False
        self._log_step(step, True, f"Exchange Online mailbox provisioned: {self.email}. Test email delivered successfully.")
        return True

    def step_trigger_intune_enrollment(self) -> bool:
        """Step 7: Send Intune MDM enrollment invitation to user."""
        step = self.steps[6]
        step.status = OnboardingStepStatus.IN_PROGRESS
        self._log_step(
            step, True,
            "Intune enrollment invitation sent via email. "
            "User will install Company Portal app to enroll device."
        )
        return True

    def step_send_welcome_email(self) -> bool:
        """Step 8: Send IT welcome email."""
        step = self.steps[7]
        step.status = OnboardingStepStatus.IN_PROGRESS
        self._log_step(
            step, True,
            f"Welcome email sent to {self.email} with IT quickstart guide, "
            "helpdesk contact (it-support@abound.com), and device enrollment instructions."
        )
        return True

    def run(self) -> bool:
        """Run the full onboarding checklist."""
        print(f"\n{'='*60}")
        print(f"IT Onboarding Checklist — Abound")
        print(f"New Starter: {self.name} ({self.email})")
        print(f"Department:  {self.department}")
        print(f"Started:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        step_fns = [
            self.step_create_entra_id_account,
            self.step_set_temporary_password,
            self.step_configure_mfa,
            self.step_assign_m365_licence,
            self.step_add_to_groups,
            self.step_provision_mailbox,
            self.step_trigger_intune_enrollment,
            self.step_send_welcome_email,
        ]

        all_passed = True
        for fn in step_fns:
            result = fn()
            if not result:
                all_passed = False

        self._print_summary()
        return all_passed

    def _print_summary(self) -> None:
        """Print onboarding checklist summary."""
        completed = sum(1 for s in self.steps if s.status == OnboardingStepStatus.COMPLETED)
        total = len(self.steps)

        print(f"\n{'='*60}")
        print(f"Onboarding Summary")
        print(f"Steps completed: {completed}/{total}")
        if self.user:
            print(f"Entra ID User:   {self.user.user_id}")
            print(f"MFA:             {'Enabled' if self.user.mfa_enabled else 'Not configured'}")
            print(f"M365 Licence:    {self.user.m365_licence or 'Not assigned'}")
            print(f"Groups:          {', '.join(self.user.groups) or 'None'}")
        if self.errors:
            print(f"Errors ({len(self.errors)}):")
            for err in self.errors:
                print(f"  - {err}")
        else:
            print("Status: ALL STEPS COMPLETED SUCCESSFULLY")
        print(f"{'='*60}\n")

    def get_checklist_status(self) -> List[dict]:
        """Return checklist status as a list of dicts."""
        return [
            {
                "step": s.step_number,
                "name": s.name,
                "status": s.status.value,
                "notes": s.notes,
                "completed_at": s.completed_at.isoformat() if s.completed_at else None,
            }
            for s in self.steps
        ]


def main():
    parser = argparse.ArgumentParser(
        description="Onboarding Checklist Runner — Abound Junior IT Support Toolkit"
    )
    parser.add_argument("--name", required=True, help="New starter full name")
    parser.add_argument("--email", required=True, help="New starter email address")
    parser.add_argument("--department", default="Operations",
                        choices=["Engineering", "Finance", "Operations", "HR", "Sales"],
                        help="Department (default: Operations)")
    parser.add_argument("--job-title", default="", help="Job title (optional)")

    args = parser.parse_args()

    runner = OnboardingRunner(args.name, args.email, args.department, args.job_title)
    success = runner.run()

    import sys
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
