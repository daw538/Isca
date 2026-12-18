# Driver, time stepping, restarts and alternative drivers

## 1. Purpose & scope

This covers the stand-alone main program `atmos_model` and the three interchangeable `atmosphere_mod` drivers. The full-GCM solo driver also has a single-column variant built with `-DCOLUMN_MODEL`; the other two drivers are barotropic and shallow-water. It also covers the 2-time-level leapfrog bookkeeping (`previous/current/future`), where the Robert/RAW filter is actually applied, what each restart file contains and how a run decides between a cold start and a restart, and calendar handling. Finally it gives the Fortran-facing contract of the Python runner (`input.nml`, `diag_table`, `field_table`, `INPUT/`, `RESTART/`). Not covered: the internals of the dynamical core (`spectral_dynamics`) and the physics (`idealized_moist_phys`, `hs_forcing`).

## 2. Files & modules

| File | Module | Role | Builds |
|---|---|---|---|
| `src/atmos_solo/atmos_model.F90` | program `atmos_model` | Main program: reads `main_nml`, sets calendar/times, loops `atmosphere(Time)`, writes `atmos_model.res`. [ref](../generated/modules/atmos_model.md) | all 8 |
| `src/atmos_spectral/driver/solo/atmosphere.F90` | `atmosphere_mod` | Full-GCM driver. Holds the grid-point state copy and pressure/height arrays. Calls physics (`idealized_moist_phys` or `hs_forcing`), then `spectral_dynamics` (or `column`). [ref](../generated/modules/atmosphere_mod__atmos_spectral_driver_solo_atmosphere.md) | isca, grey, dry, socrates, column, socrates_column |
| `src/atmos_spectral/model/leapfrog.F90` | `leapfrog_mod` | Leapfrog + Robert/RAW filter kernels (`leapfrog`, `leapfrog_2level_A/B`). [ref](../generated/modules/leapfrog_mod.md) | all except column, socrates_column |
| `src/atmos_column/column.F90` | `column_mod` | Replaces `spectral_dynamics` under `COLUMN_MODEL`. Only steps T and tracers in time; there is no advection. [ref](../generated/modules/column_mod.md) | column, socrates_column |
| `src/atmos_column/column_grid.F90` | `column_grid_mod` | Replaces `transforms_mod` grid queries for the column (lat/lon, boundaries, area-weighted mean). [ref](../generated/modules/column_grid_mod.md) | column, socrates_column |
| `src/atmos_column/column_init_cond.F90`, `column_initialize_fields.F90` | `column_init_cond_mod`, `column_initialize_fields_mod` | Column cold-start: vertical coordinate, isothermal T, near-surface wind, `ps` from `surf_geopotential`. | column, socrates_column |
| `src/atmos_spectral_barotropic/atmosphere.F90` | `atmosphere_mod` | Barotropic vorticity driver. Owns the `Dyn` and `Phys` derived types. [ref](../generated/modules/atmosphere_mod__atmos_spectral_barotropic_atmosphere.md) | barotropic |
| `src/atmos_spectral_barotropic/{barotropic_dynamics,barotropic_physics,barotropic_diagnostics,stirring}.F90` | same-named `_mod` | Barotropic core, empty physics stub, diagnostics, stochastic stirring (stirring is shared with the shallow build). | barotropic (stirring also shallow) |
| `src/atmos_spectral_shallow/atmosphere.F90` | `atmosphere_mod` | Shallow-water driver. [ref](../generated/modules/atmosphere_mod__atmos_spectral_shallow_atmosphere.md) | shallow |
| `src/atmos_spectral_shallow/{shallow_dynamics,shallow_physics,shallow_diagnostics}.F90` | same-named `_mod` | SW core, Rayleigh/Newtonian relaxation physics, diagnostics. | shallow |
| `src/extra/python/isca/{codebase,experiment}.py`, `templates/{compile,run}.sh` | Python | Build (mkmf + CPP flags) and run directory setup. See §6, §8. | — |

Abbreviation used below: `sd.F90` = `src/atmos_spectral/model/spectral_dynamics.F90`. A bare `:NNN` refers to the file named most recently in the same item or block.

The column code is not a separate driver. It is the solo `atmosphere.F90` compiled with `-DCOLUMN_MODEL` (see [builds.md](../generated/builds.md)).

## 3. Control flow

