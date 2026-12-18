# Isca Fortran knowledge graph (start here)

This directory is a map of the Fortran model in `src/`. It is written for AI coding agents (any provider) and for human developers. Read it **before** opening the Fortran: it tells you which file and line to read, and records non-obvious behaviour that would otherwise cost a lot of reading to rediscover.

It has three layers. Use the cheapest one that answers your question.

| layer | what | when to use |
|---|---|---|
| **1. This README** | architecture, run-time call tree, where to change what | always read first (about 5 min) |
| **2. `subsystems/*.md`** | hand-written, line-cited drill-downs: order of operations, data flow, switches, gotchas, extension recipes | before modifying a subsystem |
| **3. `query.py` + `graph.json` + `generated/`** | machine-extracted facts: every module, procedure, signature, `use`, call (with line and `#ifdef` context), namelist (with defaults), diagnostic field, build membership | exact lookups: "who calls X", "default of namelist var Y", "which module outputs diag Z" |

Line numbers were current at commit `d1321ac` (August 2026). If code has changed since then, regenerate layer 3 (`python3 docs/knowledge_graph/build_graph.py`, about 7 s, standard library only). Treat line numbers in layer 2 as approximate, and re-locate them with `query.py info <name>` or grep.

---

## 1. Quick queries (`query.py`)

```bash
Q="python3 docs/knowledge_graph/query.py"
$Q callees idealized_moist_phys --build isca      # ordered physics calls in one step, with line and #ifdef
$Q callers surface_flux -d 3 --build grey         # who calls it, 3 levels up
$Q path atmos_model run_socrates --build socrates # shortest call chain
$Q nml do_rrtm_radiation                          # namelist group, owner module, type, default
$Q nml mixed_layer_nml                            # whole group with defaults
$Q diag precipitation                             # diag_table (module, field) pair, units, what array is sent
$Q uses idealized_moist_phys_mod                  # imports (with only-lists and #ifdefs)
$Q usedby constants_mod
$Q info gcm_vert_diff_down                        # signature: args, types, intent
$Q find 'rad'                                     # regex search over all node names
$Q build socrates                                 # modules compiled in a build
```

- `--build <name>` restricts results to code compiled in that build. **Always pass it.** Several module names exist in more than one file, and some code is compiled by no build at all (e.g. `ras/moist_processes.f90`).
- Utility calls (`error_mesg`, `send_data`, `mpp_pe`, ...) are hidden unless `--all` is given.
- `graph.json` is described in [`SCHEMA.md`](SCHEMA.md). Auto-generated reference pages:
  - [`generated/module_index.md`](generated/module_index.md): every module, with file, size and builds.
  - `generated/modules/<module>.md`: per-module page with uses, used-by, public API, signatures, callers/callees, namelists, diagnostics.
  - [`generated/namelists.md`](generated/namelists.md): all namelist declarations — 73 distinct groups across 76 `namelist /.../` statements (`atmosphere_nml` is declared separately in each of the three driver files, `interpolator_nml` also in a test program) — with defaults.
  - [`generated/diagnostics.md`](generated/diagnostics.md): all diag fields, as the diag_table `(module, field)` pairs.
  - [`generated/builds.md`](generated/builds.md): build ↔ file matrix and CPP flags.
  - [`generated/tracers_and_files.md`](generated/tracers_and_files.md): tracers looked up by name, and literal input-file names.

---

## 2. What is in `src/`

