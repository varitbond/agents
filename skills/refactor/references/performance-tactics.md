# Performance Tactics

> Read when a profile has named the bottleneck and you need a countermeasure. [performance.md](performance.md) owns measurement and proof.

## Rule out external bottlenecks first

Before optimizing code, verify the time is actually yours. An off-CPU profiler showing I/O wait, a distributed trace naming a slow upstream span, or a thread dump full of workers blocked on socket reads means local tuning will not move the number — fix that component (query tuning, caching, pooling, batch sizing) and re-profile; the internal hot path may have moved or vanished.

## Database and network

Real services are usually slow in I/O, not in code, so look here first.

- **Fix the query first.** A missing index, or an N+1 pattern that runs one query per row instead of one for all rows, outweighs almost any change in application code.
- **Size the connection pool** to what the dependency can serve, then load-test and adjust. Open, idle, and lifetime limits are tunables; the defaults rarely fit production.
- **A saturated pool** shows rising wait time with a flat processor. Look there, not in the request handler.
- **Cut round trips:** batch small operations where the API allows it, and cache results that are expensive to produce and rarely change.
- **Time out every external call,** so one slow dependency cannot tie up the workers. Too short turns a slow dependency into an error storm; too long keeps workers tied up.
- **These fixes change behavior.** An index slows writes, and a cache can serve stale data. Each needs its own `INTENT:` line, and `AUTH:` before it reaches production.

## Route the signal

Time goes to one of four places. Match the profiler signal to the source, then load the countermeasures:

| Signal | Overhead source | Countermeasures |
|---|---|---|
| high `alloc_objects`, GC pressure | allocation churn | pool, preallocate known sizes, reduce boxing/reflection |
| mutex/block profile hot | lock contention | bound concurrency, share immutably, atomics over locks |
| many small I/O calls | syscall count | buffer, batch, tune transports, cache repeated work |
| memcpy-heavy profiles, large payloads | data copying | zero-copy views/slices, stream, pass references |
| GC pauses / OOM | heap pressure + limits | set runtime memory/GC limits to 80-90% of container limit |

## Allocation churn

The goal is not zero allocations: work only the paths the profile flagged. High memory alone is not a leak, because managed runtimes keep memory on purpose; unbounded growth over time is.

- **Object pooling** — reuse objects through a checkout/return pool in tight loops; tune pool size against contention. Pool only hot paths — maintenance can exceed allocation cost on cold ones.
- **Preallocation** — reserve capacity when the final size is known, to avoid repeated reallocation and copying. Never preallocate speculatively (10,000 slots for a 10-item common case); preallocate on executable evidence of capacity.
- **Field alignment** — order struct/record fields largest to smallest to minimize padding and improve cache locality.
- **Avoid boxing and reflection in hot paths.** Concrete types over erased/dynamic interfaces in loops; typed comparison beats dynamic reflection; measure the gap on your own hot path.
- **Incremental building** — linear-time string/bytes builders over repeated concatenation, which is quadratic in naive forms.
- **Keep short-lived values off the heap.** Avoid pointers-to-locals and large closure captures that force escape; confirm with an allocation profiler.

## Lock contention

More concurrency is not more speed: past a point, coordination and contention make the program slower while it looks busier. Add workers only against a measurement.

- **Atomics before mutexes.** An atomic value (counter, flag, single pointer) is cheaper than a lock, never deadlocks, and stays uncontended. A mutex earns its cost only when the critical section spans multiple fields or guards a non-trivial invariant; when reads dominate writes, prefer a reader-writer split.
- **Worker pools** — fixed pool fed by a queue instead of unmanaged per-request tasks; unbounded tasks exhaust memory under load.
- **Bounded concurrency** — cap parallelism explicitly (semaphores, tickets, rate limiters) so fan-out cannot overwhelm downstreams or memory.
- **Immutable sharing** — share read-only data across threads with no locks; construct fully before publishing.
- **Lazy initialization** — defer expensive setup to first use behind once-only synchronization; cold paths pay nothing.
- **Cancellation propagation** — thread cancellation tokens and timeouts through every child operation; a missing token leaks workers that outlive their request.
- **Structured error collection** — group related concurrent work under shared cancellation and propagate the first meaningful error; one failure must not strand the rest.
- **Bounded queues** — explicit capacity so backpressure signals producers to slow down; an unbounded queue turns a load spike into an OOM.

