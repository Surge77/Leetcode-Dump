# CI/CD, Docker and Deployment

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** both

## One-Minute Answer

**Continuous integration (CI)** means every push is automatically built and tested (lint, type check, unit and
integration tests) so problems surface within minutes and `main` stays healthy. **Continuous delivery** keeps every
passing build releasable with an automated path to production; **continuous deployment** goes further and releases every
passing change automatically. Pipelines are defined as code (GitHub Actions, GitLab CI, Jenkins). **Docker** packages an
application with its runtime and dependencies into an **image**, built from a **Dockerfile** in layers; a **container**
is a running instance, isolated with Linux namespaces and cgroups but sharing the host kernel, so it is far lighter than
a virtual machine. Safe releases use **rolling**, **blue-green** or **canary** deployments, health checks, and quick
rollback; configuration and secrets come from the environment, never the image.

## Core Idea

```mermaid
flowchart LR
    P["git push / PR"] --> B["Build"] --> T["Lint, type check, tests"] --> I["Build image, scan"] --> R["Push to registry"]
    R --> S["Deploy to staging, smoke tests"] --> Prod["Deploy to production (canary / rolling)"] --> M["Monitor, roll back if bad"]
```

## Details

### A pipeline and a Dockerfile (shown, not run)

```text
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: "21", cache: maven }
      - run: ./mvnw -B verify            # compile, unit + integration tests, coverage gate
```

```text
# Dockerfile: multi-stage build keeps the final image small
FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY pom.xml mvnw ./
COPY .mvn .mvn
RUN ./mvnw -B dependency:go-offline       # cached layer: re-runs only when the pom changes
COPY src src
RUN ./mvnw -B package -DskipTests        # assumes <finalName>app</finalName> in the pom, so the jar is target/app.jar

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/target/app.jar app.jar
USER 1000                                 # do not run as root
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

Layer order matters: put rarely changing steps (dependencies) before frequently changing ones (source code), so builds
reuse the cache.

### Release strategies, simulated

```python
import random


def canary(new_error_rate, old_error_rate=0.01, steps=(1, 5, 25, 50, 100), tolerance=0.005, requests=20_000, seed=3):
    """Shift traffic to the new version in steps; roll back as soon as its error rate looks worse."""
    rng = random.Random(seed)
    for pct in steps:
        new_reqs = requests * pct // 100
        errors = sum(rng.random() < new_error_rate for _ in range(new_reqs))
        if new_reqs and errors / new_reqs > old_error_rate + tolerance:
            return f"rolled back at {pct}%"
    return "fully rolled out"


assert canary(new_error_rate=0.01) == "fully rolled out"            # healthy release
assert canary(new_error_rate=0.20) == "rolled back at 1%"           # a bad release hurts only 1% of users
```

| Strategy | How | Rollback | Cost |
|---|---|---|---|
| Recreate | Stop old, start new | Redeploy old | Downtime |
| Rolling | Replace instances a few at a time | Roll forward or back gradually | Old and new run together briefly; both must be compatible |
| Blue-green | Run the new version beside the old; switch traffic at once | Switch back instantly | Double capacity during the switch |
| Canary | Send a small share of traffic to the new version, watch metrics, increase | Route all traffic back | Needs good metrics and traffic splitting |
| Feature flags | Deploy code dark; turn features on per user or percentage | Turn the flag off | Flag management and cleanup |

### Containers vs virtual machines

| | Container | Virtual machine |
|---|---|---|
| Isolation | Process-level: namespaces (process, network, mount) and cgroups (CPU, memory limits) | Full hardware virtualization with its own kernel |
| Kernel | Shared with the host | Own guest OS kernel |
| Size and start time | Megabytes, starts in seconds or less | Gigabytes, starts in tens of seconds |
| Security boundary | Weaker (kernel shared) | Stronger |

**Docker Compose** runs multi-container apps locally (app + database + Redis); **Kubernetes** orchestrates containers
across machines: scheduling, scaling, self-healing, rolling updates, service discovery.

## Interview Questions

### Q: What is CI/CD, and why does it matter?

Continuous integration automatically builds and tests every change so integration problems are found within minutes,
while they are small and fresh. Continuous delivery keeps the main branch always releasable through an automated
pipeline to staging and production; continuous deployment releases every passing change automatically. Together they
make releases small, frequent, repeatable and low-risk, instead of rare and stressful.

*Follow-ups:* what belongs in a CI pipeline (build, lint, type check, unit and integration tests, coverage gate,
security and dependency scans, image build).

### Q: What is Docker, and how does a container differ from a virtual machine?

Docker packages an application and everything it needs into an image that runs the same way on any host with a
container runtime. A container is an isolated process on the host kernel (namespaces for isolation, cgroups for
resource limits), so it is lightweight and starts quickly. A virtual machine emulates hardware and runs a complete guest
operating system with its own kernel: heavier and slower, but with stronger isolation.

*Follow-ups:* image vs container (the image is the read-only template built from layers; a container is a running
instance with a writable layer).

### Q: How would you deploy without downtime, and roll back safely?

Run several instances behind a load balancer and replace them gradually (rolling) or stand up a full new copy and
switch traffic (blue-green), with health checks gating each step; or send a small canary share of traffic first and
watch error rates and latency. Keep database migrations backward compatible (expand, migrate, then contract) so old and
new versions can run together, and make rollback a single automated action.

*Follow-ups:* why must migrations be backward compatible (during a rolling deploy both versions read the same database).

### Q: How do you keep a Docker image small and secure?

Use a multi-stage build so build tools stay out of the final image, start from a minimal base (a JRE or distroless image
instead of a full JDK and OS), order layers for caching, add a `.dockerignore`, run as a non-root user, pin base image
versions, scan for vulnerabilities, and never bake secrets into the image (pass them at runtime).

*Follow-ups:* why not `latest` tags (builds are not reproducible and can change under you).

## Gotchas

* Secrets in Dockerfiles or images can be read by anyone who can pull the image, even if deleted in a later layer.
* A container's writable layer survives `docker restart` but is lost when the container is removed or replaced (every
  redeploy); keep data in volumes or external storage.
* A green pipeline with no meaningful tests gives false confidence.
* Deploying on Friday evening without rollback automation is a process bug, not bad luck.

## Where I Used It

My projects all run CI on GitHub Actions:
* [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) is containerized with Docker, with an 80% JaCoCo gate.
* [CollabBoard](https://github.com/Surge77/collabboard) and [DevTrends](https://github.com/Surge77/DevTrends) deploy on
  Vercel with tests in CI.
* This repository's CI runs the tests on two Python versions, a type check and a strict docs build.

## Related

* [Software Engineering index](README.md)
* Previous: [Git and Code Review](04_Git_and_Code_Review.md)
* Next: [Linux Basics for Developers](06_Linux_Basics.md)
* [System Design: Scaling and Load Balancing](../System_Design/02_Scaling_and_Load_Balancing.md)

## Sources

Humble and Farley, *Continuous Delivery* (2010). Forsgren, Humble and Kim, *Accelerate* (2018). Docker documentation,
"Best practices for writing Dockerfiles" and "Multi-stage builds". Kubernetes documentation, "Deployments" (rolling
updates). Martin Fowler, "BlueGreenDeployment" and "CanaryRelease".