### 3.1 Initialisation
```
atmos_model (program)                                   src/atmos_solo/atmos_model.F90:22
  constants_init; fms_init                              :115-116
  atmos_model_init                                      :148
    register_tracers(MODEL_ATMOS,...)   reads field_table   :170
    read main_nml                                       :175-185
    FATAL if dt_atmos==0                                :192
    IF INPUT/atmos_model.res exists: read date(6), calendar_type   :198-202
    ELSE calendar string -> type; date=current_date (or 0,0,current_time for NO_CALENDAR)  :205-223
    set_calendar_type                                   :227
    diag_manager_init  (reads diag_table)               :247
    get_base_date -> date_init  (= Time_init)           :255
    Time_init, Time = set_date(...) | set_time(...)     :271-282
    Run_length = days/hours/minutes/seconds; Time_end   :284-285
    write time_stamp.out                                :290-305
    Time_step_atmos = set_time(dt_atmos,0); num_atmos_calls = Run_length/Time_step_atmos   :314-315
    FATAL if Time_init>Time or Run_length not a multiple of dt   :320-327
    atmosphere_init(Time_init, Time, Time_step_atmos)   :347
      [solo driver, src/atmos_spectral/driver/solo/atmosphere.F90:120]
      read atmosphere_nml (idealized_moist_model)       :134-142
      dt_real = seconds in Time_step                    :146-149
      get_number_tracers(num_prog)                      :151
      spectral_dynamics_init(...)  -> dry_model, nhum   :157   [COLUMN_MODEL: column_init :154]
        (reads its own restart INPUT/spectral_dynamics.res.nc or cold-starts; spectral_dynamics.F90:414,512)
      get_grid_domain, get_num_levels; allocate + zero all arrays   :160-191
      get_surf_geopotential                             :194
      IF INPUT/atmosphere.res.nc: check lon/lat size; read time_pointers->previous,current;
         ug,vg,tg,psg,tracers for both levels; wg_full  :197-223
      ELSE previous=current=1; get_initial_fields -> level 1 only   :224-227
      compute_pressures_and_heights for current and previous (with q if moist)   :229-241
      rad_lon_2d, rad_lat_2d, rad_lonb_2d, rad_latb_2d  :243-261
      idealized_moist_phys_init(..., tg(:,:,nlev,current))  IF idealized_moist_model   :264
      ELSE hs_forcing_init(get_axis_id(), Time, ...)    :266
    atmosphere_domain(atmos_domain)                     :348
    open/delete RESTART/file   (fails early if RESTART/ is missing)   :353-354
```

### 3.2 One time step (solo driver)
```
atmos_model loop  na=1..num_atmos_calls                 atmos_model.F90:123
  atmosphere(Time)                                      :125  -> atmosphere.F90:276
    dt_ug=dt_vg=dt_tg=dt_psg=dt_tracers=0               :286-290
    delta_t = dt_real if previous==current else 2*dt_real   :292-296
    Time_next = Time + Time_step                        :298
    IF idealized_moist_model:
      idealized_moist_phys(Time, p_half,p_full,z_half,z_full, ug,vg,psg,wg_full,tg,grid_tracers,
                           previous,current, dt_ug,dt_vg,dt_tg,dt_tracers)   :301-302
        (gets all levels; uses state at `previous`, pressures/heights mostly at `current`;
         computes its own delta_t the same way, idealized_moist_phys.F90:903-907)
    ELSE:
      hs_forcing(1,nlon,1,nlat, delta_t, Time_next, rad_lon_2d, rad_lat_2d,
                 p_half(current), p_full(current),
                 u,v,t,r = *(previous)  AND  um,vm,tm,rm = *(previous)   (same arrays twice),
                 dt_ug,dt_vg,dt_tg,dt_tracers, z_full(current))   :304-311
    future = 3-current on first step (previous==current), else future=previous   :314-318
    spectral_dynamics(Time, psg(future),ug(future),vg(future),tg(future), tracer_attributes,
                      grid_tracers(all levels), future, dt_psg,dt_ug,dt_vg,dt_tg,dt_tracers,
                      wg_full, p_full(current), p_half(current), z_full(current))   :325-328
        [COLUMN_MODEL: column(... same argument list ...) :320-323]
      (internally: num_steps sub-steps, leapfrog_2level_A on the last one, swaps ITS OWN
       previous/current, copies *_final out, then complete_robert_filter;
       spectral_dynamics.F90:835-1034)
    compute_pressures_and_heights(tg(future), psg(future), surf_geopotential ->
                      z_full,z_half,p_full,p_half (future) [, q=grid_tracers(future,nhum)])   :331-338
    spectral_diagnostics(Time_next, psg(future), ug,vg,tg(future), wg_full, grid_tracers, future)   :344
        [COLUMN_MODEL: column_diagnostics :341]
    previous = current; current = future                :348-349
  Time = Time + Time_step_atmos                         atmos_model.F90:127
  print_memuse_stats every memuse_interval steps        :129-132
```
There is no coupler. Each `dt_atmos` produces exactly one physics+dynamics call; any surface/ocean model (mixed layer, bucket) lives inside `idealized_moist_phys`. The dynamics may sub-cycle `num_steps` times (`spectral_dynamics_nml`, default 1), and the physics tendencies stay fixed across the sub-steps (spectral_dynamics.F90:835-852).

