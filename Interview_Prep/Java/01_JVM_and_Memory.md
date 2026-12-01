# JVM, JDK, JRE and Memory Areas

**Subject:** Core Java · **Status:** Draft · **Asked by:** service

## One-Minute Answer

`javac` compiles Java source into platform-independent **bytecode** (`.class` files); the **JVM** loads that bytecode
and runs it, first interpreting it and then **JIT-compiling** hot methods to native code, which is how Java is "write
once, run anywhere" and still fast. The **JRE** is the JVM plus the standard libraries needed to run programs; the
**JDK** is the JRE plus development tools (`javac`, `jar`, `jdb`); since Java 11 you simply install a JDK. At runtime
the JVM divides memory into the **heap** (all objects, shared by threads, garbage-collected), each thread's **stack**
(frames with local variables and references), **metaspace** (class metadata, native memory since Java 8), and per-thread
program counters. Classes are loaded lazily by a hierarchy of **class loaders** using parent delegation.

## Core Idea

```text
Account.java --javac--> Account.class (bytecode) --+
                                                    v
+----------------------------- JVM --------------------------------------+
| Class loaders: bootstrap -> platform -> application (parent first)     |
|                                                                         |
| Runtime data areas                                                       |
|   Heap (shared): objects, arrays; young gen (eden, survivors) + old gen |
|   Metaspace (native): class metadata, method bytecode, constant pools   |
|   Per thread: stack of frames (locals, operand stack), PC register      |
|                                                                         |
| Execution engine: interpreter + JIT (C1, C2) + garbage collector        |
+-------------------------------------------------------------------------+
```

## Details

### Where things live, and class loading in action

```java
class Config {
    static { Main.initializations++; }                 // runs once, on first active use of the class
    static int version() { return 3; }
}

class Main {
    static int depth = 0;
    static int initializations = 0;

    static void recurse() { depth++; recurse(); }       // every call pushes a frame on this thread's stack

    public static void main(String[] args) {
        // Class loaders: core classes come from the bootstrap loader (reported as null), ours from the app loader.
        assert String.class.getClassLoader() == null;
        assert Main.class.getClassLoader() != null;

        // Lazy initialization: referencing the class literal does not run the static block, calling a method does.
        Class<?> c = Config.class;
        assert c.getSimpleName().equals("Config") && initializations == 0;
        assert Config.version() == 3 && initializations == 1;
        Config.version();
        assert initializations == 1;                   // static initializers run exactly once

        // Objects live on the heap: two variables, one object.
        StringBuilder a = new StringBuilder("x");
        StringBuilder b = a;                            // copies the reference (on the stack), not the object
        b.append("y");
        assert a.toString().equals("xy");

        // The stack is finite: unbounded recursion overflows it; the heap is untouched.
        try {
            recurse();
            assert false;
        } catch (StackOverflowError e) {
            assert depth > 1_000;
        }
        assert Runtime.getRuntime().maxMemory() > 0;    // the -Xmx heap limit
    }
}
```

### Memory areas

| Area | Holds | Shared? | Error when full |
|---|---|---|---|
| Heap | Every object and array (including `String`s and the string pool since Java 7) | All threads | `OutOfMemoryError: Java heap space` |
| Stack (per thread) | One frame per active method: local primitives, references, operand stack, return address | No | `StackOverflowError` |
| Metaspace | Class metadata, method code, runtime constant pool (replaced PermGen in Java 8) | All threads | `OutOfMemoryError: Metaspace` |
| PC register | Address of the current bytecode instruction | No | — |
| Native method stack | Frames of native (C) code called via JNI | No | — |

A local `int` lives in the stack frame; a local `Account a = new Account()` puts the reference in the frame and the
object on the heap. That is why objects outlive the method that created them and need garbage collection.

### Class loading

* **Loading:** find the bytecode (a `.class` in a jar or directory) and create a `Class` object.
* **Linking:** *verification* (bytecode is well-formed and type-safe), *preparation* (static fields get default
  values), *resolution* (symbolic references become direct ones).
