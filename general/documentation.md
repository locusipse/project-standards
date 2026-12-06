# Documentation

## Keeping docs current

- **Same change as the code.** A change that alters behaviour, an interface,
  a command, a configuration, a status or a limit updates the docs that
  describe it in the same commit.
- **One source of truth per fact.** Link to it; don't copy it. Keep one
  detailed explanation in `docs/` and link to it from the entry points.
- **Register every doc.** A new README, guide or spec gets a row in the
  repository's context routing table (in its `AGENTS.md`) or a link from a
  document that has one.
- **State what is built, not what is planned, as fact.** Mark proposals as
  proposed and date status lines (`Status (2026-12-05): …`). Keep current
  behaviour, planned work and historical results apart.
- **Links across repositories use GitHub URLs**
  (`https://github.com/locusipse/<repo>/blob/<branch>/<path>`). Relative links
  between clones break on GitHub.
- **Check before finishing.** Check every changed link, command, diagram and
  claim against the files it describes.

## Writing

- Write for someone new to the area. Lead with the purpose, define unfamiliar
  terms, and use concrete examples.
- Use Mermaid when a workflow, a state machine or an ownership boundary is
  easier to follow as a diagram. Keep diagrams in step with the code.
- For claims about results (evals, benchmarks), name the evidence and the
  scope it supports.

## Where docs go

| Kind | Location |
|---|---|
| What the repository is and how to start | `README.md` |
| Rules and routing for agents and people working in it | `AGENTS.md` (`CLAUDE.md` links to it); see [agent-guides.md](agent-guides.md) |
| Architecture, data model, CLI, dependencies, toolchain | `docs/<topic>.md` |
| Decisions | `docs/adr/NNNN-<title>.md`, indexed in `docs/adr/README.md` |
| API contracts | In the code, in the form the language guide requires (Doxygen `///` for C++) |

## Sources

From the locumipsum workspace guide and the guides of centurion-engine and
planar, as of December 2026.