## Syscall count

- **Buffering** — wrap unbuffered streams in 4-64 KB buffers to coalesce system calls; a syscall per byte is a classic throughput killer.
- **Batching** — accumulate work to a size or time threshold; design for partial success so one failed batch does not lose the unfailed items.
- **Tune transports.** Default HTTP clients and DB drivers ship low idle-connection limits sized down for safety; set them to expected concurrency or they cap throughput silently. Choose by workload: raw TCP/framing for latency, HTTP/2 or /3 for multiplexed request-response, IDL-based RPC for cross-language contracts.
- **Connection reuse** — keep-alive, address reuse, pooling; short-lived connections end in TIME_WAIT storms.
- **DNS/TLS** — cache resolutions and pre-resolve known hosts behind an async resolver; enable session resumption and ALPN; handshake spans dominate connection-heavy loads.
- **Cache repeated work:** memoize pure computations keyed by inputs; single-flight concurrent identical requests into one call; order checks so the cheap discriminating test runs first.
- **Resilience under load:** circuit breakers open after consecutive failures or latency breach until a probe succeeds; shed load at the edge on measured thresholds; return partial/cached/stale when capacity is exhausted if the domain allows; bounded queues provide the backpressure all of this relies on.

## Data copying

- **Zero-copy** — pass references, reuse buffers, slice views/spans in high-throughput paths instead of copying bytes.
- **Stream, don't stage** — write formatted output directly to the destination writer rather than through intermediate in-memory buffers.

## Compute & runtime

- **Auto-vectorization first**: keep data contiguous, branch-free, loop-independent; reach for explicit SIMD/intrinsics only when measurement proves auto-vectorization failed on a hot loop. Prefer SoA layout and vector-aligned data.
- **Branch elimination** — conditional moves/bitwise masks where measurement supports it; a mispredicted branch costs more than the arithmetic it replaces.
- **Release builds are evidence**; debug builds prove nothing. Container runtimes need memory/GC limits at 80-90% of the limit — no limit eventually means OOM.
- **Unsafe tricks** — justified only when profiling shows a material improvement in a verified hot path; otherwise safety and portability outweigh them.
- **Document why** — non-obvious optimizations carry a comment citing benchmark evidence, so cleanup does not silently regress them.

## Instruments

Prefer the tool the project already declares, and read its help for flags.

| Role | Common tools |
|---|---|
| CPU profile | Go `pprof` · JVM async-profiler or JFR · Python `py-spy` · Node `--prof` |
| Allocation profile | Go `pprof` (allocs, heap) · JVM JFR · Python `memray` |
| Wait or contention | Go `pprof` (block, mutex) · JVM thread dumps · `py-spy dump` |
| Live worker snapshot | Go goroutine dump · JVM `jstack` |
| Microbenchmark | Go `testing` · JVM JMH · Python `pytest-benchmark` |
| Race and leak detection | Go `-race` · JVM thread dumps |
| Load test | k6 or the generator the project uses |

## Pitfall checklist

| Mistake | Fix |
|---|---|
| Optimizing without profiling | Profile first; intuition is a guess until the profile names the bottleneck |
| Untuned default HTTP/DB clients | Defaults cap connections low; size to concurrency |
| Logging in hot loops | Guard evaluation behind an enabled-check or lazy attributes |
| Exceptions as control flow in hot path | Stack unwinding allocates; use explicit error returns |
| Reflection / deep equality in production paths | Typed comparison; measure the gap |
| No container memory limit | Runtime allocation/GC limit at 80-90% of container memory |
| Unsafe tricks without benchmark proof | Only with a material measured improvement |
| Speculative preallocation | Capacity known via executable evidence only |
| One big benchmark touching everything | Isolate functions; contaminated results mislead |

Cross-cutting: measured before *and* after? one change at a time? external bottleneck ruled out? *why* documented?
