# VertexCloud • fictional pilot — discovery-to-demo report

Mode: fixture | Status: complete
Generated: 2026-12-29T09:51:05+00:00

**Prototype only. No customer integrations or production security certification.**

## Discovery Analyst

Manual multi-system verification and delayed onboarding are the validated interview themes.

- **G1** Reduce manual cross-system verification effort | Recorded verification minutes per eligible case; target TBD | Sources: L0003, L0004, L0008

- **G2** Improve onboarding visibility and exception ownership | Share of cases with current status, owner and update log; target TBD | Sources: L0008

- **G3** Reduce onboarding cycle time | Completed onboarding mean cycle time, toward 7 days | Sources: L0006, L0009

- **Workload** (evidence): 88 of 120 cases needed verification (73.3%); 77 recorded hours across 210 timed activities. | Goals: G1 | Sources: L0002, L0003, L0004

- **Logging gap** (evidence): 22/232 activities lack duration (9.5%); 15 customers affected. Cause unknown. | Goals: G1, G2 | Sources: L0004, L0010

- **Delay** (evidence): 12.5 days against 7-day target; handover stage exceeds its target by 2.4 days. | Goals: G3 | Sources: L0006

Open questions:

- What causes missing durations?

- Can we obtain 90 days of stage timestamps and case logs?

- Which teams own handover?

## Business Analyst

Prioritize case visibility and an exception work queue. Confirm baselines before making savings commitments.

- **Observed labor cost** (evidence): 4,620 min ÷ 60 × €42 = €3,234 recorded labor cost. Excludes untimed activities. | Goals: G1 | Sources: L0004

- **Financial impact** (evidence): €1,500 service credits; €36,000 pending/deferred invoice amounts are not proven lost revenue. | Goals: G3 | Sources: L0007

- **MVP requirements** (proposal): Search cases, filter by status, show case details/owner and update synthetic status. Acceptance: four controls work; no real system writes. | Goals: G1, G2 | Sources: L0003, L0008

- **Pilot metric plan** (proposal): Measure median verification minutes per eligible case, ownership coverage and completed cycle time over comparable cohorts; request 90 days for baseline. | Goals: G1, G2, G3 | Sources: L0004, L0006, L0009, L0010

Open questions:

- Confirm KPI targets with customer; determine costs and missing data.

## UX/UI Designer

Case management workspace prioritizes operational visibility.

- **Operator journey** (proposal): Search for a case → review status, owner and exception → update status → review current list. | Goals: G1, G2 | Sources: L0003, L0008

- **Prototype layout** (proposal): Accessible status badges, search field and filter, clear detail view, visible synthetic-data notice. | Goals: G2 | Sources: L0008

## Solutions Architect

Use a local synthetic records prototype. No live integrations and no AI required for the initial workflow.

- **Technical approach** (proposal): Deterministic searchable table and local state changes; future adapters require API access, identity, permissions and event audit design. | Goals: G1, G2 | Sources: L0003, L0010

- **Feasibility and AI decision** (proposal): Rules and workflow controls are sufficient for this proof of concept; assess AI only if a validated unstructured-data need emerges. | Goals: G1, G2 | Sources: L0008, L0010

- **Security boundary** (proposal): No real credentials, production data or network requests in prototype. | Goals: G2 | Sources: L0010

## Full-Stack Engineer

Clickable onboarding work queue using synthetic cases.

- **Prototype delivered** (proposal): Search, filter, inspect and change status on sample records. State is session-only; not connected to customer systems. | Goals: G1, G2 | Sources: L0008, L0010

## QA & Security Reviewer

Prototype controls are checked against the schema and deterministic logic. Production security is not certified.

- **Functional test scope** (proposal): Verify search, status filter, details and synthetic state update; see runtime test results. | Goals: G1, G2 | Sources: L0008, L0010

- **Risk register** (proposal): Missing system access, authorization, logging quality and baseline data remain unresolved. No production security claims. | Goals: G1, G2, G3 | Sources: L0004, L0010

## Solutions Consultant

Leadership demo: use the prototype to test whether shared visibility can reduce unnecessary verification.

