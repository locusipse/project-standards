# Swift conventions

How we build, lay out, format, lint and test Swift apps for macOS and iOS.
This guide was written before the code it governs, from Apple's and the
Swift project's own guidance and the shared rules here, so every rule is
**proposed** until code confirms or changes it. The baseline is the latest
stable Swift release in Swift 6 language mode, SwiftUI for the interface and
Swift Package Manager for code and dependencies. Open questions are in
[DECISIONS.md](DECISIONS.md).

## Doctrine

- The app target is thin; behaviour lives in a local package that builds and
  tests without the app (`swift:core-package`, `swift:observable-models`).
- The compiler checks concurrency; nothing silences it (`swift:strict-concurrency`).
- Fail with a typed error and a message a user can act on, never with a
  crash from a forced unwrap (`swift:no-force`, `swift:typed-errors`).
- Prefer the standard library and the platform frameworks; a package enters
  pinned, at a named boundary (`swift:pinned-packages`).
- A green gate proves the tests ran, including the ones that launch the app
  (`swift:gate`, `swift:ui-flow-tests`).

## Layout

The layout for the [app shape](../shapes/README.md). The names below are
invented.

### swift:layout — an app is a thin app target over a local package

```text
photo-shelf/
├── Makefile                         # build, test, test-all, release
├── PhotoShelf/                      # the app target: entry point, views, assets
│   ├── PhotoShelfApp.swift          # @main: builds the models, shows the window
│   ├── Views/
│   └── PhotoShelf.entitlements
├── Packages/ShelfCore/              # a Swift package: everything that is not a view
│   ├── Package.swift
│   ├── Sources/
│   │   ├── ShelfDomain/             # product rules; imports no UI framework
│   │   ├── ShelfStore/              # files and database, behind typed functions
│   │   └── ShelfModels/             # @Observable models the views read
│   └── Tests/
│       ├── ShelfDomainTests/
│       └── ShelfStoreTests/
└── PhotoShelfUITests/               # flows that launch the built app
```

Why: a fixed place for views, models, domain and store lets a reader open
any app and find each; the package boundary is what keeps the app target
thin.

Good: the tree above.

Bad:

```text
PhotoShelf/
├── ContentView.swift                # views, networking and file access together
├── Helpers.swift
└── Manager.swift
```

*Status:* proposed
*Check:* review.
*Applies:* app

### swift:core-package — domain, store and models live in a local Swift package

Everything that is not a view lives in a Swift package inside the
repository. The domain target imports no UI framework. The app target
depends on the package and adds only the entry point, views and assets.
`swift test` in the package builds and tests it without the app.

Why: a package compiles and tests in seconds from the command line, and a
target that cannot import SwiftUI cannot grow view code.

Good:

```swift
// Packages/ShelfCore/Package.swift
.target(name: "ShelfDomain"),
.target(name: "ShelfStore", dependencies: ["ShelfDomain"]),
.target(name: "ShelfModels", dependencies: ["ShelfDomain", "ShelfStore"]),
```

Bad:

```swift
// PhotoShelf/Views/LibraryView.swift
import SQLite3      // the view opens the database itself
```

*Status:* proposed
*Check:* review.
*Detect:* search: `^import (SwiftUI|AppKit|UIKit)` in
`Packages/*/Sources/*Domain/**/*.swift`.
*Applies:* app

## Style and comments

### swift:strict-concurrency — Swift 6 language mode, with nothing silencing the checker

Every target builds in Swift 6 language mode. `@unchecked Sendable`,
`nonisolated(unsafe)` and `@preconcurrency` appear only with a comment that
says why the code is safe, and never to make an error go away.

Why: data races are found by the compiler only where it is allowed to look.

Good:

```swift
// Package.swift
swiftLanguageModes: [.v6]
```

Bad:

```swift
final class Cache: @unchecked Sendable {   // no lock, no comment
    var items: [String: Data] = [:]
}
```

*Status:* proposed
*Check:* review.
*Detect:* search: `@unchecked Sendable|nonisolated\(unsafe\)|@preconcurrency`
in `**/*.swift`, then judgement: the line has no comment giving the reason.

### swift:observable-models — models own view state and publish changes on the main actor

A model owns shared view state and publishes it on the main actor.
The default is an `@Observable` class. A reducer-backed store can own the
same state when a flow needs explicit transitions. A view reads the model and calls its methods; it keeps `@State` only
for what belongs to the view alone, such as focus or a sheet being open
([`shapes:app-views-render-state`](../shapes/README.md)).

