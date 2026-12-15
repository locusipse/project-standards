# TypeScript and JavaScript conventions

How we build, lay out, format, lint and test TypeScript: services that run on
a server runtime and web applications that run in a browser. Apart from
`typescript:gitignore`, this guide was written before the code it governs,
from the TypeScript project's own guidance and the shared rules here, so
every other rule is **proposed** until code confirms or changes it. The
baseline is the latest stable TypeScript with every strict option on. Open
questions, including the runtime, the frameworks and the tools, are in
[DECISIONS.md](DECISIONS.md).

## Doctrine

- The type checker is the first test: strict options on, no `any`, nothing
  silencing an error (`typescript:strict`, `typescript:no-any`).
- Data from outside is `unknown` until a schema has parsed it
  (`typescript:parse-at-boundary`, `typescript:config-module`).
- Fail closed: throw `Error` objects, await every promise, handle failures
  in one place (`typescript:throw-errors`, `typescript:no-floating-promises`).
- Prefer the platform: built-in modules and web standards before a package;
  every dependency pinned by the lockfile (`typescript:platform-first`,
  `typescript:pinned-toolchain`).
- Entry points stay thin: a route or a component calls the domain and
  presents the result (`typescript:layout`).
- One command runs the whole gate and proves tests ran (`typescript:gate`).

## Layout

The layouts for the [service and web application shapes](../shapes/README.md).
The names below are invented.

### typescript:layout — entry points, domain and libraries are separate directories

```text
job-board/                         # a service
├── package.json                   # scripts, engines, packageManager
├── tsconfig.json
├── api/jobs.openapi.yaml          # the service's contract
├── migrations/                    # SQL migration pairs
├── src/
│   ├── main.ts                    # reads config, assembles, starts, shuts down
│   ├── config.ts                  # the only reader of the environment
│   ├── routes/                    # one file per resource: parse, call domain, respond
│   ├── domain/jobs/               # product rules; imports no framework
│   │   ├── cancel.ts
│   │   └── cancel.test.ts         # unit tests beside the module
│   ├── libs/store/                # database behind typed functions
│   └── api/generated/             # types generated from the schema; not edited
└── tests/                         # integration tests, by domain

job-board-web/                     # a web application
├── package.json
├── src/
│   ├── main.tsx                   # mounts the app
│   ├── routes/                    # one directory per URL
│   ├── components/                # views: render props, send events
│   ├── models/                    # state the views read
│   └── api/                       # the one client module, with generated types
└── tests/flows/                   # flows run in a browser against the built app
```

Service dependencies run from `routes` through `domain` to `libs`.
Browser routes compose components. Components send intents to models,
models call the API client, and the client imports no UI code
([`shapes:dependency-direction`](../shapes/README.md)).

Why: the same directories in every project let a reader find the route, the
rule and the query for any behaviour, and keep framework code out of the
domain.

Good: the trees above.

Bad:

```text
src/
├── index.ts          # server, routes, SQL and validation in one file
└── utils.ts
```

*Status:* proposed
*Check:* review.
*Detect:* search: framework imports in `src/domain/**/*.ts`.
*Applies:* service, web-app

## Style and comments

### typescript:strict — every strict compiler option is on, and nothing silences an error

`tsconfig.json` sets `strict`, `noUncheckedIndexedAccess`,
`exactOptionalPropertyTypes`, `noImplicitOverride` and
`noFallthroughCasesInSwitch`. The code has no `@ts-ignore` and no
`@ts-nocheck`; `@ts-expect-error` appears only with a comment that says why.

Why: each option finds a class of bug at compile time, and a silenced error
is a bug nobody will look at again.

Good:

```json
{ "compilerOptions": { "strict": true, "noUncheckedIndexedAccess": true, "exactOptionalPropertyTypes": true, "noImplicitOverride": true, "noFallthroughCasesInSwitch": true } }
```

Bad:

```ts
// @ts-ignore
const first = rows[0].name;
```

*Status:* proposed
*Check:* review `tsc --showConfig` for all five options and check suppression
comments. Run `tsc --noEmit` with that configuration.
*Detect:* search: `@ts-ignore|@ts-nocheck` in `src/**/*.{ts,tsx}`.

### typescript:no-any — no `any`; unknown data is `unknown`

No annotation, cast or generic argument is `any`. A value whose type is not
known is `unknown` and is narrowed before use. A cast with `as` changes a
type only when a check on the line before proves it.

Why: `any` turns the checker off for everything the value touches.

Good:

```ts
function label(value: unknown): string {
  return typeof value === "string" ? value : JSON.stringify(value);
}
```

Bad:

```ts
function label(value: any): string {
  return value.name.trim();
}
```

*Status:* proposed
*Check:* lint (`typescript:no-any`).
*Detect:* search: `:\s*any\b|\bas any\b|<any>` in `src/**/*.{ts,tsx}`.

