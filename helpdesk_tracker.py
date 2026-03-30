"""
helpdesk_tracker.py — Helpdesk Ticket Tracker with Priority Queue and Resolution Logging

Demonstrates a helpdesk ticket management system with:
- Priority queue (Critical > High > Medium > Low)
- Ticket creation, assignment, and status updates
- SLA tracking and breach detection
- Resolution logging with notes
- Reporting by priority, status, and SLA compliance

Usage:
    python helpdesk_tracker.py               # interactive demo
    from helpdesk_tracker import HelpdeskTracker  # use as module
"""

import uuid
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from models import Ticket, TicketPriority, TicketStatus


class HelpdeskTracker:
    """
    Manages a helpdesk ticket queue with priority ordering and SLA tracking.

    Supports the full ticket lifecycle:
    - Create tickets with priority
    - Assign to support engineers
    - Update status through lifecycle
    - Log resolutions with notes
    - Report on queue health and SLA compliance
    """

    def __init__(self):
        self._tickets: Dict[str, Ticket] = {}

    def create_ticket(
        self,
        title: str,
        description: str,
        requester_email: str,
        priority: TicketPriority,
        category: str = "general"
    ) -> Ticket:
        """Create a new support ticket and add it to the queue."""
        ticket_id = f"TKT-{str(uuid.uuid4())[:8].upper()}"
        ticket = Ticket(
            ticket_id=ticket_id,
            title=title,
            description=description,
            requester_email=requester_email,
            priority=priority,
            category=category,
        )
        self._tickets[ticket_id] = ticket
        return ticket

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Retrieve a ticket by ID."""
        return self._tickets.get(ticket_id)

    def assign_ticket(self, ticket_id: str, engineer_email: str) -> bool:
        """Assign a ticket to a support engineer."""
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            return False
        ticket.assigned_to = engineer_email
        ticket.status = TicketStatus.IN_PROGRESS
        ticket.updated_at = datetime.now()
        return True

    def update_status(self, ticket_id: str, status: TicketStatus, notes: str = "") -> bool:
        """Update the status of a ticket."""
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            return False
        ticket.status = status
        ticket.updated_at = datetime.now()
        if notes:
            ticket.resolution_notes = notes
        if status in (TicketStatus.RESOLVED, TicketStatus.CLOSED):
            ticket.resolved_at = datetime.now()
        return True

    def resolve_ticket(self, ticket_id: str, resolution_notes: str) -> bool:
        """Mark a ticket as resolved with resolution notes."""
        ticket = self.get_ticket(ticket_id)
        if not ticket:
            return False
        ticket.status = TicketStatus.RESOLVED
        ticket.resolved_at = datetime.now()
        ticket.updated_at = datetime.now()
        ticket.resolution_notes = resolution_notes
        return True

    def get_queue(self, status_filter: Optional[TicketStatus] = None) -> List[Ticket]:
        """
        Return tickets sorted by priority (Critical first).
        Optionally filter by status.
        """
        tickets = list(self._tickets.values())
        if status_filter:
            tickets = [t for t in tickets if t.status == status_filter]
        return sorted(tickets, key=lambda t: t.priority.value)

    def get_open_tickets(self) -> List[Ticket]:
        """Return all open and in-progress tickets, sorted by priority."""
        open_statuses = {TicketStatus.OPEN, TicketStatus.IN_PROGRESS, TicketStatus.PENDING_USER}
        tickets = [t for t in self._tickets.values() if t.status in open_statuses]
        return sorted(tickets, key=lambda t: t.priority.value)

    def get_sla_breached_tickets(self) -> List[Ticket]:
        """Return all open tickets that have breached their SLA."""
        open_statuses = {TicketStatus.OPEN, TicketStatus.IN_PROGRESS, TicketStatus.PENDING_USER}
        return [
            t for t in self._tickets.values()
            if t.status in open_statuses and t.is_sla_breached()
        ]

    def get_tickets_by_priority(self, priority: TicketPriority) -> List[Ticket]:
        """Return all tickets of a given priority."""
        return [t for t in self._tickets.values() if t.priority == priority]

    def get_resolution_stats(self) -> Dict:
        """Return resolution statistics for the ticket queue."""
        resolved = [t for t in self._tickets.values() if t.status == TicketStatus.RESOLVED]
        total = len(self._tickets)
        open_count = len(self.get_open_tickets())
        sla_breached = len(self.get_sla_breached_tickets())

        avg_resolution_hours = 0.0
        if resolved:
            avg_resolution_hours = sum(t.elapsed_hours() for t in resolved) / len(resolved)

        return {
            "total_tickets": total,
            "open_tickets": open_count,
            "resolved_tickets": len(resolved),
            "sla_breached": sla_breached,
            "avg_resolution_hours": round(avg_resolution_hours, 2),
            "first_contact_resolution": len([
                t for t in resolved if t.elapsed_hours() <= t.sla_hours()
            ]),
        }

    def print_queue(self) -> None:
        """Print the current ticket queue to console."""
        tickets = self.get_open_tickets()
        if not tickets:
            print("No open tickets in queue.")
            return

        print(f"\n{'='*70}")
        print(f"HELPDESK TICKET QUEUE — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print(f"{'='*70}")
        print(f"{'ID':<14} {'PRIORITY':<10} {'STATUS':<15} {'SLA':<6} {'TITLE'}")
        print(f"{'-'*70}")
        for t in tickets:
            sla = "OK" if not t.is_sla_breached() else "BREACH"
            print(
                f"{t.ticket_id:<14} {t.priority.name:<10} {t.status.value:<15} "
                f"{sla:<6} {t.title[:35]}"
            )
        print(f"{'='*70}\n")


def run_demo() -> HelpdeskTracker:
    """Run a demonstration of the helpdesk tracker."""
    tracker = HelpdeskTracker()

    print("\nAbound Helpdesk Tracker — Demo\n")

    # Create sample tickets
    t1 = tracker.create_ticket(
        "Cannot log in to Microsoft 365 — MFA not working",
        "User reports Microsoft Authenticator not prompting. Cannot access Outlook or Teams.",
        "alex.jones@abound.com",
        TicketPriority.HIGH,
        category="authentication"
    )
    print(f"Created: {t1.ticket_id} [{t1.priority.name}] {t1.title}")

    t2 = tracker.create_ticket(
        "New laptop Intune enrollment failure",
        "Device shows 'Not compliant' in Intune. BitLocker encryption not applying.",
        "sarah.patel@abound.com",
        TicketPriority.CRITICAL,
        category="endpoint"
    )
    print(f"Created: {t2.ticket_id} [{t2.priority.name}] {t2.title}")

    t3 = tracker.create_ticket(
        "Shared mailbox access request — Finance team",
        "Finance team needs access to finance-shared@abound.com mailbox.",
        "tom.chen@abound.com",
        TicketPriority.MEDIUM,
        category="access"
    )
    print(f"Created: {t3.ticket_id} [{t3.priority.name}] {t3.title}")

    t4 = tracker.create_ticket(
        "macOS Ventura update prompt blocking Teams",
        "After macOS 14 update prompt appeared, Teams crashes on launch.",
        "lisa.wang@abound.com",
        TicketPriority.HIGH,
        category="software"
    )
    print(f"Created: {t4.ticket_id} [{t4.priority.name}] {t4.title}")

    t5 = tracker.create_ticket(
        "Request for new monitor — standard issue",
        "New starter requesting second monitor for home office setup.",
        "james.taylor@abound.com",
        TicketPriority.LOW,
        category="hardware"
    )
    print(f"Created: {t5.ticket_id} [{t5.priority.name}] {t5.title}")

    # Assign and work tickets
    tracker.assign_ticket(t2.ticket_id, "niveditha@abound.com")
    tracker.assign_ticket(t1.ticket_id, "niveditha@abound.com")

    # Resolve critical ticket
    tracker.resolve_ticket(
        t2.ticket_id,
        "BitLocker encryption was blocked by a third-party disk utility. Removed utility, "
        "re-ran BitLocker from Intune portal — encryption applied successfully. Device now compliant."
    )
    print(f"\nResolved: {t2.ticket_id}")

    # Print queue
    tracker.print_queue()

    # Stats
    stats = tracker.get_resolution_stats()
    print("Resolution Stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    return tracker


if __name__ == "__main__":
    run_demo()