### 3.3 End
```
atmos_model_end                                         atmos_model.F90:366
  atmosphere_end                                        :372 -> atmosphere.F90:356
    write RESTART/atmosphere.res(.nc): time_pointers=(/real(previous),real(current)/),
      ug,vg,tg,psg, each tracer (by name), for nt=1,2; wg_full   :362-375
    deallocate; set_domain(grid_domain)                 :377-381
    idealized_moist_phys_end | hs_forcing_end           :382-386
    spectral_dynamics_end  -> RESTART/spectral_dynamics.res   :390 (spectral_dynamics.F90:1529-1538)
      [COLUMN_MODEL: column_end -> RESTART/column_model.res, column.F90:502-526]
  final date from Time (get_date or get_time)           :376-385
  WARNING if Time /= Time_end                           :394
  root PE writes RESTART/atmos_model.res (ASCII: date(6) line, calendar_type line)   :399-407
  diag_manager_end(Time)                                :412
fms_io_exit; fms_end                                    :141-142
```

### 3.4 Barotropic / shallow drivers (same public interface, different internals)
```
atmosphere_init(Time_init, Time, Time_step)             barotropic/atmosphere.F90:116 | shallow/atmosphere.F90:124
  read atmosphere_nml (print_interval)                  :136-146 | :143-153
  barotropic_dynamics_init(Dyn,Time,Time_init,dt_real)  :148  | shallow_dynamics_init :155
     cold start iff Time==Time_init, else read_restart (FATAL if no restart file)
     (barotropic_dynamics.F90:277,322,495)
  *_physics_init(Phys); *_diagnostics_init; stirring_init   :159-161 | :166-168
  previous=1,current=1 if Time==Time_init else previous=1,current=2   :163-169 | :170-176
atmosphere(Time)                                        :178 | :185
  zero Dyn%Tend%{u,v[,h],tr,trs}                        :192-195 | :199-203
  IF Time==Time_init: delta_t=dt, future=2  ELSE delta_t=2dt, future=previous   :197-203 | :205-211
  barotropic_physics(Time, Tend%u,Tend%v, Grid%u,Grid%v, delta_t,previous,current,Phys)  :205 (empty stub, barotropic_physics.F90:136-156)
  | shallow_physics(Time, Tend%u,v,h, Grid%u,v,h, ...)  :213  (Rayleigh -kappa_m*u, Newtonian -kappa_t*(h-h_eq), shallow_physics.F90:199-201)
  barotropic_dynamics(Time,Time_init,Dyn,previous,current,future,delta_t)  :211 | shallow_dynamics :219
     (stirring(Time,dt_vors) then leapfrog(...) inside; barotropic_dynamics.F90:365-367, shallow_dynamics.F90:456-460)
  previous=current; current=future                      :214-215 | :222-223
  *_diagnostics(Time+Time_step, ..., current)           :217 | :225
  energy/enstrophy (barotropic) or global_diag (shallow) printed when mod(t,print_interval)<dt
atmosphere_end -> *_physics_end, *_dynamics_end(Dyn,previous,current) -> write_restart   :235-247 | :265-278
```
How these differ from the solo driver: the state lives in derived types (`Dyn%Grid`, `Dyn%Spec`, `Dyn%Tend`) owned by the driver and passed whole to the dynamics. There are no pressure or height arrays, no tracer_manager tracers in the default field_table, no `atmosphere.res`, and no `atmosphere_nml` physics switch. Time levels are decided by comparing `Time` with `Time_init` (the solo driver compares `previous==current` instead).