| directory | lines | role |
|---|---|---|
| `atmos_solo/atmos_model.F90` | 0.4k | **main program** `atmos_model`: time loop, calendar, calls `atmosphere_init/atmosphere/atmosphere_end` |
| `atmos_spectral/driver/solo/` | 2.8k | `atmosphere.F90` (driver, time levels), **`idealized_moist_phys.F90` (physics orchestrator)**, `mixed_layer.F90` (slab ocean / surface temperature) |
| `atmos_spectral/model/` | 4.9k | spectral dynamical core (`spectral_dynamics.F90`, implicit, leapfrog, pressure/geopotential, damping, FV advection, fixers) |
| `atmos_spectral/tools/` | 3.2k | spherical-harmonic transforms, Gaussian grid, FFT, spectral parallel domains |
| `atmos_spectral/init/` | 2.6k | vertical coordinate, initial conditions, topography |
| `atmos_column/` | 1.5k | single-column replacement for the dynamical core (`-DCOLUMN_MODEL`) |
| `atmos_spectral_barotropic/`, `atmos_spectral_shallow/` | 1.4k + 1.5k | alternative `atmosphere_mod` for the barotropic and shallow-water builds |
| `coupler/surface_flux.F90` | 1.1k | bulk surface fluxes and their implicit derivatives |
| `atmos_param/` | 206k (about 140k of it RRTMG coefficient tables) | physics schemes: convection, condensation, clouds, radiation (grey/RRTMG/SOCRATES interface), boundary layer, drag, Held–Suarez forcing, q-flux |
| `atmos_shared/` | 4.4k | `interpolator` (time-varying climatology files), `vert_advection` |
| `shared/` | 71k | GFDL FMS infrastructure: mpp (MPI), fms/fms_io, diag_manager, time_manager, field/tracer manager, constants, sat_vapor_pres, astronomy, interpolation, topography |
| `extra/model/<build>/` | | `path_names` (the file list compiled per build) and `field_table` (tracers) |
| `extra/python/isca/` | | Python front end: `codebase.py` (builds), `experiment.py` (writes input.nml, diag_table and field_table, then runs) |

The SOCRATES radiation core (`atmos_param/socrates/src/trunk`) is **not in the repository**. `codebase.py` symlinks it from `$GFDL_SOC` at build time. Only the interface in `atmos_param/socrates/interface/` is in the graph.

---

## 3. Builds

`src/extra/python/isca/codebase.py` defines one class per build. Each compiles `src/extra/model/<name>/path_names` with extra CPP flags on top of `-Duse_libMPI -Duse_netCDF -Duse_LARGEFILE -DINTERNAL_FILE_NML -DOVERLOAD_C8`.

| build | class / executable | extra flags | radiation available |
|---|---|---|---|
| `isca` | IscaCodeBase / isca.x | `-DSOC_NO_COMPILE` | grey + RRTMG |
| `grey` | GreyCodeBase / grey_isca.x | `-DRRTM_NO_COMPILE -DSOC_NO_COMPILE` | grey |
| `dry` | DryCodeBase / held_suarez.x | as grey | grey (normally run with Held–Suarez `hs_forcing`) |
| `socrates` | SocratesCodeBase / soc_isca.x | `-DRRTM_NO_COMPILE` | grey + SOCRATES |
| `column` | ColumnCodeBase / column_isca.x | `-DCOLUMN_MODEL -DSOC_NO_COMPILE` | grey + RRTMG, single column |
| `socrates_column` | SocColumnCodeBase / soc_column_isca.x | `-DCOLUMN_MODEL -DRRTM_NO_COMPILE` | grey + SOCRATES, single column |
| `barotropic` / `shallow` | BarotropicCodeBase / ShallowCodeBase | none | none (separate drivers) |

The **physics choice is a run-time namelist decision** inside one executable. The CPP flags only remove code that cannot be compiled: if a switch selects a scheme that was compiled out, the run stops with a FATAL error at init.

---

## 4. Run-time call tree (solo spectral model)

