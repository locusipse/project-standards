# TypeScript: open decisions

Questions about the TypeScript rules that are not settled. The owner
decides; the guide then states the rule and this list drops the item.

1. **Runtime.** Node.js at the current long-term-support release, or another
   runtime. It decides the built-in modules `typescript:platform-first`
   names.
2. **Package manager.** npm, or pnpm.
3. **Formatter and linter.** One tool for both, or a formatter with
   typescript-eslint. Several *Detect:* lines name typescript-eslint rules
   and change with this.
4. **Test runner.** The runtime's built-in runner, or a third-party one.
5. **Schema library.** Which library parses data at the boundary
   (`typescript:parse-at-boundary`), and whether its schemas or the OpenAPI
   file is the source for request types.
6. **Service framework.** The runtime's own HTTP server with a small router,
   or a framework.
7. **Web framework.** Which user-interface library and which router a web
   application uses, and whether pages render on the server.
8. **Database access.** SQL in a store module with
   [SQL migrations](../general/sql-migrations.md), or an ORM.
9. **Line width.** 100, 120, or match another language's limit.