## 4. Data flow (solo driver; arrays are module variables of `atmosphere_mod`, atmosphere.F90:87-114)

Shapes use the local PE domain `is:ie, js:je` (from `get_grid_domain`); `nlev=num_levels`, `ntl=num_time_levels=2`, `ntr` = number of prognostic tracers.

| Name | Shape | Units | Written by | Read by |
|---|---|---|---|---|
| `ug, vg` | (is:ie,js:je,nlev,ntl) | m/s | restart/`get_initial_fields` (init); `spectral_dynamics` writes `future` slot (sd.F90:1028-1029) | physics (`previous`), diagnostics (`future`) |
| `tg` | same | K | as above (sd.F90:1030) | physics (`previous`), `compute_pressures_and_heights`, `idealized_moist_phys_init` (`tg(:,:,nlev,current)`) |
| `psg` | (is:ie,js:je,ntl) | Pa | as above (sd.F90:1027) | pressures/heights, physics (`psg(:,:,current)` in clouds) |
| `grid_tracers` | (is:ie,js:je,nlev,ntl,ntr) | tracer units (sphum kg/kg) | restart/cold start; dynamics writes only `(:,:,:,future,:)` (sd.F90:1031) | physics (`previous`), virtual-T heights (`nhum`) |
| `p_half` / `p_full` | (…,nlev+1,ntl) / (…,nlev,ntl) | Pa | `compute_pressures_and_heights` (`future` each step; `current`+`previous` at init). `spectral_dynamics` also overwrites the `current` slot through its `intent(out)` args (sd.F90:856) | physics (mostly `current`), hs_forcing (`current`) |
| `z_half` / `z_full` | same as p | m (geopotential/grav, press_and_geopot.F90:383-384) | `compute_pressures_and_heights` | physics (`current`), hs_forcing `zfull`. Passed to `spectral_dynamics` but unused there |
| `wg_full` | (is:ie,js:je,nlev) | Pa/s (omega = `-x5*p_full`, sd.F90:1083) | `spectral_dynamics`/`four_in_one`, diagnosed at the dynamics' `current` level | physics on the next step (one step lagged), `spectral_diagnostics` ('omega', sd.F90:1770), restart |
| `dt_ug, dt_vg, dt_tg` | (is:ie,js:je,nlev) | m/s², K/s | zeroed each step (:286-288); physics adds | `spectral_dynamics` (`intent(inout)`; corrections are added there as well) |
| `dt_psg` | (is:ie,js:je) | Pa/s | zeroed; no physics writes it | `spectral_dynamics` |
| `dt_tracers` | (is:ie,js:je,nlev,ntr) | units/s | zeroed; physics adds | `spectral_dynamics` → `update_tracers` |
| `surf_geopotential` | (is:ie,js:je) | m²/s² | `get_surf_geopotential` (:194) | pressure/height calls |
| `rad_lon_2d, rad_lat_2d` / `rad_lonb_2d, rad_latb_2d` | (is:ie,js:je) / (is:ie+1,js:je+1) | rad | init (:243-261) | physics init/step |
| `previous, current, future` | integer | — | init (restart `time_pointers` or 1,1), :314-318, :348-349 | everything above |
| `delta_t` (local) | scalar | s | :292-296 | `hs_forcing`. `idealized_moist_phys` and `spectral_dynamics` recompute it themselves |
| `Time`, `Time_next` | time_type | — | `Time` passed in from `atmos_model` (start of step); `Time_next = Time+Time_step` (:298) | `Time`→`idealized_moist_phys`, `spectral_dynamics`; `Time_next`→`hs_forcing`, `spectral_diagnostics` |

Two copies of the prognostic state exist. `spectral_dynamics_mod` keeps its own private copy, spectral (`vors, divs, ts, ln_ps, spec_tracers`) plus grid (`ug, vg, tg, psg, grid_tracers`), with its own `previous/current` (spectral_dynamics.F90:127-136). The driver's arrays are an output copy that only ever receives the `future` slot. The two sets of pointers stay in step because both use the same 2-level rule and are restored from their respective restarts.

## 5. Namelists that change behaviour

For full lists and defaults see [namelists.md](../generated/namelists.md).

