# graph.json schema

`graph.json` is produced by `build_graph.py` (Python 3 standard library only, about 7 s). It contains:

```
{
  "meta":    {...},          # builds, duplicate module names, missing files, unresolved #includes
  "nodes":   [ {id, kind, name, ...}, ... ],
  "edges":   [ {src, dst, type, ...}, ... ],
  "indexes": { "namelists": [...], "diagnostics": [...], "tracers": [...], "input_files": [...] }
}
```

All names are **lower-case**, because Fortran is case-insensitive. All `file` paths are relative to `src/`.

## Node kinds and ids

| kind | id pattern | notable attributes |
|---|---|---|
| `file` | `file:<path>` | `lines`, `builds` (which `extra/model/*/path_names` list it), `cpp_flags` (macros tested), `data_table`, `test`, `include_only` (only pulled in via `#include`) |
| `module` | `module:<name>`; or `module:<name>@<path>` when the name is defined in more than one file | `file`, `line`, `end_line`, `description` (from source comments), `builds`, `public` (exported names), `default_private`, `public_variables` [{name,type,attrs,init}], `cpp` (guard around the whole module) |
| `program` | `program:<name>` | as module |
| `subroutine` / `function` | `proc:<module>[@path]::<proc>[::<inner>]`; `proc:<name>@<file>` for procedures outside any module | `module`, `file`, `line`, `end_line`, `args` [{name,type,intent,optional}], `result`, `public`, `description`, `cpp` |
| `generic` | `generic:<module>::<generic>` | `specifics` (list of specific procedure names), `line` |
| `namelist` | `namelist:<group>` | `module`, `file`, `line`, `variables` [{name,type,dims,default}] |
| `diag_field` | `diag:<module>/<field>` | `module_arg` (the 1st argument of `register_diag_field`, usually `mod_name`), `long_name`, `units`, `static`, `id_var`, `sent_data` [{data, procedure, line, file}] (the `send_data` calls that use the same id variable) |
| `tracer` | `tracer:<name>` | a tracer looked up with `get_tracer_index(MODEL_ATMOS,'name')` |
| `external` | `external:<name>` | a call target not defined in `src/`: MPI, SHMEM, intrinsics, the absent SOCRATES core, or legacy modules missing from the tree |
| `external_module` | `external_module:<name>` | a `use`d module not in `src/` (netcdf, mpi, SOCRATES `def_*` modules, ...) |

## Edge types

| type | src → dst | attributes |
|---|---|---|
| `defines` | file → module/program | |
| `contains` | module/proc → proc/generic | |
| `uses` | module/proc → module | `only` (list, or null for all public names), `renames` {local: remote}, `line`, `file`, `cpp`, `ambiguous` (other candidate ids when the module name is duplicated) |
| `calls` | proc → proc/generic/external | `line`, `file`, `cpp` (preprocessor condition stack, e.g. `!RRTM_NO_COMPILE`), `via` (`host`, `use:<module>`, `external_procedure`, `unresolved`), `function_ref` (true when found as a function reference rather than `call`) |
| `specific` | generic → proc | |
| `includes` | file → file | `#include` |
| `reads_namelist` | module → namelist | |
| `registers_diag` | proc/module → diag_field | `line` |
| `queries_tracer` | proc → tracer | `line`, `file` |

## How the resolution works, and its limits

- **Preprocessor.** `#if`/`#ifdef` are *not* evaluated. Every branch is kept and labelled with its condition in `cpp`. Object-like `#define`s are expanded, which recovers the real names of the templated mpp procedures. Procedures written in `.inc`/`.h` files are attributed to the module that includes them, and their `file` is the include file.
- **Module names.** These are resolved per build. When a module name is defined in several files (`atmosphere_mod`, `parkind`, `mcica_random_numbers`, `rrtmg_*_rad`), the candidate compiled into the same build as the referencing file is chosen, preferring the nearest directory.
- **Calls.** A call is resolved by searching, in order: the procedures the unit contains; its host's procedures and generics; `use` statements (respecting `only` lists and `=>` renames); public names that a used module re-exports from its own `use`s; and finally procedures outside any module.
- **Function references.** These are found heuristically, as an identifier followed by `(` that resolves to a project *function* (or to a generic with a function specific), unless a local variable of that name shadows it. Intrinsic functions are not recorded.
- **Not resolved.** Type-bound procedure calls, procedure pointers, and generic dispatch to a particular specific (the edge points to the generic, and `specific` edges list all candidates).
- **Descriptions.** The `description` fields are heuristic: the first comment block inside, or just before, the unit. Occasionally they belong to a neighbouring routine.
- **Data-table files.** The `rrtmg_*_k_g.f90` and `rr*_kg*.f90` files are pure coefficient tables. They are flagged `data_table` and can be ignored.
