# Example Analysis: Workshop Booking

## Purpose and audience

The document defines first-release requirements for customers reserving places in scheduled workshops. Its intended audience is the product owner, engineering team, and workshop operations staff.

## Document map

- Purpose and scope
- Stakeholders
- Functional and non-functional requirements
- Acceptance criteria
- Assumptions, constraints, and open questions

## Key findings

| Finding | Evidence |
|---|---|
| Customers can browse workshops and view date, time, location, and remaining seats. | `workshop-booking-requirements.md`, FR-001 |
| Reservation submission includes a name, email, and requested seat count. | `workshop-booking-requirements.md`, FR-002 |
| The system must prevent overbooking and send a confirmation email after a successful reservation. | `workshop-booking-requirements.md`, FR-003 and FR-004 |
| Staff need to view reservations grouped by workshop. | `workshop-booking-requirements.md`, FR-005 |

## Gaps and conflicts

- **Seat-count validation is underspecified:** the document does not say whether zero, negative, or fractional seat counts are allowed.
- **Staff access is undefined:** an assumption says the system can identify staff, but authentication and authorization are open questions.
- **Privacy requirement is not measurable yet:** the retention period and handling rules for customer contact details are unresolved.
- **No conflicting statements were found** in the supplied document.

## Assumptions and open questions

- Assumption: one reservation applies to one workshop; the document does not describe multi-workshop bookings.
- Can customers cancel online?
- Is payment required during booking?
- How long are customer names and email addresses retained?
- Can staff edit reservations after creation, and what audit history is needed?
- What authentication and authorization are required for staff access?

## Suggested next actions

1. Decide seat-count validation and any per-order maximum.
2. Define staff access controls.
3. Confirm payment, cancellation, editing, and customer-data retention before estimating the release.