### typescript:parse-at-boundary — data from outside is parsed by a schema before it is used

A request body, a response from another service, a file and a database row
with a JSON column are each parsed by a schema at the point they enter. The
rest of the code receives the parsed type. A value that does not match is
refused with a message that names the field.

Why: a type annotation on data from outside is a claim nobody checked; a
schema makes the claim true or stops the request.

Good:

```ts
const body = CancelRequest.parse(await request.json());   // throws with the field's name
return jobs.cancel(ctx, body.jobId);
```

Bad:

```ts
const body = (await request.json()) as CancelRequest;
```

*Status:* proposed
*Check:* review.
*Detect:* search: `\.json\(\)\)? as |JSON\.parse\([^)]*\) as ` in
`src/**/*.{ts,tsx}`.

### typescript:throw-errors — throw `Error` objects, and handle them in one place

Only `Error` and its subclasses are thrown. A failure a caller should handle
has its own class with the values a message needs. A service turns errors
into responses in one handler; a web application shows them at one
boundary. A `catch` that neither handles nor rethrows is not written.

Why: an `Error` carries a stack and a type that can be matched; a thrown
string carries neither, and a swallowed error leaves a request that silently
did nothing.

Good:

```ts
export class JobNotFound extends Error {
  constructor(readonly jobId: string) { super(`no job ${jobId}`); }
}
```

Bad:

```ts
try { await jobs.cancel(ctx, id); } catch {}
throw "not found";
```

*Status:* proposed
*Check:* review.
*Detect:* search: `throw ["']` and `catch\s*(\(\w*\))?\s*\{\s*\}` in
`src/**/*.{ts,tsx}`.

### typescript:no-floating-promises — every promise is awaited, returned or explicitly detached

A call that returns a promise is awaited or returned. Work that is meant to
run on its own is started through one helper that logs its failure.

Why: a promise nobody awaits fails without a trace, and its work may still
be running when the response has been sent.

Good:

```ts
await store.insertJob(job);
runDetached("send-receipt", () => mail.sendReceipt(job));
```

Bad:

```ts
store.insertJob(job);        // not awaited; a failure is lost
```

*Status:* proposed
*Check:* lint (`typescript:no-floating-promises`).
*Detect:* judgement: review promise calls in `src/`. Where typescript-eslint
is configured, run `no-floating-promises` with type information.

### typescript:named-exports — modules are ES modules with named exports

Code is ES modules. A module exports by name; there are no default exports,
except where a framework requires one for a route or a page. A directory's
`index.ts` re-exports only what other directories may import.

Why: a named export has one name everywhere it is used, so a search finds
every use and a rename is safe.

Good:

```ts
export function cancel(ctx: Context, jobId: string): Promise<Job> { /* … */ }
```

Bad:

```ts
export default async function (ctx, id) { /* … */ }
```

*Status:* proposed
*Check:* review.
*Detect:* search: `^export default` in `src/**/*.{ts,tsx}`, then judgement:
skip framework-required exports.

### typescript:doc-comments — every exported function and type has a TSDoc comment

Every export of `domain/` and `libs/` has a `/** … */` comment that says
what it does and which errors it throws.

Why: thrown errors are not in a TypeScript signature; the comment is the
only place a caller learns of them.

Good:

```ts
/**
 * Cancels a running job.
 * @throws JobNotFound when no job has this ID.
 */
export function cancel(ctx: Context, jobId: string): Promise<Job>
```

Bad:

```ts
export function cancel(ctx: Context, jobId: string): Promise<Job>
```

*Status:* proposed
*Check:* review.

## Build, dependencies and tooling

### typescript:pinned-toolchain — the runtime, the package manager and every package are pinned

`package.json` names the runtime version in `engines` and the package
manager in `packageManager`. The lockfile is committed, and every install
outside a developer's own experiment uses the lockfile as it is and fails if
it would change.

Why: an install that resolves versions afresh builds something nobody
tested.

Good:

```sh
npm ci            # fails when package.json and the lockfile disagree
```

Bad:

```sh
npm install       # in CI: rewrites the lockfile with whatever is newest
```

*Status:* proposed
*Check:* review.
*Detect:* search: `rg --pcre2 'npm install\b|pnpm install\b(?!.*--frozen-lockfile)'` in
`Makefile`, `.github/workflows/*.yml` and `scripts/`.

### typescript:platform-first — use the platform before a package

Use the runtime's built-in modules and web standards first: `fetch`,
`URL`, `crypto`, `node:test`, `node:fs`. A package enters at a named
boundary, wrapped in one module under `libs/`, with a reason in the pull
request that adds it.

Why: each package brings its own dependencies to review and update, and a
wrapped one can be replaced in one file.

Good:

```ts
import { createHash } from "node:crypto";
```

Bad:

```ts
import sha256 from "tiny-sha256-helper";   // node:crypto already does this
```

*Status:* proposed
*Check:* review.

### typescript:config-module — one module reads and validates the environment at startup