```
atmos_model (program)                                   atmos_solo/atmos_model.F90:22
├─ constants_init, fms_init, atmos_model_init            :115-117
│   └─ atmosphere_init                                   atmos_spectral/driver/solo/atmosphere.F90:120
│       ├─ spectral_dynamics_init  [or column_init under COLUMN_MODEL]   (restart or cold start, vert coord, ICs)
│       ├─ idealized_moist_phys_init   if atmosphere_nml:idealized_moist_model   idealized_moist_phys.F90:344
│       │    (reads idealized_moist_phys_nml; picks convection/radiation/BL schemes; calls their *_init,
│       │     mixed_layer_init, surface_flux_init, vert_diff_init, ... ; registers diagnostics)
│       └─ hs_forcing_init             otherwise (Held–Suarez / dry)
├─ time loop: atmosphere(Time)                           atmosphere.F90:276
│   ├─ zero tendencies dt_ug, dt_vg, dt_tg, dt_psg, dt_tracers
│   ├─ idealized_moist_phys(... previous, current, dt_*)  idealized_moist_phys.F90:879
│   │    convection (QE/Betts-Miller/dry/RAS) → large-scale condensation → simple clouds
│   │    → grey rad (down) → surface_flux → grey rad (up) | RRTMG | SOCRATES → local heating
│   │    → [gp_surface + Rayleigh bottom drag] → damping_driver → vert_turb_driver
│   │    → gcm_vert_diff_down → mixed_layer (implicit SST) → gcm_vert_diff_up → bucket hydrology
│   │   OR hs_forcing(...)                                hs_forcing.F90:149
│   ├─ spectral_dynamics(... dt_*)  [or column()]        spectral_dynamics.F90:783
│   │    nonlinear terms → semi-implicit → hyperdiffusion → leapfrog → tracers → mass/energy/water fixers
│   │    → swap own time levels → Robert/RAW filter
│   ├─ compute_pressures_and_heights (future level)
│   └─ spectral_diagnostics; previous=current; current=future
└─ atmos_model_end → atmosphere_end (restarts) → fms_io_exit (restart files actually written) → fms_end
```

Detail, with line numbers:
- driver: [`subsystems/driver_and_timestepping.md` §3](subsystems/driver_and_timestepping.md);
- the 25-row ordered physics table: [`subsystems/moist_physics_and_convection.md` §3b](subsystems/moist_physics_and_convection.md);
- dynamics: [`subsystems/spectral_dynamical_core.md` §3](subsystems/spectral_dynamical_core.md).

### Key conventions that cut across files
- **Leapfrog time levels.** State arrays are `(is:ie, js:je, nlev, 2)`; tracers are `(..., 2, ntr)`. Physics reads the **`previous`** level (and pressures/heights at `current`) and returns **rates** (per second) in `dt_ug, dt_vg, dt_tg, dt_tracers`. `delta_t = 2*dt_atmos`, or `dt_atmos` on the first step.
- **Tendencies accumulate** (`dt_tg = dt_tg + ...`), with one exception: `gcm_vert_diff_up` **overwrites** the T and q tendencies with the implicitly diffused total. New physics must therefore be added *before* `gcm_vert_diff_down` (to be diffused) or *after* `gcm_vert_diff_up`. See [`surface_and_boundary_layer.md`](subsystems/surface_and_boundary_layer.md).
- **Humidity** is a tracer. Its index is `nsphum = get_tracer_index(MODEL_ATMOS,'sphum')` and it lives in `grid_tracers`/`dt_tracers`. A field_table without `sphum`/`mix_rat` makes `dry_model=.true.`.
- **Surface coupling is implicit.** `surface_flux` returns fluxes plus derivatives; `vert_diff` down-sweep → `mixed_layer` solves the surface energy budget → up-sweep.
- **Diagnostics.** The diag_table *module* name is the string passed to `register_diag_field`, **not** the Fortran module name. For example `idealized_moist_phys` registers as `"atmosphere"`, `spectral_dynamics` as `"dynamics"`, `two_stream_gray_rad` as `"two_stream"`, and RRTM as `"rrtm_radiation"`. Look them up with `query.py diag <field>`.
- **Decomposition.** Physics receives the compute-domain slabs `is:ie, js:je` (latitude-band decomposition). Global reductions must use `mpp_sum/mpp_max` or `global_integral`.

---

## 5. Python ↔ Fortran contract