Why: a model can be created and exercised in a test with no view; state
kept in a view can not.

Good:

```swift
@MainActor @Observable
final class LibraryModel {
    private(set) var photos: [Photo] = []
    func replace(with loaded: [Photo]) { photos = loaded }
}
```

Bad:

```swift
struct LibraryView: View {
    @State private var photos: [Photo] = []
    @State private var database: OpaquePointer?
}
```

*Status:* proposed
*Check:* review.
*Applies:* app

### swift:no-force — no forced unwrap, forced try or forced cast outside tests

Production code has no `!` unwrap, no `try!` and no `as!`. Unwrap with
`guard let`, propagate with `throws`, and cast with `as?`. Tests may force,
where a failure is what the test should report.

Why: each of the three turns an unexpected value into a crash in the user's
hands, with no message.

Good:

```swift
guard let url = URL(string: text) else { throw ImportError.badAddress(text) }
```

Bad:

```swift
let url = URL(string: text)!
let photos = try! decoder.decode([Photo].self, from: data)
```

*Status:* proposed
*Check:* review.
*Detect:* search: `try!|as!|\w!\s*[.)\n]` in `**/*.swift` outside `*Tests/`,
then judgement: the `!` is an unwrap, not a negation.

### swift:typed-errors — failures are typed errors that reach the user or the log

A module that can fail defines an `Error` enum for its failures, with the
values a message needs. Every `catch` shows the error to the user, logs it,
or rethrows it; none is empty.

Why: an error with a type and values can be shown as a sentence and matched
in a test; a swallowed one leaves a feature that silently did nothing.

Good:

```swift
enum ImportError: Error { case badAddress(String), unreadable(URL) }

do { try await model.importFolder(url) }
catch { alert = AlertText(error) }
```

Bad:

```swift
do { try await model.importFolder(url) } catch { }
```

*Status:* proposed
*Check:* review.
*Detect:* search: `catch\s*\{\s*\}` in `**/*.swift`.

### swift:format — `swift format` decides layout

`swift format` with the repository's `.swift-format` decides layout. The
gate runs `swift format lint --strict --recursive .` and fails on a
difference.

Why: a formatter ends layout review, and a gate keeps the tree formatted.

Good:

```sh
swift format lint --strict --recursive .
```

Bad: each file follows the habits of whoever last edited it.

*Status:* proposed
*Check:* lint (`swift:format`).
*Detect:* lint: `swift format lint --strict --recursive .`

### swift:doc-comments — public comments explain contracts a signature leaves open

Use `///` to document public invariants, side effects, failure conditions
and ownership that the signature leaves open. Skip comments that merely
repeat a name.

Why: the package's public surface is what the app and the tests build
against; a contract that is not written is guessed.

Good:

```swift
/// Opens the library at `url`, migrating older formats.
/// - Throws: `StoreError.newerFormat` when the data was written by a later version.
public static func open(at url: URL) throws -> LibraryStore
```

Bad:

```swift
public static func open(at url: URL) throws -> LibraryStore
```

*Status:* proposed
*Check:* review.
*Detect:* search: `^\s*public ` lines in `Packages/*/Sources/**/*.swift` not
preceded by a `///` line, then judgement: check for an unstated contract.

### swift:logger — log through `Logger`, never `print`

Diagnostics go through `os.Logger` with a subsystem and a category, in the
shape [logging](../general/logging.md) gives. `print` appears only in
command-line tools, for their output.

Why: `Logger` records level, category and privacy, and reaches the system
log from a shipped app; `print` reaches nothing a user can send back.

Good:

```swift
private let log = Logger(subsystem: "example.photo-shelf", category: "import")
log.error("import failed: \(error.localizedDescription, privacy: .public)")
```

Bad:

```swift
print("import failed", error)
```

*Status:* proposed
*Check:* review.
*Detect:* search: `\bprint\(` in `**/*.swift` outside `*Tests/`.
*Applies:* app

## Build, dependencies and tooling

### swift:pinned-packages — packages are few, pinned exactly, and `Package.resolved` is committed

A third-party package enters only at a named boundary, wrapped in one target
of the core package, with a reason in the pull request that adds it. It is
required by exact version, and `Package.resolved` is committed.

Why: the standard library and the platform cover most needs; each package
is code to review and update, and an unpinned one changes the build without
a commit.

