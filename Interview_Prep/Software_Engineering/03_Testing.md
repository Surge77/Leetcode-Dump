# Software Testing

**Subject:** Software Engineering Practices · **Status:** Draft · **Asked by:** both

## One-Minute Answer

Testing checks that software does what it should and keeps doing so as it changes. By **level**: **unit tests**
check one function or class in isolation, fast and many; **integration tests** check components together (code plus a
real database or API); **system/end-to-end tests** drive the whole application like a user; **acceptance tests** confirm
it meets requirements. The **test pyramid** says to have many unit tests, fewer integration tests and few end-to-end
tests. By **purpose**: functional vs non-functional (performance, security, usability); **regression** tests catch old
bugs coming back; **smoke** tests check the build works at all. **Black-box** tests use only the specification
(equivalence classes, boundary values); **white-box** tests use the code's structure (branch coverage). **TDD** writes a
failing test first, then the code, then refactors. **Mocks** and fakes replace slow or external dependencies.

## Core Idea

```text
              /\
             /E2E\          few: slow, brittle, realistic (Playwright, Selenium)
            /------\
           /integration\    some: real DB/HTTP in containers (Testcontainers, WireMock)
          /--------------\
         /      unit      \ many: milliseconds each, no I/O (JUnit, pytest)
        --------------------
```

## Details

### Unit tests, boundaries and a mock, checked

```python
import os
import unittest
from unittest import mock


def shipping_fee(total_paise):
    """Free shipping from 500 rupees; otherwise 40 rupees. Amounts in paise."""
    if total_paise < 0:
        raise ValueError("negative total")
    return 0 if total_paise >= 50_000 else 4_000


class ShippingFeeTest(unittest.TestCase):
    def test_boundaries(self):                                    # boundary value analysis around 500.00
        self.assertEqual(shipping_fee(49_999), 4_000)
        self.assertEqual(shipping_fee(50_000), 0)
        self.assertEqual(shipping_fee(50_001), 0)

    def test_equivalence_classes(self):                           # one value per class is enough
        self.assertEqual(shipping_fee(0), 4_000)                  # valid, below threshold
        self.assertEqual(shipping_fee(1_00_000), 0)               # valid, above threshold
        with self.assertRaises(ValueError):                       # invalid class
            shipping_fee(-1)


def notify_if_shipped(order, sms_client):
    if order["status"] == "shipped":
        sms_client.send(order["phone"], f"Order {order['id']} has shipped")
        return True
    return False


class NotifyTest(unittest.TestCase):
    def test_sends_sms_only_when_shipped(self):
        sms = mock.Mock()                                         # no real SMS sent in a unit test
        self.assertTrue(notify_if_shipped({"id": "A17", "status": "shipped", "phone": "+91000"}, sms))
        sms.send.assert_called_once_with("+91000", "Order A17 has shipped")
        sms.reset_mock()
        self.assertFalse(notify_if_shipped({"id": "A18", "status": "packed", "phone": "+91000"}, sms))
        sms.send.assert_not_called()


suite = unittest.TestSuite()
for case in (ShippingFeeTest, NotifyTest):
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(case))
with open(os.devnull, "w") as quiet:
    outcome = unittest.TextTestRunner(stream=quiet, verbosity=0).run(suite)
assert outcome.wasSuccessful() and outcome.testsRun == 3
```

### Test levels and types

| Level / type | Scope | Who / when | Example |
|---|---|---|---|
| Unit | One function or class, dependencies faked | Developers, on every change | `shipping_fee` above |
| Integration | Several components, real infrastructure | Developers, in CI | Repository + real PostgreSQL in a container |
| System / end-to-end | The whole deployed app through its UI or API | QA and CI, before release | Playwright: log in, add to cart, pay |
| Acceptance (UAT) | Meets the business requirement | Product owner or users | "Pharmacist sees recall alert at billing" |
| Regression | Previously working behaviour | Automated suite on every change | Re-run all tests |
| Smoke / sanity | Is the build alive? / did this fix work? | After deploy / after a fix | Health check, log in |
| Performance, load, stress | Speed and capacity | Before launch, periodically | 10,000 requests per second for 10 minutes |
| Security | Vulnerabilities | Specialists and scanners | SQL injection, auth bypass |