| Python (`src/extra/python/isca`) | file in run dir | Fortran consumer |
|---|---|---|
| `Experiment.namelist` (f90nml dict) | `input.nml` | every `*_init` reads its `&group` from the internal `input_nml_file` (`-DINTERNAL_FILE_NML`). Group and variable names must match `generated/namelists.md`. |
| `Experiment.diag_table` / `DiagTable.add_field(module, name)` | `diag_table` | `diag_manager_mod` (`shared/diag_manager/diag_table.F90`); `module` = the diag_table module string above |
| `src/extra/model/<build>/field_table` (copied) | `field_table` | `field_manager`/`tracer_manager`: tracers and their advection options |
| `Experiment.inputfiles` | `INPUT/*.nc` | `interpolator_mod` / `fms_io` read_data (SST, ozone, q-flux, land, topography) |
| restart handling | `INPUT/*.res.nc` → `RESTART/*.res.nc` | `atmosphere`, `spectral_dynamics`, `mixed_layer` restart I/O |
| `CodeBase.compile_flags`, `path_names` | build dir | which files and `#ifdef` branches are compiled |

Silent failures to know about (details in the subsystem docs):
- **Namelist reading is not checked everywhere.** A misspelt *group* is ignored everywhere. A misspelt *variable* is dropped silently in groups read without `check_nml_error`: `atmosphere_nml`, `fms_nml`, `fms_io_nml`, `mpp_nml`, `mpp_io_nml`.
- **Type mismatches are FATAL.** Writing a Python float into an INTEGER namelist variable stops the run (this was the `tcmax` crash).

---

## 6. Where to change what

| task | start at | doc |
|---|---|---|
| Add a new physics scheme with a namelist switch, tendencies and diagnostics | `idealized_moist_phys.F90` (namelist about :166; init select about :757; step select about :920; end about :1512) | [moist_physics §7](subsystems/moist_physics_and_convection.md) (step-by-step recipe) |
| Add or modify convection or condensation | `atmos_param/{qe_moist_convection,betts_miller,ras,dry_convection,lscale_cond}` | [moist_physics §3d](subsystems/moist_physics_and_convection.md) |
| Clouds (diagnostic, or radiatively active via SOCRATES) | `atmos_param/cloud_simple/*` | [moist_physics §3e](subsystems/moist_physics_and_convection.md), [radiation](subsystems/radiation.md) |
| Radiation: grey absorbers, RRTM gases, SOCRATES spectral files, solar geometry, orbits | `two_stream_gray_rad.F90`, `rrtm_radiation.F90`, `socrates_interface.F90`, `shared/astronomy/astronomy.f90` | [radiation §7](subsystems/radiation.md) |
| Surface fluxes, roughness, Monin–Obukhov, gustiness | `coupler/surface_flux.F90`, `monin_obukhov`, `frierson_monin_obukhov` | [surface_bl](subsystems/surface_and_boundary_layer.md) |
| Ocean mixed layer, prescribed SST, q-flux, land, albedo, ice | `atmos_spectral/driver/solo/mixed_layer.F90`, `qflux/qflux.f90` | [surface_bl](subsystems/surface_and_boundary_layer.md) |
| Bucket hydrology / land moisture | `idealized_moist_phys.F90` (bucket section) | [moist_physics §4b](subsystems/moist_physics_and_convection.md) |
| Boundary-layer diffusivity, vertical diffusion | `vert_diff.F90`, `vert_turb_driver.F90`, `diffusivity.F90` | [surface_bl](subsystems/surface_and_boundary_layer.md) |
| Sponge, gravity-wave drag, Rayleigh drag, Held–Suarez forcing | `damping_driver.f90`, `cg_drag`, `mg_drag`, `rayleigh_bottom_drag`, `hs_forcing.F90` | [surface_bl](subsystems/surface_and_boundary_layer.md) |
| Dynamics: damping, time filter, advection scheme, vertical coordinate, ICs, topography | `atmos_spectral/model/*`, `atmos_spectral/init/*` | [dycore §7](subsystems/spectral_dynamical_core.md) |
| Planetary constants (radius, gravity, rotation, gas constants, day length) | `shared/constants/constants.F90` (`constants_nml`) | [shared §2, §7](subsystems/shared_infrastructure.md) |
| New namelist group, diagnostic, tracer, input file, restart field, global sum | FMS APIs | [shared §3](subsystems/shared_infrastructure.md) (code recipes) |
| Main loop, calendar, restarts, column-model behaviour | `atmos_model.F90`, `atmosphere.F90`, `atmos_column/*` | [driver](subsystems/driver_and_timestepping.md) |