Good:

```swift
.package(url: "https://example.com/sqlite-wrapper.git", exact: "3.2.1"),
```

Bad:

```swift
.package(url: "https://example.com/sqlite-wrapper.git", branch: "main"),
```

*Status:* proposed
*Check:* review.
*Detect:* search: `branch:|from:|\.upToNext` in `**/Package.swift`.
*Applies:* app

### swift:entitlements-minimal — each entitlement is needed and explained

The entitlements file holds only what a feature needs, and the guide lists
each entitlement with the feature that needs it.

Why: an entitlement nobody can explain is attack surface and a review
question at every release.

Good:

```markdown
| Entitlement | Needed for |
|---|---|
| `com.apple.security.files.user-selected.read-write` | Importing a folder the user picks |
```

Bad: the entitlements file grants network client, network server and full
disk access "to be safe".

*Status:* proposed
*Check:* review.
*Applies:* app

### swift:scripted-release — `make release` produces a signed artifact for the distribution channel

`make release VERSION=<version>` builds the archive with `xcodebuild`,
signs it and records its SHA-256. For direct macOS distribution, submit
the Developer ID build with `notarytool` and staple before hashing. For
iOS or Mac App Store distribution, validate and submit the store archive
([`shapes:app-scripted-release`](../shapes/README.md)). Credentials come
from the keychain or the environment, never from the repository.

Why: the release is then the same every time and can be read in a diff.

Good:

```sh
make release VERSION=1.4.0
```

Bad: a signing certificate's password in `scripts/release.sh`.

*Status:* proposed
*Check:* review.
*Applies:* app; scope: production

### swift:gitignore — build output and per-user Xcode state stay out of git

Copy the entries of [.gitignore](.gitignore) into the repository's
`.gitignore`, with the general entries
([`git:no-generated-files`](../general/git.md)) and your own output paths.

Why: `.build/` and `DerivedData/` are rewritten by every build, and
`xcuserdata/` differs on every machine.

Good:

```gitignore
.build/
DerivedData/
xcuserdata/
```

Bad: `git status` lists `xcuserdata/` as modified after opening the project.

*Status:* proposed
*Check:* review.

## Testing

### swift:swift-testing — unit tests use Swift Testing, in the package

Unit tests are Swift Testing `@Test` functions in the core package's test
targets, one test target per source target. They run with `swift test` and
touch only temporary directories.

Why: tests in the package run without building the app, so they are run
often.

Good:

```swift
@Test func renamingKeepsTheIdentifier() throws {
    let store = try LibraryStore.open(at: temporaryDirectory())
    let id = try store.add(Photo(name: "a"))
    try store.rename(id, to: "b")
    #expect(try store.photo(id).name == "b")
}
```

Bad: the only tests are in the app's test target and need the simulator to
check a pure function.

*Status:* proposed
*Check:* review.

### swift:ui-flow-tests — each main flow has a UI test that launches the app

Each flow that is the app's purpose has an XCUITest that launches the built
app with a fresh data directory, drives it and asserts on what is shown
([`shapes:app-flow-tests`](../shapes/README.md)). Elements are found by
accessibility identifier, not by their text.

Why: only a launched app proves the views, models and store are wired
together, and identifiers survive a change of wording.

Good:

```swift
app.launchArguments = ["-dataDirectory", scratch.path]
app.launch()
app.buttons["import-button"].click()
#expect(app.tables["photo-list"].tableRows.count == 3)
```

Bad:

```swift
app.buttons["Import Photos…"].click()   // breaks when the label is reworded
```

*Status:* proposed
*Check:* review.
*Applies:* app

### swift:gate — one target runs the whole gate, and fails if no test ran

`make test` runs the package tests. `make test-all` runs the format lint,
the package tests, a build of the app and the UI tests, and fails when a
step found no tests
([`shapes:green-command-proves`](../shapes/README.md)).

Why: one command is what a session runs before reporting done, and a gate
that passes when nothing ran proves nothing.

Good:

```sh
make test-all
```

Bad:

```sh
xcodebuild test -scheme PhotoShelf || true
```

*Status:* proposed
*Check:* review.
*Applies:* app

## Configurations

- [.gitignore](.gitignore): the Swift entries for a repository's
  `.gitignore`.
- `.swift-format`: to add when the line width is decided
  ([DECISIONS.md](DECISIONS.md)).
