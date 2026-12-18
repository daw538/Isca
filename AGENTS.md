# Notes for AI coding agents

Before reading or modifying the Fortran model in `src/`, read **`docs/knowledge_graph/README.md`**. It covers:
- the architecture, the run-time call tree, the build configurations and the Python↔Fortran contract;
- a "where to change what" table, with links to hand-written, line-cited subsystem docs (`docs/knowledge_graph/subsystems/`).

For exact lookups, use the query CLI rather than grepping or reading large files:

    python3 docs/knowledge_graph/query.py callers <procedure> --build isca
    python3 docs/knowledge_graph/query.py nml <namelist-variable-or-group>
    python3 docs/knowledge_graph/query.py diag <diagnostic-field>

`query.py` builds `graph.json` automatically if it is missing (about 10 s). After changing Fortran, regenerate the graph with `python3 docs/knowledge_graph/build_graph.py`. If behaviour, order or switches changed, also update the affected `docs/knowledge_graph/subsystems/*.md`.

## Repository workflow (public repo vs personal fork)

The public-facing model is the ExeClim organisation's Isca repo, `ExeClim/Isca` — this checkout (`Isca_ExeClim`) has `origin = git@github.com:ExeClim/Isca.git`. Do not push development branches or open PRs against `ExeClim/Isca` from here. Instead, develop on a personal fork and its branches — e.g. the sibling checkout `../Isca_daw538` (`origin = git@github.com:daw538/Isca.git`, a GitHub fork of `ExeClim/Isca`) — keep that fork synced with `ExeClim` master, and open pull requests from the fork's branches into `ExeClim/Isca`.