- `main_nml` (atmos_model.F90:111):
  - `dt_atmos`: the model/coupling step in seconds; must be >0 (FATAL at :192).
  - `days/hours/minutes/seconds`: run length, which must be an exact multiple of `dt_atmos` (:325). There is no `months`.
  - `calendar`: one of `'julian'|'noleap'|'thirty_day'|'no_calendar'`. The default is blank, which is FATAL on a cold start (:214-215). It is ignored when `INPUT/atmos_model.res` exists.
  - `current_date(6)`: start date for calendar runs. `current_time(4)` (day,h,m,s) is the start for `NO_CALENDAR`. Both are ignored on restart.
  - `memuse_interval`/`print_memuse`: memory logging only. `atmos_nthreads` is just printed (the OpenMP setter is commented out, :332).
- `atmosphere_nml`, solo driver (atmosphere.F90:83): `idealized_moist_model`. `.true.` runs `idealized_moist_phys`; `.false.` (the default) runs `hs_forcing` for init, step and end (:263-267, :300-312, :382-386).
- `atmosphere_nml`, barotropic/shallow: `print_interval` in seconds, for the energy/enstrophy or Froude printout only.
- `spectral_dynamics_nml`: `robert_coeff` (0.04), `raw_filter_coeff` (1.0 means a plain Robert-Asselin filter; 0.5 is the RAW value), `num_steps` (dynamics sub-steps per `dt_atmos`). These live in another subsystem, but they set the time-filter behaviour described in §8.
- `column_nml` (column.F90:100):
  - `robert_coeff`: default **0.0**, so there is no filter on T. This differs from the spectral core's 0.04.
  - `raw_filter_coeff`.
  - `q_decrease_only`: forces each tracer to be non-increasing with height, after the leapfrog (column.F90:782-792).
  - `lon_max/lat_max`: number of columns.
  - `num_levels`, `initial_state_option` (only `'default'` is valid; column_init_cond.F90:80-91), `initial_sphum`.
- `column_init_cond_nml`: `initial_temperature` (264 K), `surface_wind` (5 m/s, split as /√2 into u and v at the lowest level), `surf_geopotential`.
- `column_grid_nml`: `lat_value` (latitude of a 1×1 column); `global_average` (sets the latitude so that insolation equals S/4; 1×1 only).
- field_table, not a namelist: the presence of a `sphum` (or `mix_rat`) tracer sets `dry_model=.false.` and `nhum` (spectral_dynamics.F90:375-394; column.F90:174-194). This decides whether the moisture argument goes to `compute_pressures_and_heights` (atmosphere.F90:229-241, 331-338).

## 6. CPP-conditional behaviour

| Flag | Where | Effect |
|---|---|---|
| `COLUMN_MODEL` | atmosphere.F90:39-53, 153-159, 319-329, 340-346, 387-391 | Swaps the `use` of `spectral_dynamics_mod`/`transforms_mod` for `column_mod`/`column_grid_mod`/`spec_mpp_mod`. The getters (`get_num_levels`, `get_initial_fields`, `get_surf_geopotential`, `get_axis_id`, `get_deg_lon/lat`, `get_grid_boundaries`, `get_lon_max/lat_max`) are name-identical, so the unconditional call sites bind to whichever module is used. Set by `ColumnCodeBase`/`SocColumnCodeBase.column_model()` (codebase.py:358-359, 439-440). Also gates `diffuse_surf_water` in the bucket (idealized_moist_phys.F90:1465-1469). |
| `MARS_GCM` | atmos_model.F90:266-269, 298-302, 386-390 | Zeroes the minutes of the base date (:268) and of the restart date (:387). In both places the minutes are discarded, so a run ending at a non-zero minute restarts at the wrong time. In `time_stamp.out` (:299) the minutes are not lost: they are folded into the seconds field. **No CodeBase or compile.sh defines it**, so this code is dead in Python builds. |
| `INTERNAL_FILE_NML` | every namelist read | Always defined by compile.sh (`cppDefs`), so namelists are read from the in-memory `input_nml_file` (loaded from `input.nml`) and the `open_namelist_file` branches are dead. The barotropic/shallow drivers call `open_namelist_file` unconditionally (barotropic/atmosphere.F90:136-144), which still works. |
| `DEBUG` | atmos_model.F90:341-344 | Prints the OpenMP thread affinity only. |
| `SOC_NO_COMPILE`/`RRTM_NO_COMPILE` | physics only | Do not touch the driver; see [builds.md](../generated/builds.md). |

