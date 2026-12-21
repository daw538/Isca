# Moist physics driver, convection, condensation and simple clouds

> Scope: `idealized_moist_phys_mod`, which runs all column physics in every moist Isca build, plus the moisture schemes it calls.
> Every claim cites `src/<path>:<line>`, and all citations were checked against the Fortran (repo state at commit d1321ac).
> Auto-generated API tables are not repeated here. See `../generated/modules/<module>.md`.
> Radiation internals are in [radiation.md](radiation.md). Surface fluxes, mixed layer and vertical diffusion internals are in [surface_and_boundary_layer.md](surface_and_boundary_layer.md).

## 1. Purpose & scope

`idealized_moist_phys` (`src/atmos_spectral/driver/solo/idealized_moist_phys.F90:879`) is the single physics entry point. When `idealized_moist_model=.true.`, `atmosphere` calls it once per leapfrog step (`src/atmos_spectral/driver/solo/atmosphere.F90:300-302`). If that flag is false, `hs_forcing` runs instead (`atmosphere.F90:304-312`).

Before the call, `atmosphere` zeroes `dt_ug, dt_vg, dt_tg, dt_psg, dt_tracers` (`atmosphere.F90:286-290`). The physics then **accumulates** tendencies into these arrays. After it returns, the dynamical core (`spectral_dynamics`, or `column` in COLUMN_MODEL builds) applies them to the `future` level.

The physics computes its tendencies in a fixed order:
1. convection (one of 4 schemes);
2. large-scale condensation;
3. diagnostic clouds;
4. radiation (grey, RRTM or SOCRATES);
5. surface fluxes;
6. optional local heating, GP surface and Rayleigh drag, and damping;
7. turbulence plus implicit vertical diffusion, coupled to the mixed-layer ocean;
8. a leapfrogged bucket hydrology.

This document covers that driver in full, and the internals of the convection, condensation and cloud schemes.

## 2. Files & modules

