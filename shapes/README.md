# Project shapes

A shape is the kind of project a repository is, whatever its language. Pick
the shape first: it decides the layout, and the language guide fills in the
file names. A repository can contain more than one shape (a database library
with a command-line tool on top of it). The rules below hold in every
language.

| Shape | What it is | Example | Layout |
|---|---|---|---|
| Command-line tool | A program run from a terminal or a script: parse arguments, call into the domain, print, exit with a code. | A command-line tool that manages a local database | C++: [`src/cmds/<command>/`](../cpp/docs/organization.md#where-code-belongs). Python: [layouts](../python/README.md). Zig: [CLI programs](../zig/README.md#command-line-programs). Go: [layout](../go/README.md#layout) |
| Library | Reusable code with no product rules in it, consumed by other targets or repositories. | A library that parses and validates configuration files | C++: [`src/libs/<library>/`](../cpp/docs/organization.md#where-code-belongs) |
| Service | A long-running process: start up, serve requests or events, shut down cleanly. | A daemon that runs scheduled jobs and serves their status | C++: [`src/services/<service>/`](../cpp/docs/organization.md#where-code-belongs) |
| Workflow | A Lua script a durable workflow engine runs and replays: steps, activity calls, a result. | A workflow that reserves stock, charges a card and books shipping | Lua: [layouts](../lua/README.md#layout) |
| Desktop or mobile app | A program with a user interface and its own lifecycle. | A photo library app for macOS | Swift guide to write |
| Agent plugin | Skills, agents, references and manifests for Claude Code or Codex. No compiled code. | A plugin whose skills record and list work in progress | [Plugins](../plugins/README.md) |
| Test harness | A program whose product is test runs and their evidence. | A runner that drives a program in a virtual terminal from scenario files | Command-line tool layout, with scenarios as data ([Lua](../lua/README.md#layout)) |

Scripts that glue these together follow the [shell guide](../shell/README.md).

## Rules for every shape

### shapes:thin-entry-points — entry points only parse, assemble, call and present

`main`, a command handler, a service's request handler or an app's view
only parse input, assemble dependencies, call the domain and present the
result. Product behaviour lives in domain code, and reusable facilities in
libraries.

Why: behaviour in an entry point can't be reused by another entry point or
tested without running the program.

Good:

```python
def main(argv: list[str]) -> int:
    args = parse_args(argv)
    store = open_store(args.db)
    result = jobs.cancel(store, args.job_id)
    print(render(result))
    return result.exit_code
```

Bad:

```python
def main(argv: list[str]) -> int:
    args = parse_args(argv)
    conn = sqlite3.connect(args.db)
    row = conn.execute("SELECT state FROM jobs WHERE id=?", (args.job_id,)).fetchone()
    if row[0] == "running":
        conn.execute("UPDATE jobs SET state='cancelled' WHERE id=?", (args.job_id,))
    print("ok")
    return 0
```

*Status:* decided
*Check:* review.

### shapes:dependency-direction — dependencies point one way

Dependencies point one way: entry points → domain → libraries →
third-party. Libraries never depend on the domain. Entry points don't
depend on each other; they share through domain or library code.

Why: a one-way graph lets each layer be built, tested and replaced without
the layers above it.

Good:

```text
src/cmds/cancel/   -> src/domain/jobs/ -> src/libs/store/ -> vendor/sqlite/
src/cmds/list/     -> src/domain/jobs/
```

Bad:

```text
src/libs/store/    -> src/domain/jobs/      # a library reaching up
src/cmds/cancel/   -> src/cmds/list/        # one command using another
```

*Status:* decided
*Check:* review.

### shapes:wrap-third-party — third-party APIs sit behind a first-party module

Third-party APIs are wrapped behind a first-party module, so they can be
replaced or faked in tests.

Why: code that calls a third-party API directly in many places can't swap
it or test without it.

Good:

```cpp
// src/libs/http/client.h
class HttpClient {
public:
    virtual std::expected<Response, Error> get(std::string_view url) = 0;
};
```

Bad:

```cpp
// src/domain/jobs/notify.cpp
CURL* curl = curl_easy_init();
curl_easy_setopt(curl, CURLOPT_URL, hook_url.c_str());
```

*Status:* decided
*Check:* review.

### shapes:explicit-resources — process resources are passed explicitly

Process resources are explicit. Pass them in a context object, not through
global mutable state.

Why: explicit resources show what code touches and let tests pass their
own.

Good:

```python
def cancel(ctx: Context, job_id: str) -> Result:
    ctx.log.info("cancel %s", job_id)
    return ctx.store.cancel(job_id)
```

Bad:

```python
STORE = open_store("/var/lib/jobs.db")

def cancel(job_id: str) -> Result:
    return STORE.cancel(job_id)
```

*Status:* decided
*Check:* review.

### shapes:test-placement — unit tests beside the code, integration tests in their own root

Unit tests live beside the code; integration tests live in their own root
directory, by domain.

Why: a unit test beside its code is found and moved with it; integration
tests span modules and belong to none of them.

Good:

```text
src/domain/jobs/cancel.py
src/domain/jobs/cancel_test.py
tests/jobs/test_cancel_end_to_end.py
```

Bad:

```text
src/domain/jobs/cancel.py
tests/unit/test_everything.py
src/domain/jobs/end_to_end_test.py
```

*Status:* decided
*Check:* review.

### shapes:green-command-proves — a green command proves the work ran

Each repository names the command that must pass before work is reported
done, and that command fails if the tests it means to run were not found or
not run.

Why: a command that passes when no test ran proves nothing.

Good:

```sh
ctest --test-dir build --no-tests=error
```

Bad:

```sh
ctest --test-dir build || true
```

*Status:* decided
*Check:* review.

### shapes:reproducible-builds — builds are reproducible

Builds are reproducible. Dependencies are pinned: third-party code
committed under `vendor/`, first-party repositories as submodules under
`extern/` ([dependencies](../general/dependencies.md)). Nothing on the
build machine decides what the project means.

Why: a build that reads what the machine happens to have gives different
results on different machines.

Good:

```cmake
add_subdirectory(vendor/sqlite)
add_subdirectory(extern/cli-args)
```

Bad:

```cmake
find_package(SQLite3)   # whatever version the machine has
```

*Status:* decided
*Check:* review.

## Shape-specific rules

### shapes:cli-interface — a command-line tool's exit codes and output are its interface

Exit codes are documented, and they are part of the interface. Errors go to
stderr, results to stdout. Output that scripts read has a machine-readable
form.

Why: scripts depend on exit codes and stdout; mixing errors into stdout or
changing codes breaks them.

Good:

```sh
$ jobs cancel 42 --json
{"id": "42", "state": "cancelled"}
$ echo $?
0
```

Bad:

```sh
$ jobs cancel 42
Error: no such job! Done.      # printed to stdout, exit code 0
```

*Status:* proposed
*Check:* review.

### shapes:library-contracts — a library documents its exports and returns failures

Every exported declaration has a contract comment. Expected failures are
return values, not exceptions or aborts.

Why: a library's callers rely on its contract, and they can only handle a
failure that the type tells them about.

Good:

```cpp
/// Parses a config file. Returns ParseError with the line number when the
/// file is not valid; never throws.
std::expected<Config, ParseError> parse_config(std::string_view text);
```

Bad:

```cpp
Config parse_config(std::string_view text);  // aborts on bad input
```

*Status:* decided
*Check:* review.

### shapes:service-lifecycle — a service's lifecycle is explicit and its config is named

Startup, readiness and shutdown are explicit and tested. Configuration
comes from flags or a file named in the guide, never from ambient state.

Why: a service that starts, reports ready and stops in known steps can be
supervised and tested; ambient configuration changes behaviour unseen.

Good:

```python
svc = Service.from_file(args.config)
svc.start()
svc.wait_ready(timeout=5)
...
svc.shutdown(grace=10)
```

Bad:

```python
port = int(os.environ.get("PORT", "8080"))
threading.Thread(target=serve, args=(port,), daemon=True).start()
```

*Status:* proposed
*Check:* review.

### shapes:plugin-specs — an agent plugin's specs are the source of truth

Markdown specs are the source of truth; skills and agents cite the spec
sections they implement. Nothing writes outside its project directory.

Why: a skill that cites its spec can be checked against it, and a plugin
that writes only to its project directory can't damage anything else.

Good:

```markdown
---
name: record
description: Record one work item in the project's ledger.
---

Implements spec §3.2 (recording). Writes only under `<project>/ledger/`.
```

Bad:

```markdown
---
name: record
description: Record work.
---

Append the item to ~/.config/notes.txt.
```

*Status:* decided
*Check:* review.