## 7. Extension points

- **Add a new physics package selectable at run time:** add a logical to `atmosphere_nml` (atmosphere.F90:81-83), then add branches in `atmosphere_init` (:263-267), `atmosphere` (:300-312) and `atmosphere_end` (:382-386). Accumulate into `dt_ug/dt_vg/dt_tg/dt_tracers` (per second) rather than overwriting them. Read the state at `previous` and pressures at `current` to match the existing convention.
- **Add a new prognostic array that must survive restarts in the driver:** allocate it at :163-191, read it at :213-223 (restart) and write it at :365-375. The read/write file is `atmosphere.res.nc`. If it is time-levelled, it needs leapfrogging; follow the bucket pattern (idealized_moist_phys.F90:1444-1496), which computes `future` locally and applies RAW itself.
- **Change the main-loop cadence or add a second component call:** edit the `do na` loop (atmos_model.F90:123-134). `Time` is incremented only after `atmosphere(Time)`.
- **Change calendar or start-date handling:** atmos_model.F90:198-227 (selection) and :271-282 (`set_date` vs `set_time`). The `GREGORIAN` code is listed in the restart comment (:405) but cannot be selected from the namelist.
- **Add a field to `atmos_model.res`:** write at :402-405 and read at :200-201. The format is free-form list-directed, so the reader ignores the trailing comment text.
- **Replace the dynamical core:** implement the same public names as `spectral_dynamics_mod`/`column_mod` (`*_init(Time,Time_step,tracer_attributes,dry_model,nhum)`, `*(Time, psg_f, ug_f, vg_f, tg_f, tracer_attributes, grid_tracers, future, dt_psg, dt_ug, dt_vg, dt_tg, dt_tracers, wg_full, p_full, p_half, z_full)`, `*_diagnostics`, `*_end`, plus the getters), then add an `#ifdef` block next to `COLUMN_MODEL` at atmosphere.F90:39-53.
- **Column physics experiments:** add a cold-start option in column_init_cond.F90:80-91. To let u, v or ps evolve, add leapfrog calls for them in `column` next to column.F90:271.

## 8. Gotchas and non-obvious behaviour

1. **The driver never calls the Robert filter.** `complete_robert_filter` is imported (atmosphere.F90:49) but never called there. It is called at the end of `spectral_dynamics` (spectral_dynamics.F90:1034), after the `*_final` outputs have been copied out (:1027-1031). The filter is split in two:
   - The first half, `+robert*(x_prev - 2*x_curr)`, is applied in `leapfrog_2level_A` on the last sub-step (leapfrog.F90:58-84; sd.F90:922-927).
   - The second half, `+robert*x_future` to the old current plus the RAW correction to future, is applied in `leapfrog_2level_B` (leapfrog.F90:88-105).
   - Both halves act only on `spectral_dynamics_mod`'s private spectral fields (`vors, divs, ts, ln_ps, spec_tracers`) and its private `grid_tracers`.
   - Nothing writes the filtered values back into `atmosphere_mod`'s arrays (`complete_update_of_future`, sd.F90:1452, has no callers).
   - **So the physics, which reads the driver's `previous` slot, sees the unfiltered state.** With `raw_filter_coeff≠1`, the driver's `future` copy also lacks the RAW correction.
   - The private grid `ug/vg/tg` are not refiltered either; they are regenerated from the spectral fields at each new `future`.