### Techniques

* **Black-box:** equivalence partitioning (one test per class of inputs), boundary value analysis (just below, at, just
  above each limit), decision tables, state transitions.
* **White-box:** statement, branch and path coverage; aim for meaningful coverage (critical logic fully covered), not a
  number for its own sake.
* **Test doubles:** a **stub** returns canned answers, a **mock** also verifies how it was called, a **fake** is a
  lightweight working implementation (an in-memory repository), a **spy** records calls to a real object.
* **TDD:** red (write a failing test), green (simplest code to pass), refactor (clean up with tests as a safety net).
  It drives design toward small, testable units.
* **Good tests** are fast, independent, repeatable, self-checking and readable (Arrange-Act-Assert); they test behaviour,
  not implementation details.

## Interview Questions

### Q: Unit vs integration vs end-to-end tests?

Unit tests check a single unit with its dependencies replaced, run in milliseconds, and pinpoint failures. Integration
tests check that components work together with real infrastructure such as a database or message broker, catching
wiring, query and configuration errors. End-to-end tests exercise the whole system as a user would; they are the most
realistic but slow and brittle, so keep them few and focused on critical journeys.

*Follow-ups:* what is the test pyramid (many unit, fewer integration, fewest end-to-end tests).

### Q: What is TDD, and what are its benefits?

Test-driven development writes a small failing test for the next bit of behaviour, writes just enough code to pass it,
then refactors, in short cycles. Benefits: every line has a test, designs become modular because code must be testable,
requirements are clarified up front, and refactoring is safe. Costs: slower at first, and tests can over-fit the
implementation if written poorly.

*Follow-ups:* TDD vs BDD (BDD writes behaviour specifications in business language, often Given-When-Then, shared with
non-developers).

### Q: What are mocks and stubs, and when should you use them?

Both replace real dependencies in tests. A stub returns predefined data so the code under test can run (a payment
gateway that always approves). A mock additionally records and verifies interactions (assert the SMS client was called
once with this message). Use them for slow, non-deterministic or external dependencies; prefer real implementations or
fakes for things you own, because heavy mocking couples tests to implementation details.

*Follow-ups:* why are tests with many mocks brittle (any refactor that changes call patterns breaks them even if
behaviour is unchanged).

### Q: Explain black-box and white-box testing, with boundary value analysis.

Black-box testing designs cases from the specification without looking at code: for "free shipping at 500 or more",
equivalence classes are below 500, at or above 500, and invalid negatives; boundary value analysis tests 499.99, 500 and
500.01 because off-by-one errors cluster at limits. White-box testing designs cases from the code's structure to cover
branches and paths.

*Follow-ups:* what does 100% line coverage not guarantee (correct behaviour, untested input combinations, or missing
code paths).

## Gotchas

* Coverage is a measure of what ran, not of what was checked; assertions matter.
* Tests that depend on time, randomness, order or the network become flaky; control them.
* Testing private methods directly couples tests to implementation; test through the public behaviour.
* Severity (impact on the system) and priority (urgency to fix) of a bug are different.

## Where I Used It

Testing is how I build:
* [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot) has 104 Testcontainers and WireMock tests behind an
  80% coverage gate.
* [CollabBoard](https://github.com/Surge77/collabboard) has 100+ Vitest and Playwright tests.
* [DevTrends](https://github.com/Surge77/DevTrends) has 277 unit tests in CI.
* The Dream Monks CRM sync has 138 Jest tests.

## Related

* [Software Engineering index](README.md)
* Previous: [Agile and Scrum](02_Agile_and_Scrum.md)
* Next: [Git and Code Review](04_Git_and_Code_Review.md)

## Sources

Glenford Myers et al., *The Art of Software Testing* (3rd ed.): equivalence partitioning, boundary value analysis,
white-box coverage. Kent Beck, *Test-Driven Development: By Example*. Martin Fowler, "TestPyramid" and "Mocks Aren't
Stubs". ISTQB Certified Tester Foundation Level syllabus (test levels and types). Python documentation, `unittest` and
`unittest.mock`.
