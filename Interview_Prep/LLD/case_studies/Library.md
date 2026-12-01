# Case Study: Library Management

**Subject:** Low-Level Design and Machine Coding · **Status:** Draft · **Asked by:** service

## One-Minute Answer

Separate the **catalogue** from the **physical copies**: a `Book` (ISBN, title, authors) has many `BookCopy`s (barcode,
status), and loans attach to a copy. Members borrow copies subject to **rules** (a maximum number of active loans, no
borrowing with unpaid fines), each `Loan` has a due date, and returning late creates a **fine** computed by a pluggable
**fine policy**. When all copies are out, members can **reserve** the title; on return, the copy is held for the first
member in the **reservation queue**, who is **notified** (Observer). Search by title, author or ISBN uses indexes kept
alongside the catalogue. Inject the clock for due dates. This is a favourite "OOP modelling" question at service
companies as much as a machine-coding one.

## Core Idea

```mermaid
classDiagram
    Library --> Book : catalogue
    Book "1" --> "*" BookCopy
    Member "1" --> "*" Loan
    Loan --> BookCopy
    Library --> FinePolicy
    Library --> Notifier
    Book --> "queue" Member : reservations
```

## Details

### Java solution

```java
import java.util.*;
import java.util.function.Consumer;
import java.util.function.LongSupplier;

enum CopyStatus { AVAILABLE, ON_LOAN, ON_HOLD }
final class Book {
    final String isbn, title, author;
    final List<BookCopy> copies = new ArrayList<>();
    final Deque<String> reservations = new ArrayDeque<>();
    Book(String isbn, String title, String author) { this.isbn = isbn; this.title = title; this.author = author; }
}
final class BookCopy {
    final String barcode; final Book book; CopyStatus status = CopyStatus.AVAILABLE; String heldFor;
    BookCopy(String barcode, Book book) { this.barcode = barcode; this.book = book; }
}
record Loan(String member, BookCopy copy, long dueDay) {}
interface FinePolicy { long fine(long daysLate); }

final class Library {
    static final int MAX_LOANS = 2, LOAN_DAYS = 14;
    private final Map<String, Book> byIsbn = new HashMap<>();
    private final Map<String, BookCopy> byBarcode = new HashMap<>();
    private final Map<String, List<Loan>> loans = new HashMap<>();
    final Map<String, Long> fines = new HashMap<>();
    private final FinePolicy finePolicy;
    private final Consumer<String> notifier;                      // Observer: email/SMS in real life
    private final LongSupplier today;

    Library(FinePolicy finePolicy, Consumer<String> notifier, LongSupplier today) {
        this.finePolicy = finePolicy; this.notifier = notifier; this.today = today;
    }

    void addCopy(String isbn, String title, String author, String barcode) {
        Book b = byIsbn.computeIfAbsent(isbn, k -> new Book(isbn, title, author));
        BookCopy c = new BookCopy(barcode, b);
        b.copies.add(c); byBarcode.put(barcode, c);
    }

    List<String> searchByAuthor(String author) {
        return byIsbn.values().stream().filter(b -> b.author.equalsIgnoreCase(author)).map(b -> b.title).sorted().toList();
    }

    Loan borrow(String member, String isbn) {
        List<Loan> active = loans.computeIfAbsent(member, k -> new ArrayList<>());
        if (fines.getOrDefault(member, 0L) > 0) throw new IllegalStateException("unpaid fines");
        if (active.size() >= MAX_LOANS) throw new IllegalStateException("loan limit reached");
        Book book = byIsbn.get(isbn);
        BookCopy copy = book.copies.stream()
            .filter(c -> c.status == CopyStatus.AVAILABLE || (c.status == CopyStatus.ON_HOLD && member.equals(c.heldFor)))
            .findFirst().orElseThrow(() -> new IllegalStateException("no copy available; reserve it"));
        copy.status = CopyStatus.ON_LOAN; copy.heldFor = null;
        Loan loan = new Loan(member, copy, today.getAsLong() + LOAN_DAYS);
        active.add(loan);
        return loan;
    }

    void reserve(String member, String isbn) { byIsbn.get(isbn).reservations.addLast(member); }

    long giveBack(String barcode) {
        BookCopy copy = byBarcode.get(barcode);
        Loan loan = loans.values().stream().flatMap(List::stream).filter(l -> l.copy() == copy).findFirst()
            .orElseThrow(() -> new IllegalStateException("not on loan"));
        loans.get(loan.member()).remove(loan);
        long fine = finePolicy.fine(Math.max(0, today.getAsLong() - loan.dueDay()));
        if (fine > 0) fines.merge(loan.member(), fine, Long::sum);
        String next = copy.book.reservations.pollFirst();
        if (next != null) { copy.status = CopyStatus.ON_HOLD; copy.heldFor = next; notifier.accept(next + ": " + copy.book.title + " is ready"); }
        else copy.status = CopyStatus.AVAILABLE;
        return fine;
    }
}

class Main {
    public static void main(String[] args) {
        long[] day = {0};
        List<String> notices = new ArrayList<>();
        Library lib = new Library(daysLate -> daysLate * 10, notices::add, () -> day[0]);   // 10 rupees a day
        lib.addCopy("978-0", "Clean Code", "Martin", "CC-1");
        lib.addCopy("978-1", "Clean Architecture", "Martin", "CA-1");
        lib.addCopy("978-2", "Effective Java", "Bloch", "EJ-1");

        assert lib.searchByAuthor("martin").equals(List.of("Clean Architecture", "Clean Code"));

        lib.borrow("asha", "978-0");
        lib.borrow("asha", "978-2");
        try { lib.borrow("asha", "978-1"); assert false; } catch (IllegalStateException e) { assert e.getMessage().equals("loan limit reached"); }
        try { lib.borrow("ravi", "978-0"); assert false; } catch (IllegalStateException expected) { }   // no copy left
        lib.reserve("ravi", "978-0");

        day[0] = 17;                                                    // 3 days late
        assert lib.giveBack("CC-1") == 30;
        assert notices.equals(List.of("ravi: Clean Code is ready"));
        try { lib.borrow("meera", "978-0"); assert false; } catch (IllegalStateException expected) { }   // held for ravi
        lib.borrow("ravi", "978-0");                                    // the reserving member gets it
        try { lib.borrow("asha", "978-1"); assert false; } catch (IllegalStateException e) { assert e.getMessage().equals("unpaid fines"); }
    }
}
```

