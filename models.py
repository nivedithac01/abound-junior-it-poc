"""
models.py — Shared data models for the Abound Junior IT Support Toolkit.

Defines Ticket, Device, and User dataclasses used across all modules.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List


class TicketPriority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4


class TicketStatus(Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING_USER = "pending_user"
    RESOLVED = "resolved"
    CLOSED = "closed"


class DevicePlatform(Enum):
    WINDOWS11 = "windows11"
    WINDOWS10 = "windows10"
    MACOS = "macos"
    IOS = "ios"
    ANDROID = "android"


class EnrollmentStatus(Enum):
    NOT_ENROLLED = "not_enrolled"
    PENDING = "pending"
    ENROLLED = "enrolled"
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    FAILED = "failed"


class OnboardingStepStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Ticket:
    """Represents a helpdesk support ticket."""
    ticket_id: str
    title: str
    description: str
    requester_email: str
    priority: TicketPriority
    status: TicketStatus = TicketStatus.OPEN
    assigned_to: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None
    resolution_notes: str = ""
    category: str = "general"

    def sla_hours(self) -> int:
        """Return SLA target hours based on priority."""
        sla_map = {
            TicketPriority.CRITICAL: 2,
            TicketPriority.HIGH: 4,
            TicketPriority.MEDIUM: 8,
            TicketPriority.LOW: 24,
        }
        return sla_map[self.priority]

    def is_sla_breached(self) -> bool:
        """Check if ticket has exceeded SLA target."""
        from datetime import timedelta
        end_time = self.resolved_at or datetime.now()
        elapsed_hours = (end_time - self.created_at).total_seconds() / 3600
        return elapsed_hours > self.sla_hours()

    def elapsed_hours(self) -> float:
        """Return hours since ticket was created."""
        end_time = self.resolved_at or datetime.now()
        return (end_time - self.created_at).total_seconds() / 3600


@dataclass
class Device:
    """Represents an endpoint device managed in the IT environment."""
    device_id: str
    hostname: str
    platform: DevicePlatform
    assigned_user: str
    serial_number: str
    enrollment_status: EnrollmentStatus = EnrollmentStatus.NOT_ENROLLED
    os_version: str = ""
    manufacturer: str = ""
    model: str = ""
    last_checkin: Optional[datetime] = None
    is_compliant: bool = False
    compliance_policies: List[str] = field(default_factory=list)
    configuration_profiles: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        return (
            f"Device({self.device_id}, {self.hostname}, "
            f"{self.platform.value}, {self.enrollment_status.value})"
        )


@dataclass
class EntraIDUser:
    """Represents a user account in Entra ID (Azure Active Directory)."""
    user_id: str
    display_name: str
    email: str
    department: str
    job_title: str
    is_active: bool = False
    mfa_enabled: bool = False
    m365_licence: str = ""
    groups: List[str] = field(default_factory=list)
    created_at: Optional[datetime] = None

    def __str__(self) -> str:
        return f"EntraIDUser({self.email}, active={self.is_active}, mfa={self.mfa_enabled})"


@dataclass
class OnboardingStep:
    """Represents a single step in the IT onboarding checklist."""
    step_number: int
    name: str
    description: str
    status: OnboardingStepStatus = OnboardingStepStatus.PENDING
    notes: str = ""
    completed_at: Optional[datetime] = None

    def complete(self, notes: str = "") -> None:
        self.status = OnboardingStepStatus.COMPLETED
        self.completed_at = datetime.now()
        self.notes = notes

    def fail(self, notes: str = "") -> None:
        self.status = OnboardingStepStatus.FAILED
        self.notes = notes