| File | Module | Role | Generated ref |
|---|---|---|---|
| `src/atmos_spectral/driver/solo/idealized_moist_phys.F90` | `idealized_moist_phys_mod` | Orchestrator, namelist, bucket, land mask, `rh_calc` | [md](../generated/modules/idealized_moist_phys_mod.md) |
| `src/atmos_param/qe_moist_convection/qe_moist_convection.F90` | `qe_moist_convection_mod` | Frierson (2007) simplified Betts–Miller ("SIMPLE_BETTS_MILLER") | [md](../generated/modules/qe_moist_convection_mod.md) |
| `src/atmos_param/betts_miller/betts_miller.f90` | `betts_miller_mod` | Full Betts–Miller (O'Gorman–Schneider variant, "FULL_BETTS_MILLER") | [md](../generated/modules/betts_miller_mod.md) |
| `src/atmos_param/ras/ras.f90` | `ras_mod` | Relaxed Arakawa–Schubert ("RAS") | [md](../generated/modules/ras_mod.md) |
| `src/atmos_param/ras/moist_processes.f90` | `moist_processes_mod` | Legacy FMS driver. **In no build's `path_names`**, so it is dead code here. | [md](../generated/modules/moist_processes_mod.md) |
| `src/atmos_param/dry_convection/dry_convection.f90` | `dry_convection_mod` | Dry convective relaxation ("DRY") | [md](../generated/modules/dry_convection_mod.md) |
| `src/atmos_param/lscale_cond/lscale_cond.F90` | `lscale_cond_mod` | Large-scale condensation (supersaturation removal) | [md](../generated/modules/lscale_cond_mod.md) |
| `src/atmos_param/cloud_simple/cloud_simple.F90` | `cloud_simple_mod` | SimCloud driver: liquid fraction, r_eff, qcl | [md](../generated/modules/cloud_simple_mod.md) |
| `src/atmos_param/cloud_simple/large_scale_cloud.F90` | `large_scale_cloud_mod` | RH-based cloud-fraction formulas | [md](../generated/modules/large_scale_cloud_mod.md) |
| `src/atmos_param/cloud_simple/marine_strat_cloud.F90` | `marine_strat_cloud_mod` | Marine stratocumulus add-on (EIS/ECTEI/Park ELF/LTS/Slingo) | [md](../generated/modules/marine_strat_cloud_mod.md) |
| `src/atmos_param/cloud_simple/lcl.F90` | `lcl_mod` | Romps (2017) exact LCL height `lcl(p,T,rh=...)` (`lcl.F90:36`) | [md](../generated/modules/lcl_mod.md) |
| `src/atmos_param/cloud_simple/cloud_cover_diags.F90` | `cloud_cover_diags_mod` | Diagnostics only: tot/high/mid/low cloud amount with overlap | [md](../generated/modules/cloud_cover_diags_mod.md) |
| `src/atmos_param/cloud_simple/cloud_spookie.F90` | `cloud_spookie_mod` | SPOOKIE-2 protocol clouds (alternative to SimCloud) | [md](../generated/modules/cloud_spookie_mod.md) |
| `src/shared/sat_vapor_pres/sat_vapor_pres.F90` | `sat_vapor_pres_mod` | `lookup_es`/`escomp`, `compute_qs`, `descomp` | [md](../generated/modules/sat_vapor_pres_mod.md) |

`ras.f90` and `cloud_simple/*` appear in every moist build's `path_names` (for example `src/extra/model/isca/path_names:9`). `moist_processes.f90` appears in none (`grep moist_processes src/extra/model/*/path_names` returns nothing). The graph reports `moist_processes_mod.builds = []`.

## 3. Control flow

### 3a. `idealized_moist_phys_init` (`idealized_moist_phys.F90:344-877`)

It is called from `atmosphere_init` (`atmosphere.F90:264`) with these arguments:
- `nhum`: the humidity tracer index chosen by `spectral_dynamics_init`, which is `sphum` or `mix_rat` (`src/atmos_spectral/model/spectral_dynamics.F90:374-395`);
- `t_surf_init`: the lowest-level `tg`.

The init steps run in this order:

1. Read `idealized_moist_phys_nml` (`:371-384`; all builds define `-DINTERNAL_FILE_NML`, so `:372` is the path taken) and echo it to stdlog (`:386`). Set `d622=rdgas/rvgas` and `d378=1-d622` (`:389-390`).
2. Clouds: FATAL if both `do_cloud_simple` and `do_cloud_spookie` are set (`:392`). Otherwise call `cloud_simple_init` (`:396`, now also passing `rad_lonb_2d/rad_latb_2d` for the cloud-locking file interpolator) or `cloud_spookie_init` (`:399`). This happens **before** the radiation consistency checks.
3. Radiation and cloud compatibility checks, all FATAL:
   - `two_stream_gray` with `do_rrtm_radiation` (`:403`);
   - grey with any cloud scheme (`:406`);
   - RRTM with any cloud scheme (`:409`).
   So clouds can be radiatively active **only with SOCRATES**.
4. **Convection selection** (`:413-465`). `convection_scheme` is upper-cased and mapped as follows:

   | string | `r_conv_scheme` | flags forced |
   |---|---|---|
   | `NONE` | `NO_CONV`=0 | lwet/bm/ras all `.false.` (`:413-418`) |
   | `SIMPLE_BETTS_MILLER` | `SIMPLE_BETTS_CONV`=1 | `lwet_convection=.true.` (`:420-425`) |
   | `FULL_BETTS_MILLER` | `FULL_BETTS_MILLER_CONV`=2 | `do_bm=.true.` (`:427-432`) |
   | `RAS` | `RAS_CONV`=4 | `do_ras=.true.` (`:434-439`) |
   | `DRY` | `DRY_CONV`=3 | all moist flags false (`:441-446`) |
   | `UNSET` (default) | from legacy flags: `lwet_convection`→1, `do_bm`→2, `do_ras`→4 (later wins) (`:448-461`) | — |
   | other | FATAL (`:463`) | |

   After the mapping come mutual-exclusion FATALs for flag pairs (`:467-474`). `do_lcl_diffusivity_depth` also requires a moist scheme (`:476`).
5. Store `nsphum=nhum` and `dt_real` = time step in seconds (`:481-485`). Get the domain and number of levels (`:487-488`). Allocate all module arrays (`:490-587`). Defaults set during allocation:
   - `bucket_depth=init_bucket_depth` (`:494`);
   - `rough_*=roughness_*` (`:504-506`);
   - `gust=1` (`:507`);
   - `land=.false.`, `avail=.true.` (`:538-540`);
   - `coldT=.false.` (`:561`).
6. `z_surf = surface geopotential / g` (`:589-590`).
7. Land mask (see §4b) and roughness and bucket over land (`:593-642`).
8. `gp_surface` → `rayleigh_bottom_drag_init` plus the `diss_heat_ray` diag (`:644-649`).
9. `do_damping` → build `pref` from `pressure_variables(...,PSTD_MKS)`, then `damping_driver_init` (`:653-662`).
10. `mixed_layer_bc` → `t_surf = t_surf_init + 1 K` (`:669`), then `mixed_layer_init(..., t_surf, bucket_depth, ..., albedo, ..., land, bucket)` (`:671`). That call sets `albedo` and may read `t_surf` and `bucket_depth` from restart. Otherwise `gp_surface` → `albedo=0` (`:673-675`).
11. `turb` → `vert_diff_init(Tri_surf, ..., do_conserve_energy=.true., do_virtual)` (`:685`).
12. `lscale_cond_init()` (`:688`). This is called **unconditionally**, even when `do_lscale_cond=.false.`.
13. Register diagnostics under module name **`atmosphere`** (`mod_name`, `:95`) (`:692-755`). `bucket_*` diags are registered only if `bucket` is set (`:732-743`).
14. Scheme init by `select case(r_conv_scheme)` (`:757-809`):
    - SBM → `qe_moist_convection_init()` (`:760`);
    - BM → `betts_miller_init()` (`:763`);
    - DRY → `dry_convection_init(axes,Time)` (`:766`);
    - RAS → `get_number_tracers`, `tracers_in_ras=.false.`, `do_strat=.false.` (`:777-782`), then `ras_init(do_strat,axes,Time,tracers_in_ras)` (`:807`).

    RAS therefore transports **no** tracers; the tracer-selection loop is commented out (`:786-797`).
15. Convection diags `dt_qg_convection`, `dt_tg_convection` and `convection_rain` are registered for every scheme (`:813-818`). `DRY` combined with `do_lscale_cond` only gives a WARNING (`:821-823`).
16. Radiation init:
    - `two_stream_gray_rad_init` (`:825`);
    - RRTM: `rrtmg_lw_ini`, `rrtmg_sw_ini`, `rrtm_radiation_init` (`:836-838`), plus the `interp_t` diag (`:839`);
    - SOCRATES: `socrates_init(..., do_cloud_simple, do_cloud_spookie)` (`:850`).
17. `turb` → `vert_turb_driver_init` (`:855`), plus the `dt_*_diffusion` diags (`:859-866`).
18. The `rh` diag (`:869`). `do_local_heating` → `hs_forcing_init` (`:873`).

### 3b. Per-step sequence: `idealized_moist_phys(Time, p_half, p_full, z_half, z_full, ug, vg, psg, wg_full, tg, grid_tracers, previous, current, dt_ug, dt_vg, dt_tg, dt_tracers, mask, kbot)` (`:879`)

The 4-D state arrays carry a time-level index: `previous` is the leapfrog n−1 level and `current` is level n. `delta_t = 2*dt_real`, or `dt_real` on the first (forward) step when `previous==current` (`:903-907`). The previous-level state is used because a leapfrog step advances n−1 → n+1 with tendencies, which keeps the physics stable.

`atmosphere` never passes `mask` and `kbot` (`atmosphere.F90:301-302`), so they are absent. `wg_full` is the dynamics' full-level ω (Pa/s).

| # | Line(s) | Call / action | Gate | State used | Reads → writes / increments |
|---|---|---|---|---|---|
| 0 | 909-917 | reset `dt_bucket, filt, bucket_diffusion` (if bucket); `rain=snow=precip=0`, `klcls=0`, `convective_rain=0` | — | — | Note that `depth_change_*` and `conv_dt_qg` are **not** reset |
| 1a | 924-949 | `qe_moist_convection(delta_t, T, q, p_full, p_half, coldT, rain, snow, conv_dt_tg, conv_dt_qg, q_ref, convflag, klzbs, cape, cin, invtau_q, invtau_t, t_ref, klcls)` | `r_conv_scheme==SIMPLE_BETTS_CONV` | **previous** T, q, p | Returns **increments** over `delta_t`. `tg_tmp=T+ΔT` and `qg_tmp=q+Δq` (`:935-936`). Then `conv_dt_*/=delta_t` (`:939-940`), `depth_change_conv=rain/dens_vapor` [m] (`:941`), `rain/=delta_t` and `precip=rain` (`:942-943`). Diags `dt_*_convection`, `convection_rain`, `cape`, `cin` |
| 1b | 953-978 | `betts_miller(..., capeflag, klcls)` | `FULL_BETTS_MILLER_CONV` | previous | Post-processing identical to 1a (`:964-972`) |
| 1c | 981-990 | `dry_convection(Time, T, p_full, p_half, conv_dt_tg, cape, cin, klzbs, klcls)` | `DRY_CONV` | previous | Returns a **rate** (K/s). `tg_tmp=T+conv_dt_tg*delta_t` and `qg_tmp=q` (`:985-986`). `conv_dt_qg` is **not set** |
| 1d | 994-1019 | `ras(is, js, Time, T, q, u, v, p_full, p_half, z_half, coldT, delta_t, conv_dt_tg, conv_dt_qg, dt_ug_conv, dt_vg_conv, rain, snow, do_strat, klzbs, klcls, mask, kbot, mc, <1×1×1 dummies>)` | `RAS_CONV` | previous T, q, u, v, p, z | Returns **rates** (`ras.f90:1138-1141`). `dt_ug += dt_ug_conv` and `dt_vg += dt_vg_conv` (`:1012-1013`). `precip += rain+snow` (`:1015`). `tg_tmp=T+conv_dt_tg` adds a rate to a temperature; see Gotchas. `convection_rain` diag = `precip` (`:1019`) |
| 1e | 1022-1025 | no convection: `conv_dt_tg=0`, `tg_tmp=T`, `qg_tmp=q` | `NO_CONV` | previous | `conv_dt_qg` **not set** |
| 1f | 1027-1028 | FATAL "Invalid convection scheme" | `UNSET` reached at run time | | |
| 2 | 1033-1036 | **`dt_tg += conv_dt_tg`**, **`dt_tracers(:,:,:,nsphum) += conv_dt_qg`**, `convective_rain=precip` | always | — | `convective_rain` is never used afterwards |
| 3 | 1039-1064 | `lscale_cond(tg_tmp, qg_tmp, p_full, p_half, coldT, rain, snow, cond_dt_tg, cond_dt_qg)` | `do_lscale_cond` (default `.true.`) | post-convection provisional T, q; previous p | Increments are divided by `delta_t` (`:1049-1050`). `depth_change_cond=rain/dens_vapor` (`:1051`). `rain`, `snow` → rates (`:1052-1053`). **`precip += rain+snow`** (`:1054`). **`dt_tg += cond_dt_tg`**, **`dt_tracers(nsphum) += cond_dt_qg`** (`:1056-1057`). Diags `dt_*_condensation`, `condensation_rain`, **`precipitation`** (`:1059-1062`) |
| 4 | 1073-1076 | `cf_rad=0, reff_rad=0, qcl_rad=1e-8, cca_rad=0` | always | | |
| 5a | 1079-1095 | `cloud_simple(p_half, p_full, Time, T, q, z_full, wg_full, psg, temp_2m, q_2m, rh_2m, klcls, .not.land, cf_rad, reff_rad, qcl_rad)` | `do_cloud_simple` | **previous** T, q; **current** p, z, ps | `temp_2m/q_2m/rh_2m` come from the **previous step's** `surface_flux` (row 7 has not run yet) |
| 5b | 1096-1109 | zero outputs, then `cloud_spookie(p_half, p_full, Time, T, q, cf_rad, cca_rad, reff_rad, qcl_rad)` | `do_cloud_spookie` | previous T, q; current p | |
| 6 | 1115-1124 | `two_stream_gray_rad_down(is, js, Time, lat, lon, p_half, T, net_surf_sw_down, surf_lw_down, albedo, q)` | `two_stream_gray` (default `.true.`) | previous T, q; current p | → `net_surf_sw_down`, `surf_lw_down` (used in row 13c) |
| 7 | 1138-1227 | `surface_flux(T_k, q_k, u_k, v_k, p_full_k, z_full_k - z_surf, p_surf, t_surf, t_surf, q_surf, bucket, bucket_depth(:,:,current), max_bucket_depth_land, depth_change_lh, depth_change_conv, depth_change_cond, u_surf, v_surf, rough_mom, rough_heat, rough_moist, rough_mom, gust, flux_t, flux_q, flux_r, flux_u, flux_v, drag_m, drag_t, drag_q, w_atm, ustar, bstar, qstar, dhdt_surf, dedt_surf, dedq_surf, drdt_surf, dhdt_atm, dedq_atm, dtaudu_atm, dtaudv_atm, q_surf_out, ex_del_*, temp_2m, u_10m, v_10m, q_2m, rh_2m, delta_t, land, .not.land, avail)` | `.not.gp_surface` | previous lowest-level T, q, u, v; current p, z | → surface fluxes and their implicit derivatives (consumed in rows 13b-d), `depth_change_lh` [m per delta_t], 2 m/10 m diagnostics. `drag_*` are the dimensionless `cd_*`. `escomp(t_surf)` → `e_sat` diag (`:1217`) |
| 8 | 1241-1248 | `two_stream_gray_rad_up(is, js, Time, lat, p_half, t_surf, T, dt_tg, albedo)` | `two_stream_gray` | previous T; current p | **`dt_tg += tdt_rad`** (`two_stream_gray_rad.F90:884`) |
| 9 | 1255-1263 | `interp_temp(z_full, z_half, tg_interp)`, then `run_rrtmg(..., p_full, p_half, albedo, q, tg_interp, t_surf, dt_tg, coszen, net_surf_sw_down, surf_lw_down)` | `do_rrtm_radiation` and `!RRTM_NO_COMPILE` | previous T, q; current p, z | **`dt_tg += tdt_rrtm`**. The cloud args are commented out (`:1261-1262`) |
| 10 | 1266-1271 | `local_heating(Time, is, js, lon, lat, ps, p_full, p_half, tdt_local_heating)`, then **`dt_tg += tdt_local_heating`** | `do_local_heating` | current p | |
| 11 | 1278-1294 | if clouds: `reff_rad *= 1e-6` (µm→m) (`:1283`). Then `run_socrates(Time, Time+Time_step, lat, lon, T, q, t_surf, p_full, p_half, z_full, z_half, albedo, dt_tg, net_surf_sw_down, surf_lw_down, delta_t, do_cloud_simple, do_cloud_spookie, cf_rad, reff_rad, qcl_rad)` | `do_socrates_radiation` and `!SOC_NO_COMPILE` | previous T, q; current p, z | **`dt_tg +=` SW+LW heating**. `cca_rad` is **not** passed |
| 12 | 1297-1311 | `gp_surface_flux(dt_tg, p_half, num_levels)` (adds a fixed heat flux to the bottom layer), then `compute_rayleigh_bottom_drag(..., dt_ug, dt_vg, u, v, p_half, p_full, dt_tg, diss_heat_ray)` | `gp_surface` | previous u, v, p | `dt_ug`, `dt_vg`, `dt_tg` += |
| 13 | 1319-1330 | `z_pbl = pbltop`, then `damping_driver(is, js, lat, Time+Time_step, delta_t, p_full, p_half, z_full, z_half, u, v, T, q, tracers, dt_ug, dt_vg, dt_tg, dt_tracers(nsphum), dt_tracers, z_pbl)` | `do_damping` | previous state; current p, z | `dt_ug`, `dt_vg`, `dt_tg`, `dt_tracers` += (MiMA damping) |
| 13a | 1334-1355 | `vert_turb_driver(..., delta_t, tdtlw, fracland, p_half, p_full, z_half, z_full, ustar, bstar, qstar, rough, lat, convect, u/v/T/q/tracers(current), u/v/T/q/tracers(previous), dt_ug, dt_vg, dt_tg, dt_tracers(nsphum), dt_tracers, klcls, do_lcl_diffusivity_depth, diff_t, diff_m, gust, z_pbl)` → `pbltop = z_pbl` | `turb` | **both** current and previous | → `diff_t`, `diff_m`, `gust`, `z_pbl` |
| 13b | 1368-1396 | FATAL unless `mixed_layer_bc .or. gp_surface`. Save `non_diff_dt_*` (`:1379-1382`). `gcm_vert_diff_down(..., delta_t, u, v, T, q, tracers (previous), diff_m, diff_t, p_half, p_full, z_full (current), flux_u, flux_v, dtaudu_atm, dtaudv_atm, dt_ug, dt_vg, dt_tg, dt_tracers(nsphum), dt_tracers, diss_heat, Tri_surf)` | `turb` | previous state | Downward sweep of the implicit diffusion; momentum is completed here |
| 13c | 1400-1420 | `mixed_layer(Time, Time+Time_step, js, je, t_surf, flux_t, flux_q, flux_r, dt_real, net_surf_sw_down, surf_lw_down, Tri_surf, dhdt_surf, dedt_surf, dedq_surf, drdt_surf, dhdt_atm, dedq_atm, albedo)` | `turb .and. mixed_layer_bc` | | Implicit SST update. Passes **`dt_real`, not `delta_t`** |
| 13d | 1422-1427 | `gcm_vert_diff_up(1, 1, delta_t, Tri_surf, dt_tg, dt_tracers(nsphum), dt_tracers)`; diags `dt_*_diffusion = dt_* - non_diff_dt_*` | `turb` | | Upward sweep: final T and q tendencies |
| 14 | 1432-1435 | `rh_calc(p_full(previous), tg_tmp, qg_tmp, RH)` → `rh` diag ×100 | `id_rh>0` | post-convection, pre-condensation provisional state | |
| 15 | 1444-1507 | Bucket leapfrog with RAW filter (§4b) | `bucket` | | `bucket_depth(:,:,future)` |

### 3c. `idealized_moist_phys_end` (`:1512-1534`)

The end routine calls, in order:
- `two_stream_gray_rad_end`, if `two_stream_gray`;
- `qe_moist_convection_end`, if `lwet_convection`;
- `ras_end`, if `do_ras`;
- `vert_diff_end` and `vert_turb_driver_end`, if `turb`;
- `lscale_cond_end`;
- `mixed_layer_end(t_surf, bucket_depth, bucket)`, which writes the restart including the bucket;
- `damping_driver_end`;
- `hs_forcing_end`;
- `run_socrates_end`.

There is **no** `cloud_simple_end`, `betts_miller` end or `dry_convection` end.

### 3d. Scheme internals

Each scheme below gives its algorithm, inputs, outputs and parameters.

**qe_moist_convection** (`qe_moist_convection.F90:189`, core `SBM_convection_scheme` `:257`). Frierson 2007.
1. For each column, lift a parcel from the lowest level and compute CAPE, CIN, LCL and LZB (`CAPE_calculation`, `:316`), using an LCL-temperature lookup table built at init (`:139-143`).
2. If CAPE > 0, set the reference profiles (`:332`, `:768`): T_ref is the moist-adiabat parcel T. q_ref follows from e_ref = rhbm × the parcel's saturation vapour pressure. Above the LZB, both reference profiles equal the environment.
3. Relax over `kLZB..k_surface` (`:715-764`): Δq = −(q−q_ref)·dt/τ and ΔT = −(T−T_ref)·dt/τ. Then P_q = −∫Δq dp/g and P_T = ∫(c_p/L)ΔT dp/g.
4. **Deep convection** (P_q>0, P_T>0, `:345-350`, `:933`): enforce enthalpy conservation. If P_q>P_T, lengthen τ_q. Otherwise shift T_ref uniformly.
5. **Shallow convection** (P_T>0 ≥ P_q, `:800`): find the level of zero precipitation, rescale the top layer so that P=0, and shift T_ref by a uniform δk.
6. Output: `rain = P_q` [kg m⁻²], `snow=0` (`:388-389`). Δ arrays are increments over `dt` (= delta_t).

**betts_miller** (`betts_miller.f90:101`). The same structure as qe, using `capecalcnew` (`:197`), a second-order CAPE with an exact LCL.
- q_ref = rhbm × parcel mixing ratio (`:224`), or `do_envsat` (environment saturation).
- If P>0 and P_T>0, correct energy. If P>P_T, τ_q is lengthened (`:266`). Otherwise, with `do_simp`, τ_T is lengthened; without it, T_ref is shifted.
- Shallow convection uses `do_shallower` (`:307`), `do_changeqref` (`:368`), or a default T_ref shift.
- `rain=precip` [kg m⁻²] and `snow=0` (`:436-437`).

**ras** (`ras.f90:491`). Moorthi–Suarez RAS:
- a sequence of entraining plume cloud types (`RAS_CLOUD`, `:1315`) with cloud-work-function closure, relaxed by `rasal`;
- optional cumulus friction;
- convective rain re-evaporation (`RAS_CEVAP`, `:2014`);
- column budget check (`RAS_BDGT`, `:2234`).

All outputs (dT, dq, du, dv, rain, snow) are divided by `dtime` before returning (`:1130-1141`). `do_strat=.false.`, so no cloud tracers are touched.

**dry_convection** (`dry_convection.f90:120`):
1. Build the parcel profile from the lowest level with lapse factor `gamma` (`capecalc`, `:237`), giving CAPE, CIN, LCL and LZB.
2. Over the unstable layer, shift the parcel profile by the mass-weighted mean of (T−T_p), which conserves enthalpy (`:174-197`).
3. Relax: `dt_tg=(tp-tg)/tau` (`:203`).

There is no moisture tendency. It registers its own diags under module `dry_convection` (CAPE, CIN, LZB, LCL, parcel_temp, dt_tg, ...).

**lscale_cond** (`lscale_cond.F90:79`):
1. Compute q_s and dq_s/dT via `compute_qs(..., hc=hc, dqsdT=...)` (`:145`).
2. Where q>q_s, set Δq = (q_s−q)/(1+(L/c_p)dq_s/dT) and ΔT = −(L/c_p)Δq, a one-step moist-adiabatic adjustment (`:155-170`). L is L_s where `coldT`, otherwise L_v.
3. Optional `precip_evap`.
4. `precip = −Σ Δq·dp/g ≥ 0` (`:190-194`), assigned to snow where `coldT`, otherwise rain.

**sat_vapor_pres interface used here.**
- `lookup_es`/`escomp(T, es)` [Pa] in `rh_calc` (`:1563`) and for the `e_sat` diag (`:1217`).
- `compute_qs(T, p, qs [, hc, dqsdT])` in lscale_cond and the cloud schemes: `qs = ε·es/(p−(1−ε)es)`, capped at ε when the denominator ≤ 0 (`sat_vapor_pres_k.F90:513-526`).
- `escomp`/`descomp` in betts_miller.
- Temperatures outside `tcmin..tcmax` make the table overflow: `qs=-999` plus an error (`sat_vapor_pres.F90:1978-1984`, `sat_vapor_pres_k.F90:530`).

### 3e. Cloud chain → radiation

`cloud_simple` (`cloud_simple.F90:100`) runs these steps:
1. `qs = compute_qs(T,p)`, then `rh = q/qs` (unclipped) (`:116-117`).
2. Liquid fraction is a linear ramp between `T_min` and `T_max` (`:138`). `reff = reff_liq·f + reff_ice·(1−f)` in µm (`:154`).
3. `large_scale_cloud_diag` (`:123` → `large_scale_cloud.F90:141`):
   - RH_crit profile (`:169`);
   - cf from the selected formula (`:235`). Default 'linear': `cf = a(p)(rh−1)+1`, with `a` going from `linear_a_surf` to `linear_a_top` (`:312-326`);
   - optional ω suppression in descent below `adj_pres_threshold` (`:200`);
   - optional freeze-dry scaling by q/q_polar (`:214`);
   - clip to [0,1].
3a. **Cloud-locking** (optional, `cloud_simple.F90:166-170`): if `do_cloud_locking` (from `cloud_locking_nml`), `cf` is overwritten by the prescribed 3-D field read from `INPUT/<cloud_locking_file>.nc` via the `interpolator` (ozone-style: `interpolator_init` in `cloud_simple_init`, `interpolator(...)` per step, `CONSTANT` out-of-bounds), then clipped to [0,1]. This fully overrides the omega and freeze-dry polar adjustments, which happen inside `large_scale_cloud_diag` (step 3) before the override. `do_cloud_locking` and `do_add_stratocumulus` are mutually exclusive (FATAL at init), so the marine stratocumulus adjustment in step 4 cannot modify the prescribed `cf` either — only the file sets the amount. Steps 5-6 (qcl_rad, diagnostics) still run on the prescribed cloud.
4. Optional `marine_strat_cloud_diag` (**locked out under cloud-locking**, see 3a): (`:126` → `marine_strat_cloud.F90:136`):
   - Over ocean, find the strongest dθ/dp inversion below 800 hPa (`:262-288`).
   - Where ω>0, set `cf=max(cf, strat)`. `strat` comes from LTS/Slingo/EIS (Wood–Bretherton)/ECTEI/Park ELF.
   - EIS and ELF use the driver's `klcls`, `temp_2m`, `q_2m` and `rh_2m`, plus `lcl()` from `lcl.F90`.
5. `qcl_rad = cf × in-cloud qcl` (`:162-177`). In-cloud qcl ramps with T from 3e-4 to `qcl_val` g/kg, converted to kg/kg.
6. Optional `cloud_cover_diags` (diagnostics only, `cloud_cover_diags.F90:77`).

`cloud_spookie` (`cloud_spookie.F90:138`):
- Protocol 1: cf from an RH_crit linear profile.
- Protocol 2: cf = (rh−rh_min)/(rh_max−rh_min) (`:290-308`).
- `reff` = 10 µm (liquid) / 20 µm (ice) (`:223`), and `qcl` from p or T (`:321-346`).
- `cca` stays 0.

Both schemes register diags under the module name `cloud_simple`.

**To radiation.** `cf_rad`, `reff_rad` (converted to metres at `idealized_moist_phys.F90:1283`) and `qcl_rad` go only to `run_socrates` (`:1292-1293`). Grey and RRTM never see clouds; the RRTM arguments are commented out at `:1261-1262`. See [radiation.md](radiation.md).

## 4. Data flow

### 4a. Key arrays (all module-level unless noted; `(is:ie,js:je[,nlev])`)

| Name | Shape | Units | Writer(s) | Reader(s) |
|---|---|---|---|---|
| `dt_ug, dt_vg` (arg) | 3-D | m s⁻² | RAS (`:1012`), rayleigh drag (`:1301`), damping (`:1321`), vert_turb/diff (`:1334,:1384`) | dyn core |
| `dt_tg` (arg) | 3-D | K s⁻¹ | conv (`:1033`), cond (`:1056`), grey up / RRTM / SOCRATES, local heating (`:1270`), gp_surface, drag, damping, diffusion (`:1384,:1422`) | dyn core |
| `dt_tracers(:,:,:,nsphum)` (arg) | 3-D | kg kg⁻¹ s⁻¹ | conv (`:1034`), cond (`:1057`), damping, vert_turb, diffusion | dyn core |
| `tg_tmp, qg_tmp` (local) | 3-D | K, kg/kg | conv branch (`:935-936` etc.) | `lscale_cond` (`:1043`), `rh_calc` (`:1433`) |
| `conv_dt_tg, conv_dt_qg` | 3-D | K s⁻¹, kg kg⁻¹ s⁻¹ (after division) | convection branch | `:1033-1034`, diags |
| `cond_dt_tg, cond_dt_qg` | 3-D | K s⁻¹, kg kg⁻¹ s⁻¹ | `lscale_cond` (`:1043-1050`) | `:1056-1057` |
| `rain, snow` | 2-D | kg m⁻² per delta_t inside the schemes, then kg m⁻² s⁻¹ | conv, cond | `precip`, diags |
| `precip` | 2-D | kg m⁻² s⁻¹ | `:943, :972, :1015, :1054` | `precipitation` diag (`:1062`) only |
| `depth_change_conv/cond/lh` | 2-D | m of liquid water per delta_t (`rain[kg m⁻²]/dens_vapor`, `DENS_VAPOR=DENS_H2O`, `src/shared/constants/constants.F90:272`) | conv (`:941,:970`), cond (`:1051`), `surface_flux` (lh, `src/coupler/surface_flux.F90:634-637`) | bucket (`:1453`). `surface_flux` declares conv/cond `intent(in)` but never uses them |
| `bucket_depth` | `(:,:,2)` | m | init (`:494,:639-640`), `mixed_layer_init` restart, bucket step (`:1473-1496`) | `surface_flux` (`(:,:,current)`), `mixed_layer_end` |
| `t_surf` | 2-D | K | `mixed_layer_init`/`mixed_layer` (intent inout) | surface_flux, grey up, RRTM, SOCRATES |
| `flux_t, flux_q, flux_r, flux_u, flux_v` + `d*dt_*` | 2-D | W m⁻², kg m⁻² s⁻¹, Pa | `surface_flux` | `gcm_vert_diff_down` (u, v), `mixed_layer` (t, q, r, derivatives) |
| `net_surf_sw_down, surf_lw_down` | 2-D | W m⁻² | grey down / RRTM / SOCRATES | `mixed_layer` |
| `albedo` | 2-D | – | `mixed_layer_init` (or 0 if gp_surface) | radiation, `mixed_layer` |
| `klcls, klzbs` | 2-D int | level index | conv schemes (SBM, BM, DRY, RAS) | `cloud_simple` (marine Sc), `vert_turb_driver` (`do_lcl_diffusivity_depth`) |
| `cape, cin` | 2-D | J kg⁻¹ | SBM, BM, DRY | diags |
| `cf_rad, reff_rad, qcl_rad, cca_rad` (local) | 3-D | 0-1, µm (m after `:1283`), kg/kg, 0-1 | cloud scheme | `run_socrates` (not cca) |
| `temp_2m, q_2m, rh_2m` | 2-D | K, kg/kg, 0-1 | `surface_flux` | diags; `cloud_simple` **on the next step** |
| `diff_m, diff_t`, `z_pbl/pbltop` | 3-D / 2-D | m² s⁻¹ / m | `vert_turb_driver` | `gcm_vert_diff_down`; `damping_driver` (next step's `pbltop`) |
| `Tri_surf` | type | – | `gcm_vert_diff_down` | `mixed_layer`, `gcm_vert_diff_up` |
| `land` | 2-D logical | – | init (§4b) | `mixed_layer_init`, `surface_flux`, cloud ocean mask, bucket cap |

**Sign and units conventions.**
- All `dt_*` are tendencies (per second); positive means an increase.
- Schemes return either increments or rates:
  - qe_moist_convection, betts_miller and lscale_cond return **increments over `delta_t`**, and the driver divides by `delta_t`;
  - dry_convection and RAS return **rates**.
- The humidity tendency goes only into `dt_tracers(:,:,:,nsphum)`. No other tracer is touched by moist physics, apart from `damping_driver` and `vert_turb`/`vert_diff`, which receive the whole `dt_tracers`.
- The convection and condensation schemes treat `grid_tracers(...,nsphum)` as **specific humidity**. qe and bm convert to mixing ratio internally via `r=q/(1-q)` (`qe_moist_convection.F90:295`).

**Precipitation path.** The driver accumulates `precip` = convective (rain or rain+snow) + condensation rain + snow, in kg m⁻² s⁻¹. It is only a diagnostic. The water reaches the surface only through `depth_change_conv` and `depth_change_cond` in the bucket. The mixed layer receives no precipitation, and the latent flux `flux_q` drives evaporation only.

### 4b. Land and bucket hydrology (inside this file)

**Land mask** (`:593-624`), selected by `land_option`:
- `'input'`: reads `land_field_name` from `land_file_name` on the global grid; `land = land_ones>0`. The size check uses `.or.` (`:600`).
- `'zsurf'`: `land = z_surf > 10 m`. The threshold is hard-coded (`:621`).
- `'all_land'`: everywhere land.
- `'none'` (default): no land.

`land_roughness_prefactor` multiplies `rough_mom/heat/moist` over land **only for `'input'`** (`:627-635`).

The mask is used by:
- `mixed_layer_init` (albedo and land heat capacity; see the surface doc);
- `surface_flux` (`land`, `seawater=.not.land`);
- the cloud ocean mask;
- the bucket cap.

`fracland` passed to `vert_turb_driver` is always 0 (`:541`).

**Bucket** (`bucket=.true.`, Manabe 1969). The reservoir starts at:
- `init_bucket_depth=1000 m` everywhere, which is effectively infinite over ocean;
- `init_bucket_depth_land=20 m` on land, for both time levels (`:637-642`).

A `mixed_layer.res` restart may overwrite these values (`mixed_layer.F90:334-335`).

The bucket then evolves as follows:
- **Evaporation.** `surface_flux` scales evaporation over land by `min(1, depth/(0.75*max_bucket_depth_land))`. It caps evaporation at the available water, and sets `q_surf0=q_atm` (no evaporation) where the bucket is empty (`surface_flux.F90:472-477, 621-641`).
- **Per-step update** (`:1444-1507`):
  1. `dt_bucket = depth_change_cond + depth_change_conv - depth_change_lh`, in m per delta_t (`:1453`).
  2. Optional spectral diffusion `diffuse_surf_water`, only if `damping_coeff_bucket>0` and not COLUMN_MODEL (`:1465-1469`).
  3. Leapfrog `bucket(future)=bucket(previous)+dt_bucket`, with a Robert–Asselin–Williams filter using `robert_bucket` (0.04) and `raw_bucket` (0.53) (`:1473-1487`).
  4. Clip at 0 (`:1489`).
  5. Cap land points at `max_bucket_depth_land` (0.15 m) if `finite_bucket_depth_over_land` (`:1492-1496`).

`future` is computed locally and not fed back (`:1446-1450`).

## 5. Namelists (behaviour-changing switches; full lists in [../generated/namelists.md](../generated/namelists.md))

**`idealized_moist_phys_nml`** (`idealized_moist_phys.F90:166-178`)

| var (default) | effect |
|---|---|
| `convection_scheme` ('unset') | Selects the convection branch (§3a). With 'unset' and no legacy flag, the run dies on step 1 |
| `lwet_convection`, `do_bm`, `do_ras` (F) | Legacy selectors, used only when the scheme is 'unset' |
| `do_lscale_cond` (T) | Runs `lscale_cond`. The `precipitation` diag and `depth_change_cond` exist only when this is T |
| `do_cloud_simple` / `do_cloud_spookie` (F) | Diagnostic clouds. Radiatively active only via SOCRATES |
| `two_stream_gray` (T) / `do_rrtm_radiation` / `do_socrates_radiation` (F) | Radiation choice. Grey and RRTM are mutually exclusive. Nothing prevents grey together with SOCRATES |
| `turb` (F) | Vertical diffusion, boundary layer, **and the mixed-layer SST update** (row 13c lies inside `if(turb)`) |
| `mixed_layer_bc` (F) | Initialises and steps the slab ocean. Required if `turb` (`:1368`) unless `gp_surface` |
| `gp_surface` (F) | Schneider–Liu fixed bottom heating plus Rayleigh drag; skips `surface_flux` |
| `do_virtual` (F) | Virtual-temperature buoyancy in `vert_diff_init` |
| `do_lcl_diffusivity_depth` (F) | `vert_turb_driver` uses `klcls` for the diffusivity depth; needs moist convection |
| `do_damping` (F), `do_local_heating` (F) | MiMA damping_driver; prescribed heating file (hs_forcing) |
| `roughness_heat/moist/mom` (0.05 m), `land_roughness_prefactor` (1) | Surface roughness lengths |
| `land_option`, `land_file_name`, `land_field_name` | §4b |
| `bucket`, `init_bucket_depth(_land)`, `max_bucket_depth_land`, `robert_bucket`, `raw_bucket`, `damping_coeff_bucket`, `finite_bucket_depth_over_land` | §4b |
| `do_simple` (F) | Affects only the `rh` diagnostic denominator (`:1566-1570`) |

**Scheme namelists:**
- `qe_moist_convection_nml` (`qe_moist_convection.F90:79`):
  - `tau_bm`=7200 s (relaxation time);
  - `rhbm`=0.8 (reference RH);
  - `Tmin`/`Tmax`=173/335 K (LCL lookup-table range);
  - `val_inc`.
- `betts_miller_nml` (`betts_miller.f90:53-57`):
  - `tau_bm`, `rhbm`;
  - `do_simp` (T: lengthen τ_T when P_T>P_q);
  - `do_shallower` / `do_changeqref` (shallow-convection variants);
  - `do_envsat` (q_ref = rhbm × saturation of the environment instead of the parcel);
  - `do_taucape`, `capetaubm`, `tau_min` (τ ∝ CAPE^-1/2);
  - `buoyancy_kick` (added to the parcel start T, `:517`).
- `ras_nml` (`ras.f90:161`):
  - `fracs`, `rasal0`, `puplim`, `aratio`;
  - `cufric` (momentum transport);
  - `rh_trig`;
  - `ncrnd`/`krmin`/`krmax`/`botop` (cloud-type order);
  - `rn_*` (precipitation efficiency);
  - `evap_on`/`cfrac`/`hcevap` (rain re-evaporation);
  - `modify_pbl`, Tokioka options.
- `dry_convection_nml` (`dry_convection.f90:37`):
  - `tau`=7200 s;
  - `gamma`=1, the fraction of the dry adiabat used for the parcel lapse rate.
- `lscale_cond_nml` (`lscale_cond.F90:60`):
  - `hc`=1, the RH threshold that scales e_s;
  - `do_evap` (F: re-evaporate falling precipitation into subsaturated layers below);
  - `do_simple` (F: always L_v, never snow).
- `cloud_simple_nml` (`cloud_simple.F90:46`):
  - `T_min`/`T_max` = −40/−5 °C (liquid–ice ramp);
  - `reff_liq`/`reff_ice` = 14/25 µm;
  - `qcl_val`=0.2 g/kg;
  - `do_qcl_with_temp` (T);
  - `do_add_stratocumulus` (F);
  - `do_cloud_cover_diags` (T).
- `cloud_locking_nml` (`cloud_simple.F90:59`):
  - `do_cloud_locking` (F: prescribe cloud fraction from a file instead of diagnosing it);
  - `cloud_locking_file` ('' : bare name; the model reads `INPUT/<name>.nc`, field `cloud_locking_field`, default `'cf'`; 3-D `(lon,lat,pfull)`, static, any lon/lat grid — see `exp/test_cases/simple_clouds/input/cloud_locking_t42.nc` for a dummy).
- `large_scale_cloud_nml` (`large_scale_cloud.F90:60`):
  - `cf_diag_formula_name` ('linear', or spookie/sundqvist/smith/slingo/xr96);
  - the RH_crit profile (`rhcsfc/rhc700/rhc200`, or fitted/poly);
  - `linear_a_surf/top/power`;
  - `do_adjust_cld_by_omega`;
  - `do_freezedry`.
- `marine_strat_cloud_nml` (`marine_strat_cloud.F90:41`):
  - `sc_diag_method` ('Park_ELF', or LTS/SLINGO/EIS_WOOD/ECTEI);
  - `dthdp_min_threshold`;
  - `park_a/b`.
- `cloud_cover_diag_nml` (`cloud_cover_diags.F90:30`):
  - `overlap_assumption` ('maximum-random');
  - `mid_cld_bottom`, `high_cld_bottom`.
- `cloud_spookie_nml` (`cloud_spookie.F90:55`):
  - `spookie_protocol` (2);
  - `rhc_*`, `rh_min_*`, `rh_max_*`.
- `sat_vapor_pres_nml` (`sat_vapor_pres.F90:551-556`):
  - `do_simple` (pure Clausius–Clapeyron table, `sat_vapor_pres_k.F90:233-238`);
  - `tcmin`/`tcmax` (table range in °C);
  - `use_exact_qs`;
  - `do_not_calculate`.

## 6. CPP-conditional behaviour

| Flag | Builds (`../generated/builds.md`) | Effect in this file |
|---|---|---|
| `INTERNAL_FILE_NML` | all (compile.sh base flags) | Namelists are read from `input_nml_file` (`:3-7, :371-373`). The cloud modules depend on it: their non-internal branch calls `file_exist`, which they never import (for example `cloud_simple.F90:62`) |
| `COLUMN_MODEL` | column, socrates_column | `get_axis_id`, `get_num_levels`, `get_surf_geopotential` come from `column_mod`, and `get_grid_domain`/`grid_domain` from `spec_mpp_mod` (`:41-44`). Otherwise they come from `spectral_dynamics_mod` and `transforms_mod` (`:45-46`). No `diffuse_surf_water` (`:1465-1469`) and no `bucket_diffusion` diag (`:1503-1505`) |
| `RRTM_NO_COMPILE` | dry, grey, socrates, socrates_column | The `use rrtm*` lines are dropped (`:67-77`). `do_rrtm_radiation=.true.` is FATAL at init (`:828-830`) and at each step (`:1251-1253`) |
| `SOC_NO_COMPILE` | column, dry, grey, **isca** | SOCRATES `use` lines are dropped (`:79-84`). `do_socrates_radiation` is FATAL (`:845-847, :1274-1276`), and `run_socrates_end` is skipped (`:1528-1532`) |

Consequences:
- The `isca` build has RRTM but **no SOCRATES**, so clouds there are diagnostic only.
- Radiatively active clouds need the `socrates` or `socrates_column` build.

## 7. Extension points: adding a new physics scheme

Example: a new convection scheme `MYCONV` with module `my_conv_mod`.

1. **Source and build.** Put the module under `src/atmos_param/my_conv/`. Add its path to every relevant `src/extra/model/<build>/path_names` (for example `src/extra/model/isca/path_names`). Re-run `docs/knowledge_graph/build_graph.py`.
2. **Use statement.** Add `use my_conv_mod, only: my_conv_init, my_conv, my_conv_end` to the block at `idealized_moist_phys.F90:17-65` (next to `:37`).
3. **Selector.** Add `MY_CONV = 5` to the parameter list (`:108-113`). Add an `else if(uppercase(trim(convection_scheme)) == 'MYCONV')` branch before the `else` at `:462`, and extend the FATAL message at `:463`. A standalone (non-convection) process should instead get a `logical :: do_myproc=.false.` near `:121`, added to the namelist group at `:166-178`.
4. **Init.** Add `case(MY_CONV); call my_conv_init(axes, Time)` inside `select case(r_conv_scheme)` (`:757-809`). For a standalone process, call it near `lscale_cond_init` (`:688`), after `axes = get_axis_id()` at `:690`. Register diagnostics next to `:692-730`, using `register_diag_field(mod_name, 'dt_tg_myproc', axes(1:3), Time, ..., 'K/s')`. **Never register a name twice** (see Gotchas).
5. **Per-step call.**
   - For a convection scheme, add a `case(MY_CONV)` to the select at `:920-1030`. Inputs come from the `previous` level: `tg(:,:,:,previous)`, `grid_tracers(:,:,:,previous,nsphum)`, `p_full/p_half(:,:,:,previous)`.
   - The branch must set **all** of: `conv_dt_tg`, `conv_dt_qg` (as rates, K/s and kg/kg/s; divide increments by `delta_t`), `tg_tmp`/`qg_tmp` (the provisional state after the increment), `rain`/`precip` (kg m⁻² s⁻¹), `depth_change_conv` (m per delta_t, = increment kg m⁻²/`dens_vapor`), and `klcls`/`klzbs` if clouds or `do_lcl_diffusivity_depth` will be used.
   - `:1033-1034` then adds the tendencies.
   - For a standalone moist process, insert the call between the condensation block end (`:1064`) and the cloud block (`:1066`). Add to `dt_tg` and `dt_tracers(:,:,:,nsphum)` directly, and add surface water to `precip` and `depth_change_cond` (or a new array summed into `dt_bucket` at `:1453`).
   - A process that must see radiation or surface fluxes belongs after `:1294`. Anything that must be implicitly diffused has to finish **before** `non_diff_dt_*` is saved at `:1379`.
6. **Diagnostics.** Use `if(id_x>0) used = send_data(id_x, field, Time)` immediately after the computation.
7. **Teardown.** Add `if(r_conv_scheme==MY_CONV) call my_conv_end` in `idealized_moist_phys_end` (`:1512-1534`).
8. **Python side.** Namelist values are passed through by Isca's Python `Experiment` (no code change needed). Diags must be requested as module `atmosphere`, or as the scheme's own `mod_name`.

## 8. Gotchas

1. **Uninitialised `conv_dt_qg` added to q.** It is allocated without a value (`:557`). The DRY (`:980-990`) and NONE (`:1022-1025`) branches never set it, yet `:1034` always adds it to `dt_tracers(nsphum)`. This silently depends on the allocator returning zeros.
2. **Bucket fed by unset arrays.**
   - `depth_change_conv` is set only by SBM and BM (`:941, :970`). Under RAS, DRY and NONE it is uninitialised (`:497`), so with `bucket=.true.` RAS convective rain **never reaches the bucket**, and garbage may.
   - `depth_change_cond` is set only if `do_lscale_cond` (`:1051`).
   - Neither array is reset each step.
3. **RAS unit mismatch.** `tg_tmp = tg + conv_dt_tg` and `qg_tmp = q + conv_dt_qg` (`:1010-1011`) add a *rate* to a state. `lscale_cond` and the `rh` diag therefore effectively see the pre-convection state.
4. **Default config dies on step 1.** `convection_scheme='unset'` with no legacy flag leaves `r_conv_scheme=UNSET`. Init succeeds, then `case default` is FATAL at `:1027-1028`.
5. **`flux_u` and `flux_v` are registered twice** (`:704-707` and `:725-726`). If they are listed in diag_table, the second registration hits diag_manager's FATAL "ALREADY registered" (`src/shared/diag_manager/diag_manager.F90:706-713`). If not listed, registration returns early (`diag_manager.F90:668-671`), so the bug stays latent. `temp_2m`, `u_10m`, `v_10m`, `sphum_2m`, `rh_2m`, `flux_u` and `flux_v` are also sent twice per step (`:1214-1226`, `:1232-1237`). This is harmless for averages, but with `gp_surface=.true.` the 2 m fields are sent uninitialised.
6. **The `precipitation` diag is sent only inside `do_lscale_cond`** (`:1062`). The local `convective_rain` is computed but never output.
7. **Bucket diags are mislabelled.** `bucket_depth_conv/cond/lh` are registered as 'm/s' (`:735-740`) but hold metres per `delta_t` (2Δt). Only `bucket_diffusion` is divided by `delta_t` (`:1504`).
8. **No snow, in practice.** `coldT` is `.false.` from `:561` and is never updated, so every scheme returns snow = 0 and lscale_cond always uses L_v.
9. **The SST does not evolve without `turb`.** `mixed_layer` is called only inside `if(turb)` (`:1400`). With `turb=.false.` and `mixed_layer_bc=.true.`, `t_surf` stays at its initial value. With neither `mixed_layer_bc` nor `gp_surface`, `t_surf` is never set at all, yet `surface_flux` and the radiation still read it.
10. **Clouds use lagged and indexed inputs.**
    - `cloud_simple` reads `temp_2m/q_2m/rh_2m` from the previous step; on step 1 they are uninitialised (`:533-537`).
    - With NONE convection, `klcls=0` (`:916`), so marine Sc (default `Park_ELF`) indexes `pfull(i,j,0)` (`marine_strat_cloud.F90:320`).
    - Cloud T and q are from the `previous` level while p and z are from `current` (`:1079-1086`).
11. **Clouds reach SOCRATES only.** The FATAL checks are at `:406-410`. `reff_rad` is converted to metres in place at `:1283`, and `cca_rad` is ignored. `cloud_simple_end` is never called.
12. **The humidity index may be a mixing ratio.** `nsphum` comes from `nhum`, which is `mix_rat` if that tracer exists (`spectral_dynamics.F90:381-383`). The moist schemes assume specific humidity.
13. **There are three different `do_simple` switches**: `idealized_moist_phys_nml` (the RH diag only), `lscale_cond_nml` (L_v only, no snow) and `sat_vapor_pres_nml` (Clausius–Clapeyron table). Set them consistently for simplified-thermodynamics runs.
14. **The `rh` diag is not model state.** It uses the post-convection, pre-condensation provisional `tg_tmp`/`qg_tmp` with the `previous` pressure (`:1433`).
15. **Betts–Miller `do_taucape` overwrites the module variable `tau_bm`** (`betts_miller.f90:246`), so τ ratchets across columns and steps. `capeflag` is copied from the uninitialised local `capeflag1` (`:203`).
16. **qe outputs `invtau_q/t_relaxation` are only valid for the last column.** The whole array is zeroed inside the i,j loop (`qe_moist_convection.F90:304-305`). They are unused by the driver.
17. **More uninitialised values.**
    - `rough` (passed to `vert_turb_driver`) is never set.
    - `pbltop` is uninitialised for `damping_driver` on step 1 (`:1319`).
    - `mixed_layer_init` declares `bucket_depth` `intent(out)` (`mixed_layer.F90:229`), yet the driver pre-fills it at `:494-642` and relies on the values surviving.
18. **The timestep differs between modules.** `mixed_layer` receives `dt_real` (`:1409`), while every other scheme receives `delta_t` (2Δt on leapfrog steps).
19. **Diag-name traps.** The `rho_drag` diag actually sends `dhdt_surf` (`:1204`). `drag_m/t/q` are `cd_*·|v|` (`:1198-1200`). `cd_*` are the raw coefficients.
20. **Choosing `DRY` while leaving `do_lscale_cond=.true.` (the default) only gives a warning** (`:821-823`). Condensation still runs.
21. **XR96 cloud fraction reads `qcl_rad` before it is computed.** `cloud_simple` passes its `intent(out)` `qcl_rad` into `large_scale_cloud_diag` (`cloud_simple.F90:123`), but `calc_qcl_rad` only fills it later (`:130`). The XR96 formula uses it in its exponent (`large_scale_cloud.F90:298`). In practice it receives the driver's `qcl_rad=1e-8` (`idealized_moist_phys.F90:1075`), so XR96 gives near-zero cloud except where rh≥1.
22. **Marine stratocumulus relies on non-conforming code.** `marine_strat_cloud_diag` and `estimate_stratiform_cld` declare `cf` as `intent(out)` (`marine_strat_cloud.F90:144, :224`), yet they compute `max(strat, cf)`. The large-scale `cf` therefore survives only because compilers do not clobber assumed-shape `intent(out)` arrays.
23. **`net_surf_sw_down`/`surf_lw_down` are uninitialised when grey radiation is off.** They are allocated bare (`:554-555`) and set only in `two_stream_gray_rad_down` (`:1116-1124`), yet are always passed to `run_rrtmg` (`:1260-1261`) and `run_socrates` (`:1291`). Grey+RRTM is FATAL (`:403`), but nothing prevents `two_stream_gray=.false.` together with RRTM or SOCRATES, which then reads uninitialised arrays.

## 9. Graph discrepancies

> **Status (extractor updated after this section was written):** Items 1 and 2 are **fixed**: alternative imports are resolved with CPP tags, and CPP conditions are shown per line. Items 3–5 remain true; always pass `--build` and qualify ambiguous names with their module. The items below record what the doc author originally observed.

1. Without `--build`, `callees idealized_moist_phys_init --all` shows `column_mod::get_axis_id`, `column_mod::get_num_levels` and `column_mod::get_surf_geopotential` with no `COLUMN_MODEL` tag. With `--all --build isca` they **disappear entirely**. The code takes them from `spectral_dynamics_mod` in non-column builds (`idealized_moist_phys.F90:46`). Resolving `get_grid_domain` to `spec_mpp_mod` is correct, because `transforms_mod` re-exports it (`src/atmos_spectral/tools/transforms.F90:37,182`).
2. When call sites are merged, a CPP tag from one site is applied to all of them:
   - `register_diag_field` is shown as `[cpp: !RRTM_NO_COMPILE]`, but only `:839` is guarded;
   - `send_data` in `idealized_moist_phys` is shown as `[cpp: !COLUMN_MODEL]`, but only `:1504` is;
   - `error_mesg` at `:1028, :1369` is shown as `RRTM_NO_COMPILE | SOC_NO_COMPILE`, but those two calls are unconditional.
3. `callers betts_miller/ras/lscale_cond/qe_moist_convection` (without `--build`) list `moist_processes_mod::moist_processes` as a caller. That module is compiled in no build, so `--build <x>` correctly drops it. Always filter by build when asking "who calls this scheme".
4. There are two `rh_calc` procedures, `idealized_moist_phys_mod::rh_calc` (`:1537`) and `moist_processes_mod::rh_calc`, so qualify the name with its module.
5. The graph records the `query_method` import (`:59`), but its only use is commented out (`:787`).
