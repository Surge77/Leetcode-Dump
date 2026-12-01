# Agile and Scrum

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** service

## One-Minute Answer

**Agile** is a set of values (from the 2001 Agile Manifesto) that favour individuals and interactions, working
software, customer collaboration and responding to change, delivered through short iterations and continuous feedback.
**Scrum** is the most common Agile framework: work happens in fixed **sprints** (usually two weeks); the **Product
Owner** owns and orders the **product backlog**; the **Scrum Master** coaches the process and removes impediments; the
**developers** self-organize to deliver a potentially shippable **increment** each sprint. The events are **sprint
planning**, the **daily scrum** (15 minutes), the **sprint review** (demo to stakeholders) and the **retrospective**
(improve how the team works). Work is commonly written as **user stories** with acceptance criteria and estimated in
**story points** (popular practices, not required by the Scrum Guide); **Kanban** is the alternative that limits work in progress on a continuous flow instead of sprints.

## Core Idea

```mermaid
flowchart LR
    PB["Product backlog (ordered by PO)"] --> SP["Sprint planning"] --> SB["Sprint backlog + sprint goal"]
    SB --> D["Daily scrum, every day for 1-4 weeks"] --> INC["Increment meeting the Definition of Done"]
    INC --> REV["Sprint review (demo, feedback)"] --> RET["Retrospective (improve)"] --> SP
```

## Details

### Roles, events and artifacts

| Kind | Name | Purpose |
|---|---|---|
| Role | Product Owner | Maximizes value: owns, orders and explains the product backlog; accepts work |
| Role | Scrum Master | Coaches Scrum, facilitates events, removes impediments; not a project manager |
| Role | Developers | Cross-functional team that plans and builds the increment |
| Event | Sprint planning | Choose the sprint goal and the backlog items to deliver, and plan how |
| Event | Daily scrum | 15 minutes: progress toward the goal, plan for the next day, blockers |
| Event | Sprint review | Demo the increment to stakeholders; adapt the backlog |
| Event | Sprint retrospective | Inspect how the team worked; pick improvements |
| Artifact | Product backlog | Ordered list of everything the product might need |
| Artifact | Sprint backlog | The sprint goal, selected items and the plan to deliver them |
| Artifact | Increment | The usable result, meeting the Definition of Done |

**Backlog refinement** (grooming) is ongoing: splitting, clarifying and estimating upcoming items.

### User stories and estimation

* **User story:** "As a *pharmacist*, I want *to see drug-recall alerts*, so that *I stop selling affected batches*."
* **Acceptance criteria** make it testable: "Given a recalled batch, when it is scanned at billing, then a blocking
  alert appears." (Given-When-Then is the BDD style.)
* **INVEST:** good stories are Independent, Negotiable, Valuable, Estimable, Small, Testable.
* **Definition of Ready / Done:** shared checklists for when a story can start (clear, estimated) and when it is
  finished (coded, reviewed, tested, documented, deployed to staging).
* **Story points** estimate relative effort and complexity (often Fibonacci: 1, 2, 3, 5, 8, 13), typically through
  **planning poker** so the team discusses disagreements. **Velocity** (points completed per sprint) helps forecast;
  it is not a productivity score to compare teams.
* **Burndown chart:** remaining work against time in the sprint.

### Scrum vs Kanban

| | Scrum | Kanban |
|---|---|---|
| Cadence | Fixed-length sprints | Continuous flow |
| Roles | Product Owner, Scrum Master, developers | None prescribed |
| Change during the cycle | The Sprint Goal is protected; scope can be renegotiated with the Product Owner as the team learns | Any time, when capacity frees |
| Key commitment or limit | The Sprint Goal | Work-in-progress (WIP) limit per column |
| Metrics | Velocity, burndown | Lead time, cycle time, throughput |
| Fits | Product feature development | Support, operations, maintenance queues |

## Interview Questions

### Q: What are the Agile values and principles in practice?

The Manifesto values individuals and interactions over processes and tools, working software over comprehensive
documentation, customer collaboration over contract negotiation, and responding to change over following a plan. In
practice: deliver small working increments frequently, get feedback from real users early, keep the team
self-organizing, welcome changing requirements, measure progress by working software, and reflect regularly to improve.

*Follow-ups:* does Agile mean no documentation (no: the items on the right still have value, just less than those on
the left).

### Q: Explain the Scrum roles and ceremonies.

The Product Owner decides what to build and in what order; the Scrum Master makes the process work and removes blockers;
the developers decide how to build it. Each sprint starts with planning (goal and scope), holds a daily 15-minute scrum,
ends with a review (demo for feedback) and a retrospective (process improvements). The product backlog, sprint backlog
and increment are the artifacts.

*Follow-ups:* who attends the daily scrum, and what is it not (the developers; it is not a status report to a manager).

### Q: What are story points, and why not estimate in hours?

Story points measure the relative size of work, combining effort, complexity and uncertainty, compared with reference
stories the team knows. Relative estimates are faster and more consistent than hours, absorb differences in individual
speed, and, with velocity, still support forecasting. Hours invite false precision and turn estimates into commitments.

*Follow-ups:* what is planning poker (everyone reveals an estimate at once; the highest and lowest explain, then the team
re-estimates, surfacing hidden assumptions).

### Q: Scrum vs Kanban?

Scrum works in fixed sprints with defined roles and events, committing to a Sprint Goal that stays fixed during
the sprint. Kanban visualizes work on a board and limits work in progress per stage, pulling new work as capacity frees,
with no sprints or required roles. Scrum suits planned product development; Kanban suits interrupt-driven work such as
support or operations.

*Follow-ups:* what is "Scrumban" (Scrum's cadence with Kanban's WIP limits and flow metrics).

## Gotchas

* The Scrum Master is not the team's boss or the project manager.
* Velocity is team-specific; comparing teams' velocities or using it as a target corrupts estimates.
* A sprint that ends without a usable, tested increment is "mini-waterfall", not Scrum.
* Daily stand-ups that become problem-solving sessions run long; take details offline.

## Where I Used It

My Dream Monks internship works this way. Tasks arrive as numbered tickets with an assigner and a review state, scope is
clarified iteratively with the lead, and finished work goes through review before it is accepted.

## Related

* [Software Engineering index](README.md)
* Previous: [SDLC Models](01_SDLC_Models.md)
* Next: [Software Testing](03_Testing.md)

## Sources

Beck et al., "Manifesto for Agile Software Development" and its twelve principles (2001). Schwaber and Sutherland, *The
Scrum Guide* (2020). Mike Cohn, *User Stories Applied* (2004) and *Agile Estimating and Planning* (2005). David Anderson,
*Kanban: Successful Evolutionary Change for Your Technology Business* (2010).