2. **Two notions of "dry".** `dry_model` comes from the field_table (is `sphum`/`mix_rat` present?), while `idealized_moist_model` comes from the namelist. They are independent. The default `dry` (held_suarez.x) field_table contains `sphum` (src/extra/model/dry/field_table), so `dry_model=.false.` even in a Held-Suarez run.
3. **Silent default to Held-Suarez.** In INTERNAL_FILE_NML builds, `atmosphere_nml` is read with `iostat=io` and nothing checks `io` (atmosphere.F90:135). A missing or misspelled group therefore silently leaves `idealized_moist_model=.false.`, which means `hs_forcing`.
4. **First step is forward Euler.** On a cold start `previous=current=1`, `future=2` and `delta_t=dt` (:225, :292-296, :314-315). After that `delta_t=2*dt` (leapfrog). Level 2 of every driver array is zero until the first step writes it.
5. **hs_forcing receives `previous` for both the "current" and "minus" state arguments** (`u,v,t,r` and `um,vm,tm,rm`, atmosphere.F90:306-309). It also receives `Time_next`, not `Time`, while `idealized_moist_phys` receives `Time`.
6. **Diagnostics timing.** `spectral_diagnostics` is stamped `Time_next` with the `future` state (:344). The per-sub-step `every_step_diagnostics` uses `Time + step_number*int(dt_real/2)` (sd.F90:1019-1021), which does not scale with `num_steps`.
7. **Two independent restart decisions in the solo build.** `atmosphere_mod` checks `INPUT/atmosphere.res.nc` (:197-198); `spectral_dynamics_mod` checks `INPUT/spectral_dynamics.res.nc` (sd.F90:512) or `column_mod` checks `INPUT/column_model.res.nc` (column.F90:664). If only the dynamics restart is present, `get_initial_fields` is FATAL ("only after a cold start", sd.F90:770). If only the driver restart is present, the dynamics cold-starts while the driver uses the restart state, which is silently inconsistent. Time pointers are stored as reals (`time_pointers`) in `atmosphere.res` because `read_data` has no integer-scalar interface (:208-212). `spectral_dynamics.res` stores them as integers.
8. **Barotropic/shallow decide between cold start and restart by `Time == Time_init`, not by whether a file exists.** `Time_init` is the diag_table base date. A run whose start date equals the base date always cold-starts, even if restart files are present. A run with a different start date but no restart file is FATAL ("restart does not exist", barotropic_dynamics.F90:495). The restart writes `previous` as level 1 and `current` as level 2 (write_restart :508-510), which matches the hard-coded `previous=1,current=2` on restart.
9. **Shallow `print_interval` has no default** (shallow/atmosphere.F90:115). If it is not in the namelist, `mod(...,print_interval)` (:228) uses garbage or zero. The barotropic default is 86400.
10. **`barotropic_physics` is an empty stub** (barotropic_physics.F90:136-156). All barotropic forcing comes from `stirring` and spectral damping.
11. **Column-model limitations:**
    - Only `tg` and the tracers are stepped (column.F90:271, 344-346). `psg`, `ug` and `vg` stay at their initial values, and `dt_ug/dt_vg/dt_psg` from physics are ignored.
    - `wg_full`, `p_full` and `p_half` are `intent(out)` but never assigned (column.F90:231-232). The driver's `current` pressure slot is left as is, and `wg_full` stays 0 or at its restart value.
    - `tracer_attributes(ntr)%robert_coeff` is never set in `column_init`, which only sets `%name` (column.F90:168-173). `tracer_type` has no default (tracer_type.F90:33-36), so the tracer filter coefficient used at column.F90:345 is undefined.
    - `npes>1` is FATAL (column.F90:146-149).
    - `num_steps` is fixed at 1 because it is not in `column_nml`.
    - The `q_decrease_only` loop tests `a(1,1,k,...)` for every (i,j) (column.F90:786), so it is only correct for a single column.
    - `column` returns `psg/ug/vg` from `previous` but `tg` from `current` after its swap (column.F90:358-361). This is harmless only because the first three never change.
12. **`leapfrog_2level_A_3d_real` omits the `*raw_filter_coeff` factor** that the complex versions apply (leapfrog.F90:128,130 vs 77,79). It is unused today: every caller passes complex spectral arrays, and grid tracers use inline code at sd.F90:1198-1214. `leapfrog_2level_B_3d_real` *is* used, for grid tracers (sd.F90:1520).
13. **Bucket hydrology is a third 2-level prognostic** (`bucket_depth(:,:,ntl)`, idealized_moist_phys.F90:494). It is indexed by the driver's `previous/current`, and its own leapfrog+RAW (`robert_bucket`, `raw_bucket`) runs inside the physics (:1444-1496). Physics restarts (mixed_layer.res etc.) are separate files.
14. **Calendar and dates:**
    - `Time_init` always comes from the diag_table base date (:255). Python's diagtable.py writes `0001 1 1 0 0 0` for calendar runs and `0 0 0 0 0 0` for `no_calendar`.
    - With `NO_CALENDAR`, a non-zero base year or month is FATAL (:259-262).
    - For calendar runs `set_date` is used, so the day is 1-based. For `NO_CALENDAR`, `set_time(sec, day)` is used, so the day is 0-based (:271-282).
    - A mismatch between the final `Time` and `Time_end` is only a WARNING (:394).
