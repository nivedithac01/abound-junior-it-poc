"""
tests/test_helpdesk_tracker.py — Tests for helpdesk_tracker.py

Tests ticket creation, assignment, status transitions, SLA tracking, and reporting.
"""

import pytest
import sys
import os
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from helpdesk_tracker import HelpdeskTracker
from models import Ticket, TicketPriority, TicketStatus


class TestHelpdeskTracker:
    """Tests for the HelpdeskTracker class."""

    def _make_tracker_with_tickets(self):
        tracker = HelpdeskTracker()
        t1 = tracker.create_ticket(
            "MFA not working", "User cannot sign in",
            "a@abound.com", TicketPriority.HIGH, "auth"
        )
        t2 = tracker.create_ticket(
            "Laptop won't boot", "Black screen on startup",
            "b@abound.com", TicketPriority.CRITICAL, "hardware"
        )
        t3 = tracker.create_ticket(
            "Printer offline", "3rd floor printer not responding",
            "c@abound.com", TicketPriority.LOW, "hardware"
        )
        return tracker, t1, t2, t3

    def test_create_ticket_assigns_unique_id(self):
        tracker = HelpdeskTracker()
        t1 = tracker.create_ticket("Issue A", "Desc A", "a@abound.com", TicketPriority.MEDIUM)
        t2 = tracker.create_ticket("Issue B", "Desc B", "b@abound.com", TicketPriority.LOW)
        assert t1.ticket_id != t2.ticket_id
        assert t1.ticket_id.startswith("TKT-")

    def test_create_ticket_sets_open_status(self):
        tracker = HelpdeskTracker()
        t = tracker.create_ticket("Test", "Test desc", "x@abound.com", TicketPriority.MEDIUM)
        assert t.status == TicketStatus.OPEN

    def test_assign_ticket_changes_status_to_in_progress(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        result = tracker.assign_ticket(t1.ticket_id, "engineer@abound.com")
        assert result is True
        assert t1.status == TicketStatus.IN_PROGRESS
        assert t1.assigned_to == "engineer@abound.com"

    def test_resolve_ticket_sets_resolved_status(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        result = tracker.resolve_ticket(t2.ticket_id, "Fixed by replacing hard drive.")
        assert result is True
        assert t2.status == TicketStatus.RESOLVED
        assert t2.resolved_at is not None
        assert "hard drive" in t2.resolution_notes

    def test_get_open_tickets_sorted_by_priority(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        open_tickets = tracker.get_open_tickets()
        priorities = [t.priority.value for t in open_tickets]
        assert priorities == sorted(priorities)

    def test_critical_ticket_appears_first(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        open_tickets = tracker.get_open_tickets()
        assert open_tickets[0].priority == TicketPriority.CRITICAL

    def test_get_tickets_by_priority(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        high = tracker.get_tickets_by_priority(TicketPriority.HIGH)
        assert len(high) == 1
        assert high[0].ticket_id == t1.ticket_id

    def test_sla_hours_by_priority(self):
        tracker = HelpdeskTracker()
        t_crit = tracker.create_ticket("Crit", "Desc", "x@a.com", TicketPriority.CRITICAL)
        t_low = tracker.create_ticket("Low", "Desc", "y@a.com", TicketPriority.LOW)
        assert t_crit.sla_hours() == 2
        assert t_low.sla_hours() == 24

    def test_sla_not_breached_for_new_ticket(self):
        tracker = HelpdeskTracker()
        t = tracker.create_ticket("New", "Desc", "z@a.com", TicketPriority.HIGH)
        assert t.is_sla_breached() is False

    def test_resolution_stats_structure(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        tracker.resolve_ticket(t1.ticket_id, "Resolved.")
        stats = tracker.get_resolution_stats()
        assert "total_tickets" in stats
        assert "open_tickets" in stats
        assert "resolved_tickets" in stats
        assert "sla_breached" in stats
        assert stats["resolved_tickets"] == 1
        assert stats["total_tickets"] == 3

    def test_update_status_transitions_correctly(self):
        tracker, t1, t2, t3 = self._make_tracker_with_tickets()
        tracker.update_status(t3.ticket_id, TicketStatus.PENDING_USER, "Awaiting user response")
        assert t3.status == TicketStatus.PENDING_USER

    def test_assign_nonexistent_ticket_returns_false(self):
        tracker = HelpdeskTracker()
        result = tracker.assign_ticket("TKT-DOESNOTEXIST", "eng@abound.com")
        assert result is False

    def test_resolve_nonexistent_ticket_returns_false(self):
        tracker = HelpdeskTracker()
        result = tracker.resolve_ticket("TKT-DOESNOTEXIST", "Resolution notes")
        assert result is False
