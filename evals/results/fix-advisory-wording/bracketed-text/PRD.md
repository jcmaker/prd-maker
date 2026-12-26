# Salon Booking Page PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

A one-chair hair salon takes every booking by phone, and calls that come in during a haircut are missed. This page lets customers book a free slot themselves, so that no booking is lost because the owner's hands are busy.

## 2. Target Users & JTBD

- **Customer:** wants a haircut this week and books a free slot from a phone, at any hour, without calling.
- **Owner:** works alone and wants to see the day's bookings between two haircuts.

## 3. Core Features (Scope)

1. **Self-service booking** — A customer picks a free 30-minute slot, enters a name and an email address, and the slot is taken.
2. **Confirmation email** — The customer gets an email as soon as the booking is saved.
3. **Day view** — The owner opens a password-protected page with the bookings of one day.

## 4. Non-Goals

- This version does not take payments.
- This version does not support more than one hairdresser.
- This version does not let customers create accounts.
- This version does not let customers cancel or move a booking online (assumption).

## 5. Technical Constraints & Prior Decisions

- Next.js with SQLite on one small server — one salon, a few dozen bookings a week, so no separate database server is needed (assumption).
- Customers open the page on their phones, and any page must be usable within 3 seconds on a 4G connection.
- Opening hours are Tuesday to Saturday, 10:00 to 19:00.
- Data kept per booking: customer name, email address, date, start time.

## 6. Phased Requirements

### Phase 1: Booking

**Goal:** A customer can book a free slot and gets a confirmation.

**Requirements:**

1. Show the free 30-minute slots of the next 14 days within opening hours.
2. Save a booking with a name, an email address and a slot.
3. When a booking is saved, email the customer this message: "Hi [Name], your booking is confirmed."
4. A slot that is taken can no longer be chosen.

**Acceptance criteria:**

- [ ] Booking the 10:00 slot on a free day removes 10:00 from that day's list.
- [ ] Two requests for the same slot leave exactly 1 booking in the database.
- [ ] Saving a booking sends 1 email to the address that was entered.
- [ ] On a phone with a 4G connection, the booking page shows the free slots and lets the customer choose one within 3 seconds.

### Phase 2: Day view (requires Phase 1's bookings)

**Goal:** The owner sees the bookings of a day.

**Requirements:**

1. Show one day's bookings in order of start time, with name and email address.
2. Ask for one shared password before showing the page (assumption).

**Acceptance criteria:**

- [ ] With 3 bookings on a day, the page lists 3 rows in order of start time.
- [ ] Without the password, the page shows 0 bookings and answers with status 401.

## 7. Success Metrics

- At least half of all bookings come in through the page within 2 months of launch.
