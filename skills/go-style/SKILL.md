---
name: go-style
description: "Idiomatic Go style guide covering naming, error handling, concurrency, HTTP client/server patterns, I/O reader/buffer reuse, testing, and security conventions, based on Effective Go, Go Code Review Comments, and Google's Go Style Guide. Use when writing, reviewing, or styling Go code (.go, go.mod, go.sum)."
---

# Go Style

Idiomatic Go practices and community standards, based on [Effective Go](https://go.dev/doc/effective_go), [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments), and [Google's Go Style Guide](https://google.github.io/styleguide/go/).

**When to load:** writing, reviewing, or styling `.go` / `go.mod` / `go.sum` files. For version-gated idiom rewrites (`go fix`, the modernize analyzer, keying behavior to the `go` directive), see [code-modernize's Go reference](../code-modernize/references/go.md) instead — this skill covers conventions that hold regardless of the module's declared Go version.

## General

- Write simple, clear, idiomatic Go; favor clarity over cleverness; follow the principle of least surprise
- Keep the happy path left-aligned; return early to reduce nesting; prefer `if condition { return }` over if-else chains
- Make the zero value useful; write self-documenting code with clear, descriptive names
- Leverage the standard library instead of reinventing it (`strings.Builder`, `filepath.Join`, etc.)
- Write comments in English by default; translate only on request; avoid emoji in code and comments

## Naming

**Packages:** lowercase, single word, no underscores/hyphens/mixedCaps, singular, named for what it provides (avoid `util`/`common`/`base`).

**Package declaration (critical):** exactly one `package` line per file. When editing an existing file, preserve its package name. When creating a new file, check the package name other files in the same directory use before writing a `package` line; a new directory takes its name from the directory. Never emit multiple `package` declarations in one file — it's a compile error.

**Variables/functions:** mixedCaps/MixedCaps, not underscores; exported names capitalized; single-letter names only for tiny scopes; avoid stuttering (`http.Server`, not `http.HTTPServer`).

**Interfaces:** `-er` suffix where natural (`Reader`, `Writer`); single-method interfaces named after the method; keep interfaces small (1-3 methods).

**Constants:** MixedCaps when exported, mixedCaps when not; group related constants in a `const` block; consider typed constants for type safety.

## Formatting and comments

- Always run `gofmt`; manage imports with `goimports`
- Prefer self-documenting code; comment only to explain complex logic, business rules, or non-obvious behavior
- Package comments start with "Package `<name>`"; document why, not what, unless the what is complex

## Error handling

- Check errors immediately after the call; don't discard with `_` without documenting why
- Wrap with `fmt.Errorf` + `%w`; create custom error types to support `errors.Is`/`errors.As`
- Error return is always last; name the variable `err`; lowercase messages, no trailing punctuation
- Don't both log and return the same error — choose one level to handle it at

## Architecture

- Standard layout: `cmd/` for `main` packages, `pkg/` or `internal/` for reusable code, `internal/` to block external imports
- Avoid circular dependencies; `go mod tidy` to keep dependencies minimal and current

## Type safety

- Prefer generics over unconstrained types; when truly unconstrained, use `any` (not `interface{}`, Go 1.18+)
- Pointer receivers for large structs or mutation; value receivers for small/immutable ones; stay consistent within a type's method set
- Accept interfaces, return concrete types; keep interfaces small and defined near their use, not their implementation; don't export interfaces unless necessary

## Concurrency

- Let callers control concurrency in libraries; if a library must spawn goroutines, document how they exit and provide cleanup
- Don't communicate by sharing memory; share memory by communicating (channels); close channels from the sender side
- `sync.Mutex`/`sync.RWMutex` for shared state, small critical sections; `sync.Once` for one-time init
- WaitGroup by Go version: `go >= 1.25` → `wg.Go(task)`; `go < 1.25` → classic `Add`/`Done`

## HTTP clients

- Client struct holds configuration only (base URL, `*http.Client`, auth, default headers) — never per-request state
- Build a fresh `*http.Request` per call; don't cache or mutate a stored `*http.Request`
- Set headers on the instance being sent; always `defer resp.Body.Close()`
- Configure timeouts/transport once; don't mutate `Transport` after first use

## I/O: readers and buffers

- Most `io.Reader`s are single-use; to reread, buffer once (`io.ReadAll` → `[]byte`) and recreate readers on demand (`bytes.NewReader`, `strings.NewReader`)
- Don't reuse a consumed `req.Body`; keep the payload as `[]byte` and set `req.GetBody` so the transport can recreate it for redirects/retries
- `io.TeeReader` to duplicate a stream while reading; `io.MultiWriter` to write to multiple sinks; `(*bufio.Reader).Reset(r)` to reattach, not rewind
- `io.Pipe` for streaming without full buffering — writes must be strictly sequential (critical for multipart boundaries); always close the writer, `CloseWithError` on failure
- Avoid unbounded buffering for large payloads; prefer streaming or `io.LimitReader`

## Router by Go version

- `go >= 1.22`: prefer the enhanced `net/http.ServeMux` (pattern-based routing, method matching)
- `go < 1.22`: classic `ServeMux` with manual method/path handling, or a justified third-party router

## Testing

- Table-driven tests; `Test_functionName_scenario` naming; subtests via `t.Run`; cover success and error cases
- Mark helpers with `t.Helper()`; clean up with `t.Cleanup()`

## Security

- Validate all external input; use strong typing to prevent invalid states; escape data per context (HTML, SQL, shell)
- Never implement custom cryptography — use standard library `crypto/*`; `crypto/rand` for randomness; bcrypt/scrypt/argon2 for passwords; TLS for network communication

## Common pitfalls

Not checking errors · ignoring race conditions · goroutine leaks · skipping `defer` cleanup · concurrent map writes · confusing nil interface with nil pointer · unclosed resources · unnecessary globals · overusing `any` where a concrete or generic-constrained type would do · duplicate `package` declarations.
