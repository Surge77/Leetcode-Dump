# SDLC Models

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** service

## One-Minute Answer

The **software development life cycle (SDLC)** is the set of phases a product goes through: **requirements**
(what to build), **design** (how), **implementation** (code), **testing** (does it work), **deployment** (release it)
and **maintenance** (fix and evolve it). **Models** differ in how those phases are ordered and repeated. **Waterfall**
runs them once, in sequence, with sign-off between phases: simple and documented, but late feedback and costly change.
The **V-model** pairs each development phase with a testing phase. **Iterative/incremental** models build the product in
pieces, and the **spiral** model adds explicit risk analysis per cycle. **Agile** delivers working software in short
iterations with continuous feedback, and is what most teams use today, often with **DevOps** practices that automate
building, testing and deploying.

## Core Idea

```mermaid
flowchart LR
    R["Requirements"] --> D["Design"] --> I["Implementation"] --> T["Testing"] --> Dep["Deployment"] --> M["Maintenance"]
```

Waterfall walks this line once. Iterative and Agile models walk a short version of it every few weeks.

## Details

### The models compared

| Model | How it works | Strengths | Weaknesses | Fits |
|---|---|---|---|---|
| Waterfall | Each phase finishes before the next starts | Simple, predictable, well documented | Feedback arrives late; changing requirements is expensive | Fixed, well-understood requirements; regulated contracts |
| V-model | Waterfall where each phase has a matching test level (requirements ↔ acceptance tests, design ↔ integration tests, code ↔ unit tests) | Testing planned early; traceability | Still rigid | Safety-critical systems (medical, automotive) |
| Iterative / incremental | Build a basic version, then add features in increments | Early working software, feedback each increment | Architecture can erode without care | Large products with evolving scope |
| Spiral | Repeated cycles of planning, risk analysis, engineering and evaluation | Explicit risk management | Complex, expensive | Large, high-risk projects |
| Prototyping | Build a throwaway prototype to clarify requirements | Reduces requirement misunderstandings | Prototypes get shipped by accident | Unclear UI or requirements |
| Agile (Scrum, Kanban) | Frequent delivery of working software with continuous feedback: Scrum in fixed short sprints, Kanban as a continuous flow | Adapts to change, fast feedback | Needs an engaged customer and discipline; less upfront documentation | Most product development today |

### Phases in a little more detail

* **Requirements:** functional (what the system does) and non-functional (performance, security, availability);
  captured as a software requirements specification (SRS) in waterfall, or user stories in Agile.
* **Design:** high-level architecture (components, data flow, technology choices) and low-level design (classes,
  APIs, database schema).
* **Implementation:** coding to standards, with code review.
* **Testing:** unit, integration, system and acceptance testing (see [Software Testing](03_Testing.md)).
* **Deployment:** release to production, ideally automated ([CI/CD](05_CI_CD_and_Docker.md)).
* **Maintenance:** corrective (bugs), adaptive (new environments), perfective (improvements), preventive (refactoring).

### Cost of change

The later a defect is found, the more it costs to fix, because more work has been built on top of it: a requirement
misunderstanding found in production means redesigning, recoding, retesting and redeploying. That observation motivates
the V-model's early test planning, Agile's short feedback loops and "shift-left" testing.

### DevOps in one paragraph

DevOps joins development and operations: the team that builds a service also runs it, and the path from commit to
production is automated (continuous integration, continuous delivery, infrastructure as code, monitoring). It is a
culture and set of practices that make Agile's frequent releases safe, measured by deployment frequency, lead time for
changes, change failure rate and time to restore service (the DORA metrics).

## Interview Questions

### Q: What is the SDLC, and what are its phases?

The SDLC is the structured process for building software from idea to retirement: requirements gathering and analysis,
design, implementation, testing, deployment and maintenance. Models such as Waterfall and Agile organize these phases
differently, but every project does all of them in some form.

*Follow-ups:* which phase is most often underestimated (requirements: unclear requirements cause the most expensive
rework; and maintenance, which dominates a system's lifetime cost).

### Q: Waterfall vs Agile?

Waterfall completes each phase fully before the next, with documents and sign-offs, so it is predictable when
requirements are stable but slow to react, and users see the product only at the end. Agile builds in short iterations,
delivering working software every few weeks and adjusting the plan from feedback, which handles changing requirements
but needs close customer involvement and discipline. Many real teams use hybrids.

*Follow-ups:* when would you still choose Waterfall (fixed-scope, fixed-price contracts, or regulated environments that
require phase documentation).

### Q: Explain the V-model.

It is a Waterfall variant where each development phase on the left of a "V" has a corresponding testing phase on the
right: requirements are verified by acceptance tests, system design by system tests, architecture by integration tests,
and module design by unit tests. Test cases are designed while each development phase happens, so testing is planned
early and every requirement is traceable to a test.

*Follow-ups:* verification vs validation (verification: are we building the product right, against the spec;
validation: are we building the right product, for the user).

### Q: What is the spiral model?

An iterative, risk-driven model: each loop of the spiral plans objectives, identifies and resolves the biggest risks
(often with prototypes), develops and tests the next version, and reviews with stakeholders before the next loop. It
suits large, expensive, high-risk projects where early risk reduction matters more than process simplicity.

*Follow-ups:* what is risk analysis in practice (listing technical, schedule and requirement risks, and building the
smallest experiment that retires each).

## Gotchas

* "Agile means no planning or documentation" is wrong; it means just enough, revisited often.
* The V-model is not "testing at the end"; test design happens alongside development.
* Saying one model is always best is a red flag; tie the choice to requirement stability, risk and the customer.

## Where I Used It

My Dream Monks internship runs Agile-style. Work arrives as numbered tickets with named assigners and review states,
and requirements are clarified iteratively, which is the kind of SDLC practice enterprise interviewers ask about.

## Related

* [Software Engineering index](README.md)
* Next: [Agile and Scrum](02_Agile_and_Scrum.md)
* [Software Testing](03_Testing.md)

## Sources

Ian Sommerville, *Software Engineering* (10th ed.), ch. 2 (software processes: waterfall, incremental, integration and
configuration) and ch. 3 (agile software development). Pressman and Maxim, *Software Engineering: A Practitioner's
Approach* (9th ed.), ch. 2-4. Boehm, "A Spiral Model of Software Development and Enhancement" (1988). DORA, "Accelerate
State of DevOps" reports.
