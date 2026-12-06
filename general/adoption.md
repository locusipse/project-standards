# Adoption

Which standards each repository follows, and where it differs. Update this
when a standard changes or a repository adopts one.

| Repository | Languages | Follows | Agent guide | Known differences |
|---|---|---|---|---|
| centurion-engine | C++, Lua | [cpp](../cpp/README.md), [lua](../lua/README.md), [shell](../shell/README.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| centurion | C++, Lua | cpp, lua, shell | `CLAUDE.md` links to `AGENTS.md` | — |
| impulsor | C++, Lua | cpp, lua, shell | `CLAUDE.md` links to `AGENTS.md` | — |
| planar | Python, Markdown plugins | [python](../python/README.md), [plugins](../plugins/README.md), shell | `CLAUDE.md` links to `AGENTS.md` | Manifests still name `rdrsss/planar` ([plugins decision 5](../plugins/DECISIONS.md)) |
| products | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| workspace | Shell | shell | `CLAUDE.md` links to `AGENTS.md` | — |
| locusipse.com | Hugo templates, CSS, Python (`scripts/engrave.py`) | python, shell | `CLAUDE.md` links to `AGENTS.md` | No Hugo or web guide yet |
| .github, .github-private | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| media-vault (`rdrsss`) | Swift | — (Swift guide to write) | `AGENTS.md` | — |

Every repository follows [git](git.md) (sign-off on every commit, red test
before every bug fix), [documentation](documentation.md) and
[agent guides](agent-guides.md).

## History

- 2026-12-06: [git](git.md) now lets a session merge a pull request on the
  owner's explicit instruction, and requires a merged branch to be deleted on
  the remote and locally. The repositories' guides still say "the owner
  merges", which stays true as the default and needs no change. One document
  differs: workspace's `docs/methodology.md` says sessions never merge, and
  needs the exception added. No repository has "Automatically delete head
  branches" turned on.
- 2026-12-06: the C++ guide now says public fields take a trailing
  underscore, matching the engine and impulsor. centurion-engine's copy of
  the guide (`docs/conventions/`, from `rdrsss/conventions-cpp`) was replaced
  with links to `cpp/` here. Sign-off and red tests became org-wide.
  The repositories' guides were brought in line in one PR each.