15. **RESTART/ must exist before the time loop.** The dummy-file open at :353 aborts the run otherwise. Python creates `INPUT/` and `RESTART/` (experiment.py:224).
16. **Python contract, briefly.** For each run, `Experiment.run(i)` (experiment.py:198):
    - writes `input.nml` (f90nml, 350-column width), `diag_table` and `field_table` (copied from `src/extra/model/<build>/field_table`) into the run dir (:227-229);
    - copies `inputfiles` into `INPUT/` (:231-232);
    - for i>1, untars `restarts/res%04d.tar.gz` of run i-1 into `INPUT/` (:242-252); on run 1 with no `restart_file`, `use_restart=True` is silently downgraded to `False` with only a log warning, i.e. a cold start (experiment.py:237-240);
    - runs `mpirun -np num_cores <exe>` from the run dir (templates/run.sh);
    - afterwards combines `RESTART/*.res.nc.0000` fragments with mppnccombine if `num_cores>1` (:321-325), and tars `RESTART/` into `res%04d.tar.gz` (:337).

    Because `atmos_model.res` is in that tar, runs after the first take their start date and calendar from it, never from `current_date`. compile.sh builds with mkmf from `src/extra/model/<build>/path_names` using `-DINTERNAL_FILE_NML -DOVERLOAD_C8 ...` plus the CodeBase `compile_flags`.

## 9. Graph discrepancies

> **Status (extractor updated after this section was written):** Items 1, 2 and 4 are **fixed**. `#ifdef`-alternative `use` imports now produce one edge per alternative, each tagged with its condition. Same-named `atmosphere_mod`s in disjoint builds are all linked. `query.py` now prints the CPP condition per call line when the lines differ. Item 3 (generic calls are not type-resolved) is a known limitation: a call edge points to the generic, and `specific` edges list every candidate. The items below record what the doc author originally observed.

- **The binding of `#ifdef`'d USE statements is wrong.** `query.py callees atmosphere_mod::atmosphere_init` (no `--build`) resolves `get_num_levels`, `get_surf_geopotential`, `get_initial_fields`, `get_axis_id`, `get_deg_lon/lat`, `get_grid_boundaries`, `get_lon_max/lat_max` to `column_mod`/`column_grid_mod`, with no cpp tag. With `--build isca` (or grey/dry/socrates) those edges disappear entirely instead of resolving to `spectral_dynamics_mod`/`transforms_mod`. The call sites are unconditional; only the `use` lines (atmosphere.F90:39-53) are conditional.
- **The duplicate `atmosphere_mod` is resolved only to the solo driver.** `callers atmosphere_mod::atmosphere` lists `atmos_model` only for `src/atmos_spectral/driver/solo/atmosphere.F90:276`. The barotropic (:178) and shallow (:185) versions show no callers, and `callees atmos_model --build barotropic|shallow` shows no `atmosphere` call. The same applies to `atmosphere_init`/`atmosphere_end`. In those builds `atmos_model.F90:125,347,372` call the barotropic/shallow versions.
- **Generic expansion is not type-resolved.** With `--all`, `leapfrog_2level_A` at spectral_dynamics.F90:923-926,1151 is expanded to all three specifics, including `leapfrog_2level_A_3d_real`, which is never actually reached (the arguments are complex). The same over-expansion applies to `leapfrog_2level_B` in `complete_robert_filter`. The real target for each line is: :1506 (`ln_ps`) → `_2d_complex`; :1507-1509 and :1518 → `_3d_complex`; :1520 (grid tracers) → `_3d_real`.
- **Over-broad cpp tags.** In `callees atmos_model_init --all`, `mpp_close` is tagged `[cpp: !INTERNAL_FILE_NML]` although only the call at :184 is conditional (the ones at :202, :305 and :354 are unconditional). `mpp_pe` is tagged `[cpp: DEBUG]` although only :342 is. The tag seems to be the union over all call lines, so it should be read per line.
- `spec_mpp_mod::atmosphere_domain` is correctly shown as the target of `atmos_model.F90:348`. Note that the solo driver re-exports it via `transforms_mod` (transforms.F90:38,184), or via `spec_mpp_mod` under `COLUMN_MODEL`.
