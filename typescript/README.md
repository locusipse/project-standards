# TypeScript and JavaScript conventions

This guide holds one rule so far: what a TypeScript or JavaScript project
keeps out of git. The rest of the guide is to write, through proposals
([AGENTS.md](../AGENTS.md#writing-a-language-guide)).

## Configurations

- [.gitignore](.gitignore): the TypeScript and JavaScript entries for a
  repository's `.gitignore`.

## Build and tooling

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