On the server one module reads the environment, parses it with a schema and exports a
typed, frozen configuration. Nothing else reads `process.env`. A missing or
malformed value stops startup with a message that names it.
In the browser, validate a separate allowlist of public values at build or
startup. Never import server configuration into the client bundle.

Why: configuration read where it is used fails late, in whichever request
first reaches it; read once, it fails before the service takes traffic.

Good:

```ts
// src/config.ts
export const config = Object.freeze(Config.parse(process.env));
```

Bad:

```ts
// src/routes/jobs.ts
const limit = Number(process.env.PAGE_LIMIT || 50);
```

*Status:* proposed
*Check:* review.
*Detect:* search: `process\.env|import\.meta\.env` in `src/**/*.{ts,tsx}`
outside `src/config.ts`.

### typescript:generated-api-types — API types are generated from the schema, never written by hand

The request and response types of a service's API are generated from its
schema file into a directory nobody edits
([`shapes:service-api-schema`](../shapes/README.md)), in the service and in
every client. The gate regenerates them and fails on a difference.

Why: hand-written copies of an API's types drift from the service one field
at a time.

Good:

```sh
npm run generate:api && git diff --exit-code src/api/generated/
```

Bad:

```ts
// src/api/types.ts, typed in by hand
export interface Job { id: string; state: string }
```

*Status:* proposed
*Check:* review.
*Applies:* service, web-app; capability: http-api, rpc-api, http-client

### typescript:format-lint — one formatter and one linter run as a gate

One formatter decides layout and one linter runs with type information.
Both run in the gate and fail on a difference. Which tools is open
([DECISIONS.md](DECISIONS.md)).

Why: a formatter ends layout review, and the lint rules are what check
several entries of this guide.

Good:

```sh
npm run format:check && npm run lint
```

Bad: a linter config that nothing runs.

*Status:* proposed
*Check:* review.

### typescript:gitignore — installed packages and compiler output stay out of git

Copy the entries of [.gitignore](.gitignore) into the repository's
`.gitignore`, with the general entries
([`git:no-generated-files`](../general/git.md)) and your own output paths.

Why: `node_modules/` is installed from the lockfile, and `dist/` and
`*.tsbuildinfo` are rewritten by every build.

Good:

```gitignore
node_modules/
dist/
*.tsbuildinfo
coverage/
```

Bad: `git status` lists `node_modules/` as untracked after `npm ci`.

*Status:* decided
*Check:* a repository check: the repository fails when a probe path for each
entry of [.gitignore](.gitignore) is not ignored there
(`typescript:gitignore`). A repository uses TypeScript or JavaScript as a
package when it tracks a `package.json`.

## Testing

### typescript:tests-beside — unit tests sit beside the module as `*.test.ts`

A module's unit tests are in `<module>.test.ts` beside it. Integration tests
that cross modules or start the service are under `tests/`, by domain
([`shapes:test-placement`](../shapes/README.md)). No test reaches the
network; a store test uses a temporary database.

Why: a test beside its module is found and moved with it, and a test that
needs the network fails for reasons that are not the code's.

Good:

```text
src/domain/jobs/cancel.ts
src/domain/jobs/cancel.test.ts
tests/jobs/cancel-end-to-end.test.ts
```

Bad:

```text
src/domain/jobs/cancel.ts
__tests__/all.test.ts
```

*Status:* proposed
*Check:* review.

### typescript:flow-tests — a web application's main flows run in a real browser

Each main flow of a web application has a test that builds the application,
serves it with a service started for the test, and drives it in a browser
([`shapes:app-flow-tests`](../shapes/README.md)). Elements are found by role
and name.

Why: component tests cannot show that routing, the API client and the
service work together.

Good:

```ts
await page.goto("/jobs?state=running");
await page.getByRole("button", { name: "Cancel job 42" }).click();
await expect(page.getByRole("row", { name: /42/ })).toContainText("cancelled");
```

Bad:

```ts
await page.click("div.row:nth-child(3) > span.x");
```

*Status:* proposed
*Check:* review.
*Applies:* web-app

### typescript:gate — one script runs the whole gate, and fails if no test ran

One command runs the type check, the format check, the linter, the unit
and integration tests and the build, and fails when the test runner found
no tests ([`shapes:green-command-proves`](../shapes/README.md)).

Why: one command is what a session runs before reporting done.

Good:

```sh
make test-all      # tsc --noEmit, format:check, lint, test, build
```

Bad:

```sh
npm test -- --passWithNoTests
```

*Status:* proposed
*Check:* review.
*Detect:* search: `passWithNoTests` in `package.json` and `Makefile`.

## Configurations

- [.gitignore](.gitignore): the TypeScript and JavaScript entries for a
  repository's `.gitignore`.
- A `tsconfig.json`, a formatter config and a linter config are to add when
  the tools are decided ([DECISIONS.md](DECISIONS.md)).