- **Opening** (evidence): 88/120 cases required manual verification; recorded labor €3,234; 12.5-day mean versus 7-day target. | Goals: G1, G3 | Sources: L0002, L0003, L0004, L0006

- **Live demonstration** (proposal): Search sample record ON-001, inspect exception and owner, change its status, then filter the work queue. | Goals: G1, G2 | Sources: L0008

- **Commercial rationale** (evidence): Show observed service credits separately from deferred invoices; do not claim a realized ROI. | Goals: G3 | Sources: L0007

- **One-month pilot proposal** (proposal): Agree pilot owner, baseline and success metrics; authorize data access separately; compare measured results before any paid continuation. | Goals: G1, G2, G3 | Sources: L0009, L0010

Open questions:

- Leadership decision: approve a scoped pilot?

- Who owns security, data access and baseline validation?

## Deterministic prototype checks

- PASS: Schema / allowed states

- PASS: Search finds matching record

- PASS: Status filter matches selected state

- PASS: Detail maps columns correctly

- PASS: Status edit changes only synthetic record

## Governance log

- 2026-12-29T09:51:05+00:00 CREATED: Synthetic pilot

- 2026-12-29T09:51:05+00:00 LEADER_PASS: Discovery Analyst: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 HUMAN_GATE: Validate the customer's problems and goals

- 2026-12-29T09:51:05+00:00 PM_APPROVED: discovery: Synthetic pilot test approval

- 2026-12-29T09:51:05+00:00 LEADER_PASS: Business Analyst: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 HUMAN_GATE: Approve the proposed MVP scope and business case

- 2026-12-29T09:51:05+00:00 PM_APPROVED: business: Synthetic pilot test approval

- 2026-12-29T09:51:05+00:00 LEADER_PASS: UX/UI Designer: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 LEADER_PASS: Solutions Architect: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 HUMAN_GATE: Approve prototype construction and any AI capability

- 2026-12-29T09:51:05+00:00 PM_APPROVED: architecture: Synthetic pilot test approval

- 2026-12-29T09:51:05+00:00 LEADER_PASS: Full-Stack Engineer: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 SKIPPED: AI Engineer: AI not approved or not needed

- 2026-12-29T09:51:05+00:00 LEADER_PASS: QA & Security Reviewer: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 LEADER_PASS: Solutions Consultant: Synthetic fixture review: structured checks passed; no independent live model review.

- 2026-12-29T09:51:05+00:00 HUMAN_GATE: Approve the final leadership demo

- 2026-12-29T09:51:05+00:00 PM_APPROVED: consultant: Synthetic pilot test approval

- 2026-12-29T09:51:05+00:00 COMPLETE: Human approved leadership demo; nothing deployed or sent

## Evidence register (private; do not share without permission)

- L0001: Fictional training interview; all figures and names are synthetic.

- L0002: Sarah, Head of Operations: Over the last 30 days we handled 120 onboarding cases. 96 were completed and 24 remain in progress.

- L0003: Sarah: 88 cases required manual cross-system verification. Our work spans Salesforce, Jira, Slack, email and the customer platform.

- L0004: Sarah: We found 232 verification activities, 210 with durations. Their total recorded duration was 4,620 minutes. The blended staff cost is €42 per hour. The remaining 22 activities have no recorded duration, affecting 15 customers.

- L0005: Sarah: Of the 88 manual verification cases, 40 were low severity, 33 medium and 15 high.

- L0006: Sarah: Our target onboarding time is seven days. The completed cases averaged 12.5 days. The largest observed deviation from the stage target was handover, 2.4 days above target.

- L0007: Sarah: Delays led to €1,500 in service credits. €36,000 in invoice amounts are pending or deferred; that is not proven lost revenue.

- L0008: Sarah: Our immediate goal is to decrease manual verification effort and improve onboarding visibility. We need clear ownership of exceptions and an auditable record of updates.

- L0009: Sarah: We also want to reduce onboarding cycle time toward seven days. We have not agreed a verification-time target yet.

- L0010: Sarah: We have not established the root cause of missing time logs. We need 90 days of source data before estimating recurring annual savings. No production system access or live integrations have been approved.
