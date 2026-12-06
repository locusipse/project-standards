# Adoption

Which standards each repository follows, and where it differs. Update this
when a standard changes or a repository adopts one.

| Repository | C++ | Agent guide | Known differences |
|---|---|---|---|
| centurion-engine | Copy of `rdrsss/conventions-cpp` at `a5e4c1d` in `docs/conventions/` | `AGENTS.md` and `CLAUDE.md` as two copies | — |
| centurion | Links to centurion-engine's copy | `AGENTS.md` and `CLAUDE.md` as two copies | — |
| impulsor | Follows centurion-engine's copy | `AGENTS.md` and `CLAUDE.md` as two copies | Its guide says data members of plain structs take a trailing underscore; [cpp-style](../cpp/docs/cpp-style.md#naming) says bare `snake_case`. Owner to decide which. |
| planar | — (Python, Markdown) | `CLAUDE.md` links to `AGENTS.md` | — |
| products | — (documents) | `CLAUDE.md` links to `AGENTS.md` | — |
| media-vault (`rdrsss`) | — (Swift) | `AGENTS.md` | — |

## To do when the repositories move to locusipse

- Point centurion-engine's `docs/conventions/` at this repository's `cpp/`
  instead of `rdrsss/conventions-cpp`, and archive `rdrsss/conventions-cpp`
  with a link here.
- Replace the duplicate `CLAUDE.md` files with symlinks.