After adding a new `.F90` file, add it to every relevant `src/extra/model/<build>/path_names`, then re-run `build_graph.py`.

---

## 7. High-impact gotchas (each checked against the source at `d1321ac`; full lists in each doc's "Gotchas" section)

1. **Physics sees the unfiltered state.** The Robert/RAW filter runs inside `spectral_dynamics` after the output copies are taken, so the driver's grid arrays never receive it. ([dycore](subsystems/spectral_dynamical_core.md), [driver](subsystems/driver_and_timestepping.md))
2. **`mixed_layer` is only called inside `if(turb)`.** With `turb=.false.` the SST never evolves. (`idealized_moist_phys.F90:1332-1429`)
3. **`gcm_vert_diff_up` overwrites `dt_tg` and the humidity tendency** with the total, so place new tendencies accordingly.
4. **`flux_u`/`flux_v` are registered twice** in `idealized_moist_phys_init` (`:704` and `:725`). Requesting either in the diag_table triggers diag_manager's "already registered" FATAL.
5. **`convection_scheme` defaults to `'unset'`.** Init passes, then the run dies on step 1. Under the `DRY` and `NONE` schemes, `conv_dt_qg` is never set but is still added to the humidity tendency.
6. **Radiatively active clouds need SOCRATES.** Grey and RRTM with clouds are FATAL or ignore them. Also, `two_stream_gray` defaults to `.true.`, and nothing stops it running alongside a clear-sky SOCRATES run, which would double the heating. (Grey with clouds is FATAL, so clouds mask the problem.)
7. **RRTM and SOCRATES update every `dt_rad`** and reuse stored tendencies in between. With `store_intermediate_rad=.false.`, the steps in between get zero radiative heating.
8. **Non-Earth planets:**
   - RRTMG's core kernels hard-code Earth gravity (`grav = 9.8066`, `rrtmg_lw_init.f90:228` / `rrtmg_sw_init.f90:188`) and dry-air molar mass (`amd = 28.9660` g/mol, e.g. `rrtmg_lw_rad.nomcica.f90:702`); both enter the column-amount (`coldry`) calculation. The Isca interface only derives molar mass from `gas_constant/rdgas` for its own mmr→vmr conversions of ozone and sphum (`rrtm_radiation.F90:764,820`); it does not override the kernels' constants.
   - Radiation schemes compute orbital time themselves (`equinox_day`, `solday`), so the `astronomy_nml` `period`/`*_ae` settings have no effect on them.
   - A planetary day/year length requires `calendar='no_calendar'`, under which the interpolator cannot read time-varying files.
9. **`tcmin`/`tcmax` are overwritten** when `sat_vapor_pres_nml:do_simple=.true.`.
10. **`atmosphere_nml` is read without `check_nml_error`.** If the group is missing or misspelt, the model silently falls back to Held–Suarez forcing.

---

## 8. Files in this directory

```
README.md                  this entry point
SCHEMA.md                  graph.json node/edge schema and the extractor's resolution rules/limits
build_graph.py             extractor: src/ → graph.json + generated/   (re-run after code changes)
query.py                   CLI over graph.json
graph.json                 the graph (~7 MB; don't load it whole into an LLM, use query.py; rebuilt automatically if missing)
generated/                 auto-generated reference pages (overwritten by build_graph.py)
subsystems/                hand-written drill-downs (edit these when behaviour changes)
  driver_and_timestepping.md
  spectral_dynamical_core.md
  moist_physics_and_convection.md
  surface_and_boundary_layer.md
  radiation.md
  shared_infrastructure.md
```

**Maintenance.** After changing Fortran, re-run `build_graph.py`; layer 3 is then exact again. If the change alters behaviour, ordering or a switch, also update the relevant `subsystems/*.md` section, especially "Gotchas" and "Extension points".