* **Initialization:** static initializers and static field assignments run, once, on the first active use (creating
  an instance, calling a static method, reading a non-constant static field).
* **Parent delegation:** a loader asks its parent first: bootstrap (core `java.*`), then platform, then application
  (your classpath). That stops your code from replacing `java.lang.String`. Frameworks and app servers add custom
  loaders to isolate applications or reload classes.

### Interpreter and JIT

The JVM starts by interpreting bytecode, profiles which methods run hot, and compiles them to optimized native code:
C1 quickly, then C2 aggressively (inlining, escape analysis, loop unrolling, dead-code removal) using the profile. This
is why Java code gets faster after warm-up, and why micro-benchmarks need a harness such as JMH. **Escape analysis** can
even avoid heap-allocating objects that never leave a method.

## Interview Questions

### Q: JDK vs JRE vs JVM?

The JVM is the virtual machine that loads and executes bytecode, with its own memory management and JIT compiler;
there is one per platform. The JRE is a JVM plus the core class libraries: enough to run Java programs. The JDK is the
JRE plus development tools such as `javac`, `jar`, `javadoc` and `jdb`. Modern Java ships only JDKs, and `jlink` can
build a trimmed runtime for deployment.

*Follow-ups:* is the JVM platform-independent (no, the JVM is platform-specific; the bytecode is what is portable).

### Q: Explain the JVM memory areas: heap vs stack vs metaspace.

The heap stores all objects and is shared by threads and managed by the garbage collector. Each thread has its own
stack of frames holding local variables, primitive values and object references, created and destroyed with method
calls, so it needs no garbage collection. Metaspace holds class metadata in native memory. A deep recursion overflows
a stack; too many live objects exhaust the heap.

*Follow-ups:* where is a `static` field stored (with the class, which since Java 8 means the heap object for the class's
statics plus metadata in metaspace; the key point is one copy per class).

### Q: How does class loading work, and what is parent delegation?

A class is loaded on first use, verified, prepared, resolved and initialized (static blocks run once). Loaders form a
hierarchy (bootstrap, platform, application); each delegates to its parent before trying itself, so core classes
always come from the bootstrap loader and cannot be spoofed by classes on the application classpath.

*Follow-ups:* `ClassNotFoundException` vs `NoClassDefFoundError` (the first is thrown when code asks to load a class by
name that cannot be found; the second when a class present at compile time is missing or failed to initialize at
runtime).

### Q: What does the JIT compiler do?

It compiles frequently executed bytecode into native machine code at runtime, using profiling data the interpreter
collected to optimize: inlining small methods, removing unused code, eliminating allocations through escape analysis,
and specializing for the types actually seen. Startup is slower, peak performance is close to native code.

*Follow-ups:* what is warm-up (the period before hot code is compiled; ahead-of-time options like GraalVM native image
trade peak performance for instant startup).

## Gotchas

* Strings are on the heap; the string pool moved out of PermGen in Java 7.
* PermGen no longer exists (Java 8+); "metaspace" is the right answer.
* `-Xss` sets the stack size per thread; `-Xmx` the maximum heap. More threads means more stack memory.
* Catching `StackOverflowError` is fine for a demo, a design smell in real code.

## Where I Used It

Not used in a project yet beyond running Java 21 services:
[ledger-engine](https://github.com/Surge77/ledger-engine) and [AI PR Review Bot](https://github.com/Surge77/ai-pr-review-bot).

## Related

* [Core Java index](README.md)
* Next: [Garbage Collection](02_Garbage_Collection.md)
* [OOP: Classes, Objects and Constructors](../OOP/01_Classes_Objects_Constructors.md)

## Sources

Lindholm et al., *The Java Virtual Machine Specification* (SE 17), ch. 2 (runtime data areas) and ch. 5 (loading,
linking and initializing). Oracle, "Java Virtual Machine Guide" (class loading, HotSpot JIT). Scott Oaks, *Java
Performance* (2nd ed.), ch. 4 (working with the JIT compiler).
