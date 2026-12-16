# Project shapes

A shape is the kind of project a repository is, whatever its language. Pick
the shape first: it decides the layout, and the language guide fills in the
file names. A repository can contain more than one shape (a database library
with a command-line tool on top of it). The rules below hold in every
language.

| Shape | Name | What it is | Example | Layout |
|---|---|---|---|---|
| Command-line tool | `cli` | A program run from a terminal or a script: parse arguments, call into the domain, print, exit with a code. | A command-line tool that manages a local database | C++: [`src/cmds/<command>/`](../cpp/docs/organization.md#where-code-belongs). Python: [layouts](../python/README.md). Zig: [CLI programs](../zig/README.md#command-line-programs). Go: [layout](../go/README.md#layout) |
| Library | `library` | Reusable code with no product rules in it, consumed by other targets or repositories. | A library that parses and validates configuration files | C++: [`src/libs/<library>/`](../cpp/docs/organization.md#where-code-belongs) |
| Service | `service` | A long-running process: start up, serve requests or events, shut down cleanly. | A daemon that runs scheduled jobs and serves their status | C++: [`src/services/<service>/`](../cpp/docs/organization.md#where-code-belongs). TypeScript: [layout](../typescript/README.md#layout) |
| Workflow | `workflow` | A Lua script a durable workflow engine runs and replays: steps, activity calls, a result. | A workflow that reserves stock, charges a card and books shipping | Lua: [layouts](../lua/README.md#layout) |
| Desktop or mobile app | `app` | A program with a user interface and its own lifecycle. | A photo library app for macOS | Swift: [layout](../swift/README.md#layout) |
| Web application | `web-app` | A client that runs in a browser and talks to a service over its API. | A browser dashboard that lists scheduled jobs and their status | TypeScript: [layout](../typescript/README.md#layout) |
| Agent plugin | `plugin` | Skills, agents, references and manifests for Claude Code or Codex. No compiled code. | A plugin whose skills record and list work in progress | [Plugins](../plugins/README.md) |
| Test harness | `test-harness` | A program whose product is test runs and their evidence. | A runner that drives a program in a virtual terminal from scenario files | Command-line tool layout, with scenarios as data ([Lua](../lua/README.md#layout)) |

The Name column is what a rule's *Applies:* line and a repository's profile
use ([`std:applies-line`](../general/standards.md#the-index-versions-and-profiles)).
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
*Applies:* cli, test-harness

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
*Applies:* library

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
*Applies:* service

### shapes:plugin-specs — an agent plugin's specs are the source of truth

Markdown specs are the source of truth; skills and agents link to the spec
sections they implement
([`docs:resolvable-references`](../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).
Nothing writes outside its project directory.

Why: a skill that cites its spec can be checked against it, and a plugin
that writes only to its project directory can't damage anything else.

Good:

```markdown
---
name: record
description: Record one work item in the project's ledger.
---

Implements [Recording](../../specs/spec.md#recording). Writes only under `<project>/ledger/`.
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
*Applies:* plugin

### shapes:service-health — a service reports liveness and readiness separately

A service exposes two independent signals to its supervisor: is the process alive, and
can it take work now. Readiness is false until startup has finished and
whenever a dependency it cannot work without is down. Liveness never calls a
dependency.

Why: a supervisor that sees one combined answer restarts a healthy process
because its database is slow, or sends traffic to one that is still
starting.

Good:

```text
GET /livez    200 as soon as the process serves
GET /readyz   503 until migrations ran and the store answers, then 200
```

Bad:

```text
GET /health   200 whenever the process is up, whatever its store does
```

*Status:* proposed
*Check:* review.
*Applies:* service

### shapes:service-api-schema — a service's API is a committed schema, and the code is checked against it

The requests and responses a service accepts are described in a schema file
in the repository: OpenAPI for HTTP, a `.proto` file for RPC. Handlers and
clients are generated from it, or a test fails when a handler differs from
it. A change to the API changes the schema in the same commit.

Why: a schema is the one description every client can build against; an API
that exists only in handler code is discovered by reading it or by breaking.

Good:

```text
api/jobs.openapi.yaml        # the contract
src/api/generated/           # types generated from it, not edited
tests/api/contract_test.ts   # fails when a route or shape differs
```

Bad:

```text
src/routes/jobs.ts           # the only place the response shape is written
```

*Status:* proposed
*Check:* review.
*Detect:* judgement: every service repository with no `*.openapi.*` or
`*.proto` file under `api/`.
*Applies:* service; capability: http-api, rpc-api

### shapes:service-stateless-process — a service owns durable state and recovers it on restart

Name the owner of durable state, whether an embedded store, a journal
or an external service. A restart test interrupts work after a durable
write and verifies recovery without loss or duplication. A stateless
worker may rebuild caches and resume unfinished work from its store.

Why: a process that can be killed and started again at any moment can be
deployed, moved and scaled without a plan for its memory.

Good:

```python
def enqueue(ctx: Context, job: Job) -> JobId:
    return ctx.store.insert_job(job)      # survives a restart
```

Bad:

```python
PENDING: list[Job] = []                   # lost when the process stops

def enqueue(job: Job) -> None:
    PENDING.append(job)
```

*Status:* proposed
*Check:* review.
*Applies:* service

### shapes:service-idempotent-writes — a request that may be retried carries an idempotency key

Every request that changes state and that a client may send twice carries a
key the client chose. The service stores the key with the result and returns
the same result for the same key. Scope the key to caller, tenant and
operation. Bind it to the request content and reject a conflicting reuse.
Reserve the key atomically with the mutation so concurrent retries cannot
both commit. For external effects use a durable handoff and downstream
deduplication. Test concurrent retries and a crash before the response.

Why: networks drop responses; a client that retries a write without a key
charges, sends or creates twice.

Good:

```text
POST /jobs   Idempotency-Key: 7f3a…   -> 201 {"id": "42"}
POST /jobs   Idempotency-Key: 7f3a…   -> 201 {"id": "42"}   (same job)
```

Bad:

```text
POST /jobs   -> 201 {"id": "42"}
POST /jobs   -> 201 {"id": "43"}      (the retry made a second job)
```

*Status:* proposed
*Check:* review.
*Applies:* service; scope: production

### shapes:service-tenant-explicit — a multi-tenant service passes the tenant to every query

In a service that holds more than one customer's data, the tenant is a
required argument of every store function and part of every query's
condition. No query reads the tenant from ambient state, and none can be
written without it.

Why: a query that forgets a filter leaks one customer's data to another; a
signature that requires the tenant makes the omission a compile or review
error instead of an incident.

Good:

```python
def list_jobs(store: Store, tenant: TenantId, state: str) -> list[Job]:
    return store.query("SELECT … FROM jobs WHERE tenant_id = ? AND state = ?", tenant, state)
```

Bad:

```python
def list_jobs(store: Store, state: str) -> list[Job]:
    return store.query("SELECT … FROM jobs WHERE state = ?", state)
```

*Status:* proposed
*Check:* review.
*Detect:* search: `FROM \w+` in store modules, then judgement: the statement
has no tenant condition.
*Applies:* service; capability: multi-tenant

### shapes:app-views-render-state — an app's views render state and send intents

A view draws the state it is given and reports what the user did. It holds
no product rule, opens no file, and makes no network call. State changes
happen in a model the view observes, and effects in domain code the model
calls.

Why: behaviour inside a view can be tested only by driving the interface,
and is repeated by the next view that needs it.

Good:

```swift
struct LibraryView: View {
    let model: LibraryModel
    var body: some View {
        List(model.photos) { PhotoRow(photo: $0) }
            .refreshable { await model.reload() }
    }
}
```

Bad:

```swift
struct LibraryView: View {
    @State private var photos: [Photo] = []
    var body: some View {
        List(photos) { PhotoRow(photo: $0) }
            .task { photos = try! JSONDecoder().decode([Photo].self, from: Data(contentsOf: indexURL)) }
    }
}
```

*Status:* proposed
*Check:* review.
*Applies:* app, web-app

### shapes:app-one-state-owner — each piece of app state has one owner

Each piece of state that outlives a view has one model that owns it. Other
views read it from that model and ask it to change; none keeps a copy that
can go stale.

Why: two copies of the same state disagree as soon as one of them is
changed, and the interface then shows both.

Good:

```swift
@Observable final class SelectionModel { var selected: Photo.ID? }
// the grid and the inspector both read the one SelectionModel
```

Bad:

```swift
// GridView keeps `@State var selected`, InspectorView keeps its own,
// and a notification tries to keep them equal
```

*Status:* proposed
*Check:* review.
*Applies:* app, web-app

### shapes:app-data-behind-store — an app reads and writes its data through one store module

Files, databases and preferences are reached through a first-party store
module with typed functions. The format on disk has a version, and opening
older data migrates it or refuses it with a message.

Why: an app is updated in place over the user's existing data; a format that
any view can write, and no version says how to read, is lost on the first
change.

Good:

```swift
let library = try LibraryStore.open(at: url)   // migrates version 2 to 3, or throws
try library.rename(photo.id, to: name)
```

Bad:

```swift
UserDefaults.standard.set(try JSONEncoder().encode(photos), forKey: "photos")
```

*Status:* proposed
*Check:* review.
*Applies:* app

### shapes:app-permission-at-use — an app asks for a permission when the user reaches the feature that needs it

A permission the operating system guards is requested at the moment the user
uses the feature, with a sentence that says what it is for. The feature
works, or says plainly what is unavailable, when the answer is no.

Why: a wall of permission prompts at first launch is refused; a refusal the
app did not plan for leaves a blank screen.

Good: the app asks for the photo library when the user presses Import, and
shows "Allow access in Settings to import" if it is refused.

Bad: the app asks for photos, the camera, contacts and notifications before
its first window appears, and crashes on Import when photos were refused.

*Status:* proposed
*Check:* review.
*Applies:* app

### shapes:app-flow-tests — an app's main flows are tested by launching the built app

Each flow a user would call the app's purpose has a test that launches the
built app, drives the interface and asserts on what it shows or stores. The
gate runs them, and fails when none was found.

Why: views, models and the store can each pass their unit tests and still
not be wired together.

Good:

```text
UITests/ImportFlowTests.swift   # launches the app, imports a folder, asserts 3 rows
```

Bad: only model unit tests exist; nothing ever starts the app before a
release.

*Status:* proposed
*Check:* review.
*Applies:* app, web-app

### shapes:app-scripted-release — an app's release is one scripted command

One command builds the release, signs it, has the platform notarize or
review it where that applies, and writes the artifact with its checksum.
Nothing in it is done by hand in an IDE.

Why: a release made by clicking cannot be repeated, reviewed or run by
anyone else.

Good:

```sh
make release VERSION=1.4.0      # archive, sign, notarize, staple, checksum
```

Bad: the release notes say "Product → Archive, then Distribute App, pick
the Developer ID certificate".

*Status:* proposed
*Check:* review.
*Applies:* app; scope: production

### shapes:web-app-one-api-client — a web application calls its service through one typed client module

Browser code reaches the service through one first-party client module whose
types come from the service's schema
([`shapes:service-api-schema`](#shapesservice-api-schema--a-services-api-is-a-committed-schema-and-the-code-is-checked-against-it)).
No component calls `fetch` or builds a URL itself.

Why: one module is one place to handle authentication, errors and retries,
and generated types make a server change a compile error in the client.

Good:

```ts
const jobs = await api.jobs.list({ state: "running" });
```

Bad:

```ts
const res = await fetch(`/api/jobs?state=${state}`);
const jobs = (await res.json()) as any[];
```

*Status:* proposed
*Check:* review.
*Detect:* search: `\bfetch\(` in `src/**/*.{ts,tsx}` outside `src/api/`.
*Applies:* web-app

### shapes:web-app-no-secrets — nothing sent to a browser is secret

Every value in a web application's bundle, its configuration and its
responses to an unauthenticated request is treated as public. Keys that
grant access stay on the server, and the browser reaches what they protect
through the service.

Why: anything a browser downloads can be read by whoever uses it.

Good:

```ts
// server only
const payments = new PaymentsClient(process.env.PAYMENTS_SECRET_KEY);
```

Bad:

```ts
// shipped in the bundle
const payments = new PaymentsClient(import.meta.env.VITE_PAYMENTS_SECRET_KEY);
```

*Status:* proposed
*Check:* review.
*Detect:* search: `(SECRET|PRIVATE|TOKEN|PASSWORD)` in names read through the
bundler's public environment prefix.
*Applies:* web-app

### shapes:web-app-url-is-state — a view a user can return to has a URL

Every screen, and every filter, tab or selection a user would expect to
survive a reload or to send to someone, is in the URL. Reloading the page
shows the same thing.

Why: a view that exists only in memory cannot be linked, bookmarked or
restored after a reload.

Good:

```text
/jobs?state=running&page=2      # reload shows the same list
```

Bad:

```text
/app                            # every screen; reload returns to the start
```

*Status:* proposed
*Check:* review.
*Applies:* web-app

### shapes:web-app-accessible — interactive elements are reachable by keyboard and named

Every control can be reached and used with the keyboard and has a name a
screen reader announces. The gate runs an automated accessibility check on
the main views and fails on a violation.

Why: an element only a mouse can use shuts out keyboard and screen-reader
users, and automated checks catch the common cases before review.

Good:

```tsx
<button type="button" aria-label="Cancel job 42" onClick={cancel}><CloseIcon /></button>
```

Bad:

```tsx
<div className="icon" onClick={cancel}><CloseIcon /></div>
```

*Status:* proposed
*Check:* review.
*Detect:* search: `<(div|span)[^>]*onClick` in `src/**/*.tsx`.
*Applies:* web-app

## Scopes

A scope describes the operating conditions of one component
([`std:profile-recorded`](../general/standards.md#the-index-versions-and-profiles)).
A rule with no scope restriction holds in both when its other selectors
match. Isolation follows tenancy even in a slice. Mark stores that hold
irreplaceable data as production even when only the author uses them.

| Scope | Name | What it is |
|---|---|---|
| Vertical slice | `vertical-slice` | One path through the whole product, run by its author on one machine, to prove the design. |
| Production | `production` | Relied on by others or responsible for data that must survive. |

### shapes:slice-one-command — a vertical slice starts with one command on one machine

A vertical slice runs as one process, or one command that starts its few
processes, with an embedded store and no service to provision first. A fresh
clone reaches a running product with that command.

Why: a slice exists to be run and changed quickly; every external service it
needs is a reason it is not run.

Good:

```sh
make run        # builds, creates ./data/app.db, serves on localhost
```

Bad:

```sh
# README: first create a cloud project, a managed database and a queue,
# then export eleven variables
```

*Status:* proposed
*Check:* review.
*Applies:* service, app, web-app; scope: vertical-slice

### shapes:slice-same-boundaries — a vertical slice keeps the module boundaries production will have

A slice has the same layers and the same dependency direction as the
production design
([`shapes:dependency-direction`](#shapesdependency-direction--dependencies-point-one-way)):
entry points, domain, and the store, clock, queue and outside services each
behind its own first-party module. Only what is behind those modules is
simpler, such as an embedded database where production has a server.

Why: moving a slice to production then replaces what is behind a module
instead of restructuring the code that calls it.

Good:

```text
src/domain/jobs/        # the same in both scopes
src/libs/store/         # SQLite file now; a database server later, same functions
```

Bad:

```text
src/main.py             # handlers, SQL and scheduling together "until it is real"
```

*Status:* proposed
*Check:* review.
*Applies:* scope: vertical-slice

### shapes:production-recoverable — production data has a backup that has been restored

A production deployment has a scheduled backup of every durable store, and a restore
that has been run from one of those backups into an empty environment. The
guide names both commands and the date of the last restore.

Why: a backup nobody has restored is a guess; the first restore should not
be the one after data was lost.

Good:

```sh
make backup                      # nightly, to off-machine storage
make restore FROM=2026-03-01     # last run on 2026-03-02 into staging
```

Bad: the database provider "keeps snapshots"; nobody has tried one.

*Status:* proposed
*Check:* review.
*Applies:* service, app, cli; scope: production; capability: persistence

### shapes:production-upgrade-path — a production release upgrades the previous one in place

Every production release starts from the data and configuration the
previous release left and brings them forward by itself: schema changes are
migrations ([SQL migrations](../general/sql-migrations.md)), and a test
upgrades a copy of the previous release's data before the release ships.

Why: users and operators have the previous version's data; a release that
only works on an empty store works for nobody who already uses it.

Good:

```text
tests/upgrade/test_from_previous_release.py   # opens 1.3 data with 1.4, asserts it reads
```

Bad: the release notes say "delete your data directory before starting
1.4".

*Status:* proposed
*Check:* review.
*Applies:* service, app, cli; scope: production; capability: persistence
