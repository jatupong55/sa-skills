# Requirements: Workshop Booking

**Status:** Draft  
**Owner:** Product and Engineering  
**Updated:** 2026-12-18

## Purpose

Describe the first release requirements for reserving places in scheduled workshops.

## Scope

### In scope

- Browse upcoming workshops and view available seats.
- Submit a reservation and send a confirmation email.
- Let staff view reservations by workshop.

### Out of scope

- Online cancellation, payment, and staff edits are undecided and are not treated as first-release commitments.

## Stakeholders

| Role | Need or responsibility |
|---|---|
| Customer | Find a workshop and reserve places. |
| Workshop staff | View reservations for each workshop. |
| Product owner | Resolve open scope and retention questions. |

## Functional Requirements

| ID | Requirement | Rationale | Priority | Source |
|---|---|---|---|---|
| FR-001 | The system shall display each upcoming workshop's date, time, location, and remaining seats. | Help customers choose an available workshop. | Must | Brief: Confirmed information |
| FR-002 | The system shall accept a customer's name, email address, and requested seat count when creating a reservation. | Capture the information specified in the brief. | Must | Brief: Confirmed information |
| FR-003 | The system shall prevent a reservation from exceeding the workshop's remaining capacity. | Avoid overbooking. | Must | Brief: Confirmed information |
| FR-004 | The system shall send a confirmation email after a reservation succeeds. | Confirm the reservation to the customer. | Must | Brief: Confirmed information |
| FR-005 | The system shall let staff view reservations grouped by workshop. | Support workshop operations. | Must | Brief: Confirmed information |

## Non-functional Requirements

| ID | Quality attribute | Measurable requirement | Source |
|---|---|---|---|
| NFR-001 | Privacy | Retention period and handling of customer contact details must be decided before release. | Open question in brief; not yet a measurable requirement |

## Acceptance Criteria

- Given a workshop with remaining seats, when a customer submits a reservation within that capacity, then the system records the reservation and sends a confirmation email.
- Given a workshop with remaining seats, when a customer requests more seats than are available, then the system rejects the reservation and does not reduce capacity.
- Given a workshop, when an authorized staff member views its reservations, then the system shows the recorded reservations for that workshop.

## Assumptions and Constraints

### Assumptions

- The system can identify an authorized staff member. The brief requests staff access but does not define authentication.
- A reservation is for one workshop. The brief does not describe multi-workshop bookings.

### Constraints

- Payment, cancellation, data retention, and staff editing remain undecided.

## Open Questions

- Can customers cancel a reservation online? Who owns this decision?
- Is payment required during booking? Who owns this decision?
- How long are customer names and email addresses retained? What policy governs this?
- Can staff edit a reservation after creation? What audit history is required?
- What authentication and authorization are required for staff access?
