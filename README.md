# Abound Junior IT Support Toolkit

> A Python toolkit demonstrating junior IT support engineer workflows:
> Windows 11 device setup automation, Microsoft Intune MDM enrollment simulation,
> helpdesk ticket tracker with priority queue, and Entra ID + M365 onboarding checklist runner.

**Candidate:** Niveditha Cherukuri
**Role:** Junior IT Support Engineer — Abound
**GitHub:** [nivedithac01](https://github.com/nivedithac01)
**LinkedIn:** [niveditha-cherukuri-8440033b5](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5)

---

## Overview

This toolkit simulates the core workflows a Junior IT Support Engineer performs at a FinTech company using a Microsoft-centric stack (Intune, Entra ID, Microsoft 365). It is designed to demonstrate:

1. **Windows 11 Device Setup Automation** — automated pre-flight checks and provisioning steps for new devices
2. **Intune MDM Enrollment Checker** — simulates and validates the device enrollment flow (Windows 11, macOS)
3. **Helpdesk Ticket Tracker** — priority-queue-based ticket management with SLA tracking and resolution logging
4. **Onboarding Checklist Runner** — step-by-step Entra ID account creation, MDM enrollment, and M365 licence setup

---

## Project Structure

```
abound-junior-it-poc/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── device_setup.py          # Windows 11 device setup automation
├── intune_enrollment.py     # Intune MDM enrollment checker/simulator
├── helpdesk_tracker.py      # Helpdesk ticket tracker with priority queue
├── onboarding_runner.py     # Entra ID + MDM + M365 onboarding checklist
├── models.py                # Shared data models (Ticket, Device, User)
└── tests/
    ├── test_device_setup.py
    ├── test_intune_enrollment.py
    ├── test_helpdesk_tracker.py
    └── test_onboarding_runner.py
```

---

## Installation

```bash
git clone https://github.com/nivedithac01/abound-junior-it-poc.git
cd abound-junior-it-poc
pip install -r requirements.txt
cp .env.example .env
```

---

## Usage

### 1. Windows 11 Device Setup Automation

```bash
python device_setup.py --hostname ABOUND-LAPTOP-01 --user john.smith@abound.com
```

Runs pre-flight checks (OS version, disk space, network, Windows Update status) and produces a device readiness report.

### 2. Intune MDM Enrollment Checker

```bash
python intune_enrollment.py --device-id ABC123 --platform windows11
python intune_enrollment.py --device-id MAC456 --platform macos
```

Simulates the Intune enrollment flow: device registration, compliance policy check, configuration profile application, and enrollment confirmation.

### 3. Helpdesk Ticket Tracker

```bash
python helpdesk_tracker.py
```

Launches an interactive CLI for managing support tickets — create, assign, update status, view by priority, and log resolutions.

### 4. Onboarding Checklist Runner

```bash
python onboarding_runner.py --name "Jane Doe" --email jane.doe@abound.com --department Engineering
```

Runs the full new-starter IT onboarding checklist: Entra ID account creation, MFA setup, M365 licence assignment, MDM device enrollment, and welcome email.

---

## Running Tests

```bash
pytest tests/ -v
```

Expected: 12 tests passing.

---

## Key Technologies Demonstrated

| Technology | Demonstrated Via |
|---|---|
| Microsoft Intune (MDM) | `intune_enrollment.py` — enrollment simulation, compliance checks |
| Entra ID / Azure AD | `onboarding_runner.py` — account creation, MFA, licence assignment |
| Windows 11 support | `device_setup.py` — pre-flight checks, provisioning steps |
| macOS support | `intune_enrollment.py` — macOS enrollment flow |
| Microsoft 365 | `onboarding_runner.py` — licence and mailbox setup |
| Helpdesk / ticketing | `helpdesk_tracker.py` — priority queue, SLA tracking |
| Python automation | All modules — scripted, repeatable IT workflows |

---

## About Abound

Abound is an AI-powered consumer lending FinTech. This toolkit is designed to showcase how a Junior IT Support Engineer can automate and standardise day-to-day IT support workflows in a fast-scaling FinTech environment.
