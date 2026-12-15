# Swift: open decisions

Questions about the Swift rules that are not settled. The owner decides; the
guide then states the rule and this list drops the item.

1. **The Xcode project.** Commit the `.xcodeproj`, or generate it from a
   manifest and commit only the manifest.
2. **Deployment target.** The oldest operating system release an app
   supports: the current one only, or the current and the one before.
3. **Persistence.** For an app's own data: SQLite through a small wrapper
   with [SQL migrations](../general/sql-migrations.md), or the platform's
   object store.
4. **Model architecture.** Plain `@Observable` models (`swift:observable-models`,
   proposed), or a unidirectional store with reducers.
5. **Line width.** 120, or match another language's limit.
6. **Distribution.** Direct download with a Developer ID and notarization,
   the App Store, or both; it decides what `make release` produces
   (`swift:scripted-release`).
7. **Sandbox.** Whether every app ships sandboxed, or only those sold
   through the App Store.