### Design notes

* **Catalogue vs copies:** title-level data (ISBN, authors, subjects) is stored once; status lives on copies.
* **Rules** (loan limits, durations by member type, fines) change often: keep them in policy objects or configuration,
  not hard-coded in `borrow`.
* **Reservations:** a FIFO queue per title; on return, hold the copy for the first reserver with a pickup deadline and
  notify them; if they do not collect it, move to the next.
* **Search:** in memory, maps by ISBN plus inverted indexes for title and author words; in production, a database with
  indexes or a search engine.
* **Persistence:** books, copies, members and loans map naturally to tables; loans and fines need transactions.

## Interview Questions

### Q: What are the requirements and core entities?

Add books and copies, search the catalogue, register members, borrow and return with limits and due dates, compute fines,
reserve unavailable titles and notify members when ready. Entities: Library (service), Book, BookCopy, Member, Loan,
Reservation, Fine/FinePolicy, Notifier; Librarian as a role with admin operations.

*Follow-ups:* why separate Book and BookCopy (a title has several physical copies, each with its own status and history).

### Q: Walk through borrowing and returning a book.

Borrow: check the member has no unpaid fines and is under the loan limit, find an available copy (or one held for this
member), mark it on loan, and create a loan with the due date. Return: find the active loan, close it, compute any fine for
days late with the fine policy, then either hold the copy for the next reserver (and notify them) or mark it available.

*Follow-ups:* how do you renew a loan (allowed only if nobody is waiting in the reservation queue).

### Q: Which parts are likely to change, and which pattern handles them?

Fine rules and loan limits per member type as Strategy objects; notifications by email, SMS or app as Observers;
different member types (student, faculty) with different limits via a policy per type rather than deep inheritance; search
criteria as composable Specifications.

*Follow-ups:* inheritance for member types (Student, Faculty subclasses) vs a MembershipType with limits (prefer data or
policy objects; behaviour rarely differs).

### Q: How would you handle concurrency?

Two librarians at different desks could lend the last copy at once: make "find available copy and mark it on loan" atomic
with a lock per title, or in a database with a conditional update on the copy's status. Reservations and returns touching
the same copy also need the same lock.

*Follow-ups:* in SQL (`UPDATE copies SET status = 'ON_LOAN' WHERE barcode = ? AND status = 'AVAILABLE'` and check one row
changed).

## Gotchas

* Loans attached to `Book` instead of `BookCopy` cannot say which physical copy is out.
* Hard-coded "14 days" and "10 rupees" in methods make rule changes risky.
* Forgetting to clear a hold when the reserving member borrows the copy.

## Where I Used It

Not used in a project yet.

## Related

* [LLD index](../README.md)
* [DBMS: Basics and the ER Model](../../DBMS/01_Basics_and_ER_Model.md) uses a library as its ER example.
* [Behavioral Patterns](../03_Behavioral_Patterns.md) for Observer and Strategy.

## Sources

Gamma et al., *Design Patterns* (1994): Strategy, Observer. Eric Evans, *Domain-Driven Design* (2003), ch. 9
(Specification pattern for search criteria).
