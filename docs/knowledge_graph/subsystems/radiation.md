# Radiation subsystem (grey two-stream, RRTMG, SOCRATES) and shared solar geometry

Hand-written companion to the auto-generated references. All paths are relative to the repo root, and `file:line` refers to the tree at commit `d1321ac`.
Abbreviations used in citations:
- **IMP** = `src/atmos_spectral/driver/solo/idealized_moist_phys.F90`
- **TS** = `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90`
- **RR** = `src/atmos_param/rrtm_radiation/rrtm_radiation.F90`
- **SI** = `src/atmos_param/socrates/interface/socrates_interface.F90`
- **AST** = `src/shared/astronomy/astronomy.f90`

## 1. Purpose and scope

The model has three mutually exclusive radiation schemes. Each computes a full-level temperature tendency, which it **adds** into the physics accumulator `dt_tg`. Each also returns two surface fluxes that the slab ocean (`mixed_layer`) consumes: `net_surf_sw_down` (net downward SW absorbed at the surface) and `surf_lw_down` (downward LW at the surface).
- **Grey/semi-grey two-stream** (`two_stream_gray_rad_mod`). It has five `rad_scheme` variants and is split into a `_down` and an `_up` call either side of the surface-flux computation.
- **RRTMG** (`rrtm_radiation` wrapper around AER's RRTMG_LW/SW "nomcica" code). It is clear-sky only and supports sub-stepping (`dt_rad`).
- **SOCRATES** (`socrates_interface_mod` and helpers). It wraps the Met Office core, which lives **outside the repo**. It supports clouds from `cloud_simple`/`cloud_spookie` and sub-stepping (`dt_rad`).

All three schemes take cos(zenith) and the inverse-squared distance from `astronomy_mod::diurnal_solar` (`AST:1126`). Ozone and CO2 can be read from files through `interpolator_mod`.

Out of scope, covered elsewhere: the rest of the physics driver (`moist_physics_and_convection.md`), the internals of `mixed_layer`/`surface_flux`, and the cloud schemes themselves.
Auto-generated tables:
- [../generated/modules/two_stream_gray_rad_mod.md](../generated/modules/two_stream_gray_rad_mod.md)
- [rrtm_radiation](../generated/modules/rrtm_radiation.md) and [rrtm_vars](../generated/modules/rrtm_vars.md)
- [socrates_interface_mod](../generated/modules/socrates_interface_mod.md), [socrates_config_mod](../generated/modules/socrates_config_mod.md) and [socrates_calc_mod](../generated/modules/socrates_calc_mod.md)
- [astronomy_mod](../generated/modules/astronomy_mod.md) and [interpolator_mod](../generated/modules/interpolator_mod.md)
- [../generated/builds.md](../generated/builds.md), [../generated/namelists.md](../generated/namelists.md) and [../generated/diagnostics.md](../generated/diagnostics.md)

## 2. Files and modules

| File | Module | Role | Builds that compile it |
|---|---|---|---|
| TS | `two_stream_gray_rad_mod` | Grey/semi-grey schemes; `_init/_down/_up/_end` | column, dry, grey, isca, socrates, socrates_column |
| RR (lines 1–219) | `rrtm_vars` | RRTM namelist `rrtm_radiation_nml` (`RR:205`), state arrays, stored tendencies | column, isca |
| RR (lines 221–1162) | `rrtm_radiation` | `rrtm_radiation_init` `:229`, `interp_temp` `:502`, `run_rrtmg` `:547`, `write_diag_rrtm` `:1060`, `rrtm_radiation_end` `:1151` | column, isca |
| `src/atmos_param/rrtm_radiation/rrtmg_sw/gcm_model/src/rrtmg_sw_rad.nomcica.f90` | `rrtmg_sw_rad` | `rrtmg_sw` `:78`: column loop → `inatm_sw` → `cldprop_sw` → `setcoef_sw` → `spcvrt_sw` | column, isca |
| `.../rrtmg_lw/gcm_model/src/rrtmg_lw_rad.nomcica.f90` | `rrtmg_lw_rad` | `rrtmg_lw` `:80`: `inatm` → `cldprop` → `setcoef` → `taumol` → `rtrn`/`rtrnmr` | column, isca |
| `.../rrtmg_{lw,sw}/gcm_model/src/rrtmg_{lw,sw}_init.f90` | `rrtmg_lw_init`, `rrtmg_sw_init` | `rrtmg_lw_ini(cpdair)` `:28` and `rrtmg_sw_ini(cpdair)` `:28`: load k-tables and reduce g-points | column, isca |
| `.../rrtmg_lw/.../rrtmg_lw_k_g.f90`, `.../rrtmg_sw/.../rrtmg_sw_k_g.f90`, `modules/rrlw_kg*.f90`, `modules/rrsw_kg*.f90` | `rrlw_kgNN`, `rrsw_kgNN`, k_g data | Opaque absorption-coefficient tables (treat as data) | column, isca |
| Other `.../rrtmg_*/gcm_model/src/*.f90` and `modules/*.f90` (`rtrn*`, `taumol`, `setcoef`, `reftra`, `vrtqdr`, `spcv*`, `cldpr*`, `mcica_*`, `parkind`, `parrrtm`, `parrrsw`, `rr?w_con` ...) | RRTMG internals | Standard AER RRTMG; not modified for Isca | column, isca |
| `src/atmos_param/socrates/interface/socrates_interface.F90` | `socrates_interface_mod` | `socrates_init` `:99`, `socrates_interface` `:592` (one LW or SW pass), `run_socrates` `:916` (driver entry), `run_socrates_end` `:1640`, `interp_temp` `:1651` | socrates, socrates_column |
| `.../socrates/interface/socrates_config_mod.f90` | `socrates_config_mod` | `socrates_rad_nml` (`:121`) and gas mixing ratios | socrates, socrates_column |
| `.../socrates_calc.F90` | `socrates_calc_mod` | `socrates_calc` `:25`: set_* → `radiance_calc` (external) → heating rate | same |
| `.../read_control.F90` | `read_control_mod` | Fills `StrCtrl` (two-stream method, gases, clouds) for SW (`ip_solar`) or LW (`ip_infra_red`) | same |
| `.../set_control.F90`, `set_dimen.F90`, `set_atm.F90`, `set_bound.F90`, `set_aer.F90` | `set_*_mod` | Fill SOCRATES derived types (`StrDim`, `StrAtm`, `StrBound`, `StrAer`) | same |
| `.../socrates_set_cld.F90` | `socrates_set_cld` | `set_cld` `:15`: the cloud set-up actually called | same |
| `.../set_cld.F90` | `set_cld_mod` | Legacy allocate-only `set_cld`; **unused** | same |
| `.../compress_spectrum.F90` | `compress_spectrum_mod` | `use`d by SI:607 but **never called** | same |
| `.../soc_constants.f90` | `soc_constants_mod` | `r_def` = real(15,307) and `i_def` | same |
| AST | `astronomy_mod` | Orbit table, `diurnal_solar`, `daily_mean_solar`, `annual_mean_solar`, `diurnal_exoplanet` | all except barotropic and shallow |
| `src/atmos_shared/interpolator/interpolator.F90` | `interpolator_mod` | Reads time-varying climatologies from `INPUT/<file>.nc` (`:363`) and interpolates them to the model grid and pressure | all except barotropic |

**External SOCRATES core (not in repo).** `src/atmos_param/socrates/src/trunk` is symlinked to `$GFDL_SOC` at build time by `SocratesCodeBase` (`src/extra/python/isca/codebase.py:315-345`, method `simlink_to_soc_code`). If `GFDL_SOC` is unset, compilation of the socrates builds raises `OSError` (`:339-344`). The interface depends on:
- Modules: `def_control` (`StrCtrl`, `allocate_control`), `def_spectrum` (`StrSpecData`), `def_dimen` (`StrDim`), `def_atm`, `def_bound`, `def_cld`, `def_aer`, `def_out` (types plus `allocate_*`/`deallocate_*`), `rad_pcf` (`ip_*` flags), `gas_list_pcf` (`ip_h2o`, `ip_co2`, ...), `realtype_rd` (SI:604).
- Routines: `read_spectrum` (SI:216-219), `radiance_calc` (`socrates_calc.F90:201`), `set_n_cloud_parameter` (`socrates_set_cld.F90:88`).
- `yomhook` and `parkind1` are used only by the uncalled `compress_spectrum.F90:17-18`.

## 3. Control flow

### 3.0 Driver (`idealized_moist_phys`): selection and ordering

Switches live in `idealized_moist_phys_nml`: `two_stream_gray=.true.` (default), `do_rrtm_radiation=.false.` and `do_socrates_radiation=.false.` (IMP:127-129).

Init-time guards (IMP:402-410):
- Grey + RRTM is FATAL.
- Grey + any cloud scheme is FATAL.
- RRTM + any cloud scheme is FATAL.
- **There is no guard against grey + SOCRATES** (see Gotchas).

Init (`idealized_moist_phys_init`, IMP:344):
```
mixed_layer_init(... t_surf, ..., albedo, ...)          IMP:671   sets albedo (and t_surf IC); gp_surface => albedo=0 IMP:674
two_stream_gray_rad_init(is,ie,js,je,nlev,axes,Time,lonb,latb,dt_real)   IMP:825   [if two_stream_gray]
#ifndef RRTM_NO_COMPILE  [if do_rrtm_radiation]
  rrtmg_lw_ini(cp_air); rrtmg_sw_ini(cp_air)            IMP:836-837
  rrtm_radiation_init(axes,Time,id*jd,kd,lonb,latb,Time_step_in)  IMP:838
#else  FATAL if do_rrtm_radiation                       IMP:827-830
#ifndef SOC_NO_COMPILE   [if do_socrates_radiation]
  socrates_init(is,ie,js,je,nlev,axes,Time,rad_lat,lonb,latb,Time_step_in,do_cloud_simple,do_cloud_spookie)  IMP:850
#else  FATAL if do_socrates_radiation                   IMP:844-847
```

Per step (`idealized_moist_phys`). The ordering is load-bearing:
```
delta_t = dt_real (first step) or 2*dt_real (leapfrog)  IMP:903-907
cf_rad=0, reff_rad=0, qcl_rad=1e-8, cca_rad=0           IMP:1073-1076
cloud_simple(...)  or  cloud_spookie(...)  -> cf_rad, reff_rad[um], qcl_rad   IMP:1078-1110
[grey]  two_stream_gray_rad_down(is,js,Time,rad_lat,rad_lon,p_half(:,:,:,current),
          tg(:,:,:,previous), net_surf_sw_down, surf_lw_down, albedo, q(previous))   IMP:1115-1124
surface_flux(... t_surf ...) -> flux_t, flux_q, flux_r=sigma*Ts^4, drdt_surf, dhdt_surf...   IMP:1139
[grey]  two_stream_gray_rad_up(is,js,Time,rad_lat,p_half(current),t_surf,tg(previous),dt_tg,albedo)  IMP:1241-1248
[RRTM]  tg_interp=tg(previous); interp_temp(z_full,z_half,tg_interp,Time)            IMP:1257-1258
        run_rrtmg(is,js,Time,rad_lat,rad_lon,p_full(current),p_half(current),albedo,
                  q(previous),tg_interp,t_surf,dt_tg,coszen,net_surf_sw_down,surf_lw_down)  IMP:1259-1261
[do_local_heating] hs_forcing_mod::local_heating -> dt_tg += tdt_local_heating       IMP:1266-1271
[SOC]   if clouds: reff_rad = 1e-6*reff_rad (um -> m)                                 IMP:1280-1284
        run_socrates(Time, Time+Time_step, rad_lat, rad_lon, tg(previous), q(previous), t_surf,
                     p_full, p_half, z_full, z_half (current), albedo, dt_tg,
                     net_surf_sw_down, surf_lw_down, delta_t, do_cloud_simple, do_cloud_spookie,
                     cf_rad, reff_rad, qcl_rad)                                       IMP:1286-1293
[gp_surface] gp_surface_flux(dt_tg, ...)                                              IMP:1299
... vertical diffusion down ...
mixed_layer(Time, Time+Time_step, ..., t_surf, flux_t, flux_q, flux_r, dt_real,
            net_surf_sw_down, surf_lw_down, ..., drdt_surf, ..., albedo)              IMP:1401-1419
```
Consequences:
- All schemes use **`tg(:,:,:,previous)`** and **`q(previous)`** with pressures and heights at **`current`**.
- Radiative fluxes are computed **before** `mixed_layer` in the same step, so the step-n fluxes force the step-n `t_surf` update.
- `t_surf` seen by radiation is the start-of-step (old) value.
- **The grey `_down`/`_up` split has no numerical effect in this driver.** `t_surf` is `intent(in)` to `surface_flux` (`src/coupler/surface_flux.F90:366-369`), and only `mixed_layer` (IMP:1401) changes it, which happens after `_up`. `_up` therefore sees the same old `t_surf` as `_down`. The split mirrors the FMS down/up interface, but no code here exploits it.
- `albedo` is `intent(out)` of `mixed_layer` (`mixed_layer.F90:602`) and is recomputed there by `albedo_calc` at `Time_next` (`:624`). Radiation therefore uses the albedo from the previous step's `mixed_layer` call, or the init value.
- `mixed_layer` builds its own upward LW from `flux_r`=σTs⁴ (`surface_flux.F90:692`) and linearises it with `drdt_surf`. The only radiative inputs it takes from radiation are `net_surf_sw_down` and `surf_lw_down` (`mixed_layer.F90:676`: `corrected_flux = -net_surf_sw_down - surf_lw_down + ... + alpha_lw`).

Finalise (IMP:1515 and IMP:1531):
- `two_stream_gray_rad_end` and `run_socrates_end` are called.
- `rrtm_radiation_end` is **never called**.

### 3.1 Grey two-stream (`two_stream_gray_rad_mod`)

Init `two_stream_gray_rad_init` (TS:189):
- Reads `two_stream_gray_rad_nml` (TS:203-210) and calls `astronomy_init` (TS:222).
- If `dt_rad_avg<=0`, sets `dt_rad_avg=dt_real` (TS:224).
- If `do_read_co2`, calls `interpolator_init(co2_interp, co2_file.nc, ZERO out-of-bounds)` (TS:226-228).
- Maps `rad_scheme` to `lw_scheme` (TS:231-248) and sets `sw_scheme = lw_scheme` (TS:250), so SW and LW are always the same family. Valid values: 'GEEN', 'FRIERSON' (default), 'BYRNE', 'SCHNEIDER', 'SCHNEIDER_TITAN' (case-insensitive).
- Precomputes scattering constants for SCHNEIDER (TS:253-258) and SCHNEIDER_TITAN (TS:260-277).
- Initialises the Huygens interpolator if requested (TS:282-286), allocates arrays, and registers diagnostics (TS:345-457).

`two_stream_gray_rad_down` (TS:459) works independently of `t_surf`.
1. **TOA insolation** (TS:486-564).
   - If `do_seasonal`, it runs the astronomy chain (§3.4) and sets `insolation = solar_constant*coszen*rrsun` (TS:543).
   - Else, if SCHNEIDER: `insolation = solar_constant/π*cos(lat)` (TS:558-559).
   - Else (default): `insolation = 0.25*S0*(1 + del_sol*P2(lat) + del_sw*sin(lat))` with `P2=(1-3sin²φ)/4`. This is a perpetual-equinox annual mean (TS:560-564).
2. **SW downward flux** (TS:566-634). `sw_down(:,:,1)=insolation` at TOA, k=1..n+1 on half levels.
   - GEEN: band-integrated absorption by water vapour and CO2 per layer, `dτ = (0.0596 + 0.0029 ln(co2/360) + sw_wv·q)·Δp/p_s` (TS:567-584).
   - FRIERSON, BYRNE: `τ_sw = atm_abs(1 - sw_diff·sin²φ)(p/pstd_mks)^solar_exponent` (TS:587-600).
   - SCHNEIDER: `τ = sw_tau_0_gp(p/p0)^sw_tau_exponent_gp` with an albedo/asymmetry rescaling `(1-gp_albedo)exp(-Ga_asym·τ)` (TS:602-614).
   - SCHNEIDER_TITAN: two-stream scattering solution using `albedo_inf`, `albedo_mod` and `Ga` (TS:616-628).
3. **LW**. Source `b = σT⁴` (TS:640). If `do_read_co2`, `carbon_conc = maxval(co2 file)` (TS:642-645). The file is treated as a spatially uniform scalar.
   - GEEN: two bands. The non-window band has `dτ = (ir_tau_co2 + 0.2023 ln(co2/360) + ir_tau_wv1·ln(ir_tau_wv2·q+1))Δp/pstd_mks_earth`. The window (fraction `window` of B) has `dτ = (ir_tau_co2_win + 0.0954 ln(co2/360) + ir_tau_wv_win1·q + ir_tau_wv_win2·q²)Δp/pstd_mks_earth`. Both are integrated downward (TS:649-676).
   - BYRNE: `dτ = (bog_a·bog_mu + 0.17 ln(co2/360) + bog_b·q)Δp/pstd_mks_earth` (TS:678-695).
   - FRIERSON, SCHNEIDER_TITAN: prescribed `τ = odp·τ0(φ)·[linear_tau·p/p0 + (1-linear_tau)(p/p0)^wv_exponent]`, with `τ0 = ir_tau_eq + (ir_tau_pole - ir_tau_eq)sin²φ` (TS:697-717). This is the **only** variant that uses `odp`, `ir_tau_eq/pole`, `linear_tau` and `wv_exponent`.
   - SCHNEIDER: `τ = lw_tau_0_gp(p/p0)^lw_tau_exponent_gp` (TS:719-735).
   - Downward recursion: `F↓(k+1) = F↓(k)·T_k + B_k(1-T_k)`, with `F↓(1)=0`.
4. Outputs (TS:744-746):
   - `surf_lw_down = lw_down(n+1)`.
   - `net_surf_sw_down = sw_down(n+1)*(1-albedo)`.
   - SCHNEIDER only: `b_surf_gp = surf_lw_down + net_surf_sw_down` (TS:750). This is the surface emission for a zero-heat-capacity surface.

`two_stream_gray_rad_up` (TS:782) needs `t_surf`.
1. `b_surf = σ t_surf⁴` (TS:799). Upward LW recursion from the surface (TS:801-830). GEEN splits the surface emission by `window`; SCHNEIDER starts from `b_surf_gp` instead of `t_surf`.
2. SW upward:
   - TITAN: analytic (TS:835-839).
   - Otherwise `sw_up = albedo·sw_down(n+1)` at every level (TS:841-844). The reflected beam is not absorbed on the way up.
3. Net fluxes are positive upward: `rad_flux = lw_flux + sw_flux`. If TITAN and `overwrite_net_sw_flux_with_huygens_data`, `sw_flux(k) = -huygens_sw_profile_values(k)·sw_down(1)` (TS:850-871). Note the namelist array; the interpolator is initialised but not used.
4. `tdt_rad = diabatic_acce·Δrad_flux·g/(cp_air·Δp)` and `tdt += tdt_rad` (TS:877-885). `olr = lw_up(1)` (TS:887).

The grey scheme has no radiation sub-stepping: it runs every atmospheric step.

### 3.2 RRTMG (`rrtm_radiation`)

Init:
- `rrtmg_lw_ini`/`rrtmg_sw_ini(cp_air)` load the k-distribution tables and do the g-point reduction (`rrtmg_sw_init.f90:28-88`, `rrtmg_lw_init.f90:28-82`).
- `rrtm_radiation_init` (RR:229):
  - Reads the namelist (RR:267-273) and registers diagnostics (RR:283-338).
  - If `do_read_radiation .and. do_read_sw_flux .and. do_read_lw_flux`, it forces the ozone, h2o, co2 and precip-albedo reads off (RR:354-367).
  - Sets `ncols_rrt = ncols/lonstep` (RR:373).
  - `dt_rad<=0` → `dt_rad = dt_atmos`. FATAL if `dt_rad` is not a multiple of `dt_atmos`; WARNING if `dt_rad` does not divide the day (RR:376-401). Sets `dt_last = -dt_rad`, so the first step computes (RR:382), and `dt_rad_avg` defaults to `dt_rad` (RR:405).
  - Allocates gas arrays with `co2 = co2ppmv·1e-6`, `emis = 1`, and cloud/aerosol arrays set to 0 (RR:412-436).
  - `interpolator_init` for radiation, sw_flux, lw_flux (CONSTANT out-of-bounds) and ozone, h2o, co2 (ZERO) (RR:442-462).
  - Calls `astronomy_init` (RR:490).

`run_rrtmg` (RR:547), called every step:
1. **Alarm** (RR:636-653). If `t - dt_last < dt_rad`, it adds the stored `tdt_rad` and returns the stored `sw_flux`/`lw_flux` when `store_intermediate_rad=.true.` (default); otherwise it adds 0 and returns zero fluxes. In both cases it writes diagnostics and returns.
2. **Effective time** `Time_loc` (RR:656-662). `solday>0` gives a perpetual day; `slowdown_rad≠1` scales total seconds.
3. **Zenith angle** (RR:668-706).
   - If `frierson_solar_rad`, `coszen = 0.25(1 + del_sol·P2 + del_sw·sinφ)`.
   - Otherwise, the astronomy chain (§3.4), with `dt_rad_avg` averaging when `do_rad_time_avg` (default true).
4. If all three of `do_read_radiation`, `do_read_sw_flux` and `do_read_lw_flux` are set, `tdt` and both surface fluxes come from files (RR:710-731) and the routine returns.
5. **Gas inputs.** All are volume mixing ratios (vmr) for RRTMG.
   - Ozone: from file (`Time_loc`, RR:743-744) or `scm_ozone`; mass mixing ratio (mmr) → vmr if `input_o3_file_is_mmr` (RR:762-767). The default is o3 = 0 (RR:426), so **no ozone unless `do_read_ozone`**.
   - CO2: from file at `Time` (×1e-6) or `co2ppmv·1e-6` (RR:770-777).
   - `q`: optional zonal mean (RR:793-799), file (RR:803-805), or `do_fixed_water` override (RR:808-816). Then `q/(1-q)·M_air/M_h2o` → vmr if `convert_sphum_to_vmr` (RR:819-825).
6. **Reshape to RRTM columns** (RR:832-847). Columns are `(lon/lonstep)×lat`; levels are flipped so k=1 is the surface; pressures are converted to hPa. A top `phalf<=0` is replaced by `pfull_top/2`.
   - `tfull = t` (= `tg(previous)`); `thalf = t_half` from `interp_temp` (RR:502-544): linear in z for interior half levels, extrapolated at top and bottom.
   - `tsrf = t_surf`; `albedo_rr` = albedo (used for all four direct/diffuse × UV/NIR slots); `cosz_rr = coszen`.
7. Clamps: `h2o >= h2o_lower_limit`; `T` limited to `[temp_lower_limit, temp_upper_limit]` (default 100–370 K) (RR:855-860).
8. `rrtmg_sw(... solrad as adjes, dyofyr, solr_cnst ...)` (RR:867-895), then `rrtmg_lw(...)` (RR:912-940).
   - `icld=0`; all cloud and aerosol optical inputs are zero (RR:105).
   - `include_secondary_gases` passes CH4, N2O, O2 (SW and LW) and CFC11/12/22, CCl4 (LW) as uniform vmr from namelist values; otherwise they are zeros.
   - Heating rates are returned in K/day and converted with `daypersec=1/86400` (RR:907, RR:942).
9. Map back to the GCM grid with linear longitude interpolation when `lonstep>1`, or a zonal mean if `do_zm_rad` (RR:945-968). Then `tdt += tdt_rrtm`; store `tdt_rad` (RR:970-972).
10. Surface fluxes (RR:975-1011):
    - `flux_sw = swdflx(sfc) - swuflx(sfc)`, the **net** downward SW.
    - `flux_lw = dflx(sfc)`, the **downward** LW.
    - Optional file overrides; values are stored for the off-steps.
11. OLR and TOA net SW, if requested (RR:1017-1044). Then diagnostics (RR:1050-1055).

### 3.3 SOCRATES (`socrates_interface_mod`)

Init `socrates_init` (SI:99):
- Reads `socrates_rad_nml` (SI:121-133) and calls `astronomy_init` (SI:139).
- Sets up `dt_rad`/`dt_last`/`dt_rad_avg` exactly as RRTM (SI:143-168). FATAL if `tidally_locked` and `frierson_solar_rad` are both set (SI:170-173). Spectral files are mandatory (SI:176-186); unset hires files default to the normal files (SI:188-202).
- `do_clouds = do_cloud_simple .or. do_cloud_spookie` (SI:203-206).
- `read_spectrum` ×4 (SI:216-219) and `read_control` ×4 (SI:222-225). Sets `isolir=1` for SW and `2` for LW (SI:228-231).
- Diagnostic axes are spectral band centres (SI:247-249); diagnostics are registered (SI:252-408).
- Ozone/CO2 `interpolator_init` (SI:410-416).
- Chunk divisibility check (SI:424) and allocation of the `*_store` arrays when `store_intermediate_rad` (SI:442-584).

`run_socrates` (SI:916), called every step:
1. **Alarm** (SI:972-1225). This mirrors RRTM: on off-steps it re-adds stored `tdt_soc_sw_store`/`tdt_soc_lw_store` to `temp_tend` and returns the stored surface fluxes (SI:975-980, SI:1119), or zeros if `store_intermediate_rad=.false.`.
2. `Time_loc`: perpetual if `solday>0` (SI:1229-1233).
3. **Zenith angle** (SI:1237-1280):
   - `tidally_locked`: `coszen = max(0, cosφ·cosλ)` and `rrsun=1`. The substellar point is fixed at λ=0.
   - `frierson_solar_rad`: the annual-mean formula, with `rrsun=1`.
   - Otherwise the astronomy chain (§3.4).
4. **Absorbers.** All are mass mixing ratios (mmr) for SOCRATES.
   - Ozone defaults to 0. It comes from file at `Time_diag` or `scm_ozone`; vmr → mmr if `.not.input_o3_file_is_mmr` (SI:1283-1311).
   - CO2: `co2_ppmv` converted ppmv → mmr unless `input_co2_mmr`, or read from file and converted (SI:1314-1330).
   - Water: `q/(1-q)` inside `socrates_interface` if `account_for_effect_of_water` (SI:717-721).
   - Other gases: uniform `*_mix_ratio` namelist values, filled by `set_atm` for every absorber present in the spectral file (`set_atm.F90:90-198`). Whether each is active is decided by `inc_*` → `control%l_<gas>` (`read_control.F90:53-61`, `:70-82`).
5. **Clouds** (SI:1333-1342). If either cloud scheme is on: `cld_frac = cf_rad`, `reff = reff_rad` [m], `mmr_cl = qcl/(1-qcl)`. Otherwise all are 0.
6. **LW pass**: `socrates_interface(..., soc_lw_mode=.true., ...)` (SI:1368-1378). Then `surf_lw_down = flux_lw_down(n+1)`, `olr = flux_lw_up(1)`, and `temp_tend += heating_lw` (SI:1381-1391).
   - The temperature copy is advanced by `heating_lw·delta_t` (SI:1380) **before** the SW pass.
7. **SW pass** (SI:1395-1418). `net_surf_sw_down = sw_down(n+1) - sw_up(n+1)`, `toa_sw`, ..., `temp_tend += heating_sw`.
8. Store for off-steps (SI:1421+) and send diagnostics.

`socrates_interface` (SI:592) prepares one pass:
- Reshapes to `n_profile = nlon·nlat` columns.
- `input_solar_irrad = stellar_constant·rrsun` (SI:739).
- Half-level T: `interp_temp` in z (SI:1651, the same algorithm as RRTM) or the pressure option (SI:746-766).
- `d_mass = Δp/g`, `density = p/(R_d T)`, `heat_capacity = d_mass·cp_air` (SI:770-774).
- Picks `control_lw`/`control_sw` (or the hires variants) and calls `read_control` (SI:783-809).
- Loops over `chunk_size` column chunks calling `socrates_calc` (SI:812-886).

`socrates_calc` (`socrates_calc.F90:25`):
- Calls `set_control` (requests clear-sky band fluxes, `set_control.F90:24-32`), `set_dimen`, `set_atm`, and `set_bound`.
  - `set_bound` SW: grey albedo applied to direct and diffuse in all bands. Night columns get `solar_irrad=0` and `zen_0 = 1/cosz` (`set_bound.F90:66-79`, `:115-128`).
  - `set_bound` LW: `t_ground = t_surf` and diffuse reflectivity `1 - emissivity` (`set_bound.F90:81-96`).
- Calls `socrates_set_cld::set_cld` with `liq_frac=cld_frac`, `ice_frac=0`, `liq_mmr`, `liq_dim=reff` (`socrates_calc.F90:190-197`), then `set_aer` (aerosol off), then external `radiance_calc` (`:201`).
- Heating rate = flux divergence / layer heat capacity [K/s] (`:204-209`). `spectral_olr = flux_up_clear_band(TOA)` (`:223`).

`read_control` method choices:
- SW: PIFM80 two-stream, full scattering, Rayleigh on (`read_control.F90:47-65`).
- LW: Elsasser, `ip_no_scatter_ext`, IR source quadrature (`:66-86`).
- Both: k-equivalent-scaling gas overlap, with SES2 overlap per band if the spectral file requests it (`:100`, `:196-205`).
- Clouds when `do_clouds`: `ip_cloud_ice_water`, max-random overlap, homogeneous, solver `mix_direct_hogan` (`:103-141`). Liquid uses drop parametrisation type 5; ice type 11 (`:62-65`).
- Aerosol off (`:181-183`). Tiles off when `l_planet_grey_surface` (always true, `socrates_config_mod.f90:15`).

### 3.4 Shared solar geometry (`astronomy_mod`)

`astronomy_init` (AST:247) is idempotent (AST:288). It:
- Reads `astronomy_nml` (AST:166) and validates `ecc ∈ [0,0.99]`, `obliq ∈ [-90,90]`, `per ∈ [0,360]` (AST:325-333).
- Sets the reference equinox date (calendar runs only, AST:340).
- Sets `period` from `length_of_year()` if 0 (AST:346-352).
- Builds `orb_angle(0:num_angles)` by RK4 integration of Kepler's second law, `dθ/dt ∝ sqrt(1-e²)/r²(θ)`, over one orbit (`orbit`, AST:3158-3201).

Every scheme computes the inputs to `diurnal_solar` itself (TS:486-541, RR:676-705, SI:1248-1275):
```
get_time(Time_loc, seconds, days); year_in_s = length_of_year(); day_in_s = length_of_day()
total = seconds + 86400*days                   # FMS "days" are always 86400 s
frac_of_day  = total/day_in_s                  # (grey: seconds/day_in_s when day_in_s==86400, TS:493-499)
frac_of_year = solday-based if perpetual else total/year_in_s
gmt           = |mod(frac_of_day,1)|*2π
time_since_ae = modulo(frac_of_year - equinox_day, 1)*2π
diurnal_solar(lat, lon, gmt, time_since_ae, coszen, fracsun, rrsun [, dt=dt_rad_avg/day_in_s*2π])
```
`diurnal_solar_2d` (AST:1126):
- `ang = angle(time_since_ae)` interpolates `orb_angle` (AST:3417-3478). This is the true longitude measured from the NH autumnal equinox.
- `dec = asin(-sin(obliq)·sin(ang))` (AST:3498-3535).
- `rrsun`:
  - Default `use_old_r_inv_squared=.true.`: `r_inv_squared(ang) = [(1+e·cos(ang-per))/(1-e²)]²` (AST:3227-3284), or exactly 1 if e=0.
  - Otherwise `r_inv_squared_alt` (AST:3286-3359), which also returns `true_anom`.
- Hour angle `t = gmt + lon - π` (AST:1217-1219). Half-day length `h = acos(-tanφ·tanδ)` (AST:3595-3653).
- Without `dt`: `cosz = sinφ sinδ + cosφ cosδ cos t` where `|t|<h`, else 0, and `fracday ∈ {0,1}` (AST:1398-1415).
- With `dt`: `cosz` is the **time mean over [t, t+dt]**, with night counted as zero, and `fracday` is the lit fraction of the interval (AST:1236-1394). Hence `S0·cosz·rrsun` is the interval-mean insolation, independent of time step.
- Final `cosz = max(0, cosz)` unless `allow_negative_cosz` (AST:1420-1422).

Day and year length for non-Earth planets:
- `length_of_day()` returns `SECONDS_PER_SOL` **only under `calendar='no_calendar'`**; otherwise 86400 (`src/shared/time_manager/time_manager.F90:2865-2875`).
- `SECONDS_PER_SOL = |2π/(orbital_rate - omega)|` (the solar day), or `86400·Ω_E/Ω` if `earthday_multiple` (`src/shared/constants/constants.F90:330-337`).
- `omega` is from `constants_nml` (`omega` or `rotation_period`). `length_of_year()` under no_calendar is `orbital_period` (`time_manager.F90:2919-2926`).
- So a planet with a different day or year is configured with `constants_nml` (`rotation_period`, `orbital_period`) plus `main_nml calendar='no_calendar'`. The orbital shape comes from `astronomy_nml` (`ecc`, `obliq`, `per`).
- `diurnal_exoplanet` (AST:3806) computes `gmt` and `time_since_ae` directly from `orbital_rate - omega`. It is used only by `hs_forcing` (`hs_forcing.F90:571,578`).
- The `update_orbit` routine named in some notes lives in **`hs_forcing.F90:826-853`, not astronomy**. It serves the Held-Suarez `top_down` forcing and has its own `equinox_day` with the opposite declination sign: 0.25 there is equivalent to 0.75 in the radiation schemes (`hs_forcing.F90:108`). Commit a89b5c8 kept the `equinox_day==0` path bit-identical (`:838-850`).

### 3.5 Input files via `interpolator_mod`

Pattern used by all three schemes:
- At init: `interpolator_init(type, trim(name)//'.nc', lonb, latb, data_out_of_bounds=(/ZERO/))`. The file is read from `INPUT/` (`interpolator.F90:363`).
- Each radiation step: `interpolator(type, Time, p_half, field3d, varname)` (`interpolator_3D`, `:1924`). It interpolates horizontally, in time (monthly or higher, or year-independent climatology), and vertically onto model `p_half`. The default vertical method is `INTERP_WEIGHTED_P` (mass-weighted, `:1013-1019`).
- 2-D surface fluxes (RRTM `sw_flux`/`lw_flux` files) use `interpolator_2D` (`:2305`).
- File times: grey CO2 uses `Time`; RRTM ozone, h2o and fluxes use `Time_loc`, but CO2 uses `Time`; SOCRATES ozone and CO2 use `Time_diag = Time+Time_step`.

## 4. Data flow: key arrays

| Array (owner) | Shape | Units | Written by | Read by |
|---|---|---|---|---|
| `tg(:,:,:,previous)`, `grid_tracers(...,previous,nsphum)` (dynamics) | lon,lat,lev | K, kg/kg | spectral dynamics | all schemes |
| `p_half(:,:,:,current)`, `p_full`, `z_half`, `z_full` | lon,lat,lev(+1) | Pa, m | dynamics | all (z only for RRTM/SOC `interp_temp`) |
| `rad_lat`, `rad_lon` (IMP:490-491) | lon,lat | rad | IMP init | all |
| `t_surf` (IMP:500) | lon,lat | K | `mixed_layer` (intent inout) | grey `_up`, RRTM `tsrf`, SOC `t_ground` |
| `albedo` (IMP:580) | lon,lat | 1 | `mixed_layer_init`/`mixed_layer`→`albedo_calc`; 0 for gp_surface | grey (`net_surf_sw_down`, `sw_up`), RRTM (all 4 albedos), SOC (`rho_alb`) |
| `net_surf_sw_down` (IMP:554) | lon,lat | W m⁻², +down, **net** | grey `_down` TS:746; RRTM `flux_sw` RR:978; SOC SI:1405 | `mixed_layer` (IMP:1410) |
| `surf_lw_down` (IMP:555) | lon,lat | W m⁻², **downward** | grey TS:744; RRTM RR:979; SOC SI:1381 | `mixed_layer` (IMP:1411) |
| `flux_r`, `drdt_surf` (IMP:511,524) | lon,lat | W m⁻², W m⁻² K⁻¹ | `surface_flux` (σTs⁴, 4σTs³) | `mixed_layer` (upward LW, implicit) |
| `dt_tg` | lon,lat,lev | K s⁻¹ | accumulated: grey `_up` TS:884, RRTM RR:970/651, SOC SI:1391,1418/1119 | rest of physics, dynamics |
| `coszen` (IMP:581) | lon,lat | 1 | `run_rrtmg` (intent out, set only on radiation steps) | nothing else in IMP |
| `cf_rad`, `reff_rad`, `qcl_rad` (IMP:895) | lon,lat,lev | 1, µm→m, kg/kg grid mean | `cloud_simple`/`cloud_spookie` | SOCRATES only |
| `cca_rad` | lon,lat,lev | 1 | `cloud_spookie` | **nobody** (not passed to SOCRATES) |
| TS `lw_down/lw_up/sw_down/sw_up` (module) | lon,lat,lev+1 | W m⁻² | `_down`/`_up` | `_up` (persist between the two calls) |
| TS `b`, `lw_dtrans`, `insolation`, `sw_tau`, `b_surf_gp` (module) | | | `_down` | `_up` (module state carries data across the surface-flux call) |
| RR `tdt_rad`, `sw_flux`, `lw_flux` (`rrtm_vars`) | lon,lat(,lev) | K s⁻¹, W m⁻² | radiation steps | off-steps (RR:646-648) |
| RR `t_half` (`rrtm_vars`) | lon,lat,lev+1 | K | `interp_temp` | `run_rrtmg` |
| SI `tdt_soc_{sw,lw}_store`, `net_surf_sw_down_store`, `surf_lw_down_store`, ... | | | radiation steps (SI:1421+) | off-steps (SI:975-1110) |
| `insolation`/`input_solar_irrad` | lon,lat / n_profile | W m⁻² | TS:543; SI:739 (`stellar_constant·rrsun`) | SW computation |

## 5. Behaviour-changing namelist switches

Full lists with defaults are in [../generated/namelists.md](../generated/namelists.md).

`idealized_moist_phys_nml`:
- `two_stream_gray` (T): enables the grey scheme.
- `do_rrtm_radiation` (F): enables RRTMG.
- `do_socrates_radiation` (F): enables SOCRATES.
- `do_cloud_simple`/`do_cloud_spookie`: cloud inputs, SOCRATES only.
- `mixed_layer_bc`/`gp_surface`: where `t_surf` and `albedo` come from.

`two_stream_gray_rad_nml` (TS:153):
- `rad_scheme` ('frierson'): selects both the SW and LW family.
- `do_seasonal` (F): if T, uses astronomy for insolation; otherwise the annual-mean `del_sol`/`del_sw` formula.
- `solar_constant` (1360).
- `del_sol` (1.4) and `del_sw` (0): latitudinal shape of the annual-mean insolation, and its hemispheric asymmetry.
- `atm_abs` (0), `sw_diff` (0), `solar_exponent` (4): SW optical depth (FRIERSON, BYRNE, TITAN).
- `ir_tau_eq` (6), `ir_tau_pole` (1.5), `linear_tau` (0.1), `wv_exponent` (4), `odp` (1): LW optical depth (FRIERSON, TITAN only).
- `ir_tau_co2*`, `ir_tau_wv*`, `window`, `carbon_conc` (360): GEEN.
- `bog_a`, `bog_b`, `bog_mu`, `carbon_conc`: BYRNE.
- `do_read_co2`, `co2_file`, `co2_variable_name`: time-varying `carbon_conc` (GEEN and BYRNE only use it).
- `solday` (-10; `>=0` means perpetual), `equinox_day` (0.75), `use_time_average_coszen` (F), `dt_rad_avg` (-1 → dt).
- `diabatic_acce` (1): scales the radiative heating (all schemes, despite the comment saying Schneider-Liu).
- `titan_*`, `overwrite_net_sw_flux_with_huygens_data`, `huygens_sw_profile_values(61)`: TITAN.
- Not in the namelist (hard-coded): `single_albedo`, `back_scatter`, `lw_tau_0_gp`, `sw_tau_0_gp`, `*_exponent_gp` (TS:107-112).

`rrtm_radiation_nml` (RR:205):
- `dt_rad` (0 → dt), `store_intermediate_rad` (T), `do_rad_time_avg` (T), `dt_rad_avg` (-1 → dt_rad).
- `co2ppmv` (300), `do_read_co2`, `do_read_ozone`, `ozone_file`, `input_o3_file_is_mmr` (T), `do_scm_ozone`/`scm_ozone`.
- `include_secondary_gases` (F) and `ch4_val`, `n2o_val`, `o2_val`, `cfc*_val`, `ccl4_val` (all 0).
- `convert_sphum_to_vmr` (T), `do_read_h2o`, `do_fixed_water`/`fixed_water*`, `h2o_lower_limit` (2e-7), `temp_lower_limit`/`temp_upper_limit` (100/370).
- `solr_cnst` (1368.22), `solrad` (1.0; flux scale factor), `use_dyofyr` (F), `solday` (0; `>0` means perpetual), `equinox_day` (0.75), `slowdown_rad` (1).
- `frierson_solar_rad` (F), `del_sol` (0.95), `del_sw` (0).
- `lonstep` (1), `do_zm_tracers`, `do_zm_rad`.
- `do_read_radiation`, `do_read_sw_flux`, `do_read_lw_flux`: replace computed fields with file data.
- `do_precip_albedo` and friends: dead code (see Gotchas).

`socrates_rad_nml` (`socrates_config_mod.f90:121`):
- `lw_spectral_filename`/`sw_spectral_filename` (required), `*_hires_*`, `socrates_hires_mode` (F).
- `stellar_constant` (1368.22), `tidally_locked` (F), `frierson_solar_rad`/`del_sol` (1.4)/`del_sw`.
- `solday` (0), `equinox_day` (0.75), `do_rad_time_avg` (T), `dt_rad`, `dt_rad_avg`, `store_intermediate_rad` (T), `chunk_size` (16).
- `co2_ppmv` (300), `input_co2_mmr` (F), `do_read_co2`/`co2_file_name`/`co2_field_name`.
- `do_read_ozone`/`ozone_file_name`/`ozone_field_name`, `input_o3_file_is_mmr` (T), `do_scm_ozone`.
- `account_for_effect_of_water`/`account_for_effect_of_ozone` (T): zero the respective absorber if F.
- `inc_<gas>` toggles gas absorption: h2o, co2, o3 default T; others F. The `*_mix_ratio` values (Earth-like defaults for N2O, CH4, O2, CFCs) only matter when the matching `inc_` is T and the gas is in the spectral file.
- `input_planet_emissivity` (1), `use_pressure_interp_for_half_levels` (F; buggy).

`astronomy_nml` (AST:166):
- `ecc` (0), `obliq` (23.439°), `per` (102.932°; longitude of perihelion measured from the NH autumnal equinox), `num_angles` (3600).
- `use_old_r_inv_squared` (T) and `use_mean_anom_in_rrsun_calc` (T).
- `period` and `year_ae`/`month_ae`/`day_ae`/`hour_ae`/`minute_ae`/`second_ae`: **no effect on any of the three schemes** (see Gotchas).

## 6. CPP-conditional behaviour

- `RRTM_NO_COMPILE`: removes the `use rrtmg_*`/`rrtm_radiation`/`rrtm_vars` statements (IMP:67-77), the init (IMP:827-841) and the step (IMP:1250-1264). Setting `do_rrtm_radiation=.true.` in such a build is FATAL at init and in the step. It is set by the dry, grey, socrates and socrates_column builds.
- `SOC_NO_COMPILE`: removes `use socrates_interface_mod, soc_constants_mod` (IMP:79-84), the init (IMP:844-852), the step (IMP:1273-1295) and the end (IMP:1528-1532). It is set by the column, dry, grey and isca builds.
- Resulting scheme availability:

  | Build | Grey | RRTM | SOCRATES |
  |---|---|---|---|
  | grey, dry | yes | no | no |
  | isca, column | yes | yes | no |
  | socrates, socrates_column | yes | no | yes |

  No build compiles both RRTM and SOCRATES. Both `rrtm_radiation` and `socrates_interface_mod` are default-PUBLIC and both export `interp_temp`, so the driver reference at IMP:1258 would be ambiguous if both were compiled.
- `COLUMN_MODEL`: in RR, `get_grid_domain` comes from `spec_mpp_mod` vs `transforms_mod` (which re-exports the same routine), and `area_weighted_global_mean` from `column_grid_mod` vs `transforms_mod` (RR:246-250, RR:565-569).
- `INTERNAL_FILE_NML` (a base flag): SOCRATES and astronomy read namelists from `input_nml_file` (SI:121-133, AST:300-312). The non-internal SOCRATES path calls `file_exist` without importing it.
- The isca and column builds compile the **nomcica** RRTMG drivers (`rrtmg_{lw,sw}_rad.nomcica.f90`); `rrtmg_*_rad.f90` (McICA) is in the tree but unused.

## 7. Extension points

- **Add a grey absorber or variant.**
  1. Add a parameter `B_NEW` (TS:91-92) and a string in the `rad_scheme` mapping (TS:231-248).
  2. Allocate scheme-specific arrays (TS:320-339).
  3. Add `case(B_NEW)` blocks to the SW select (TS:566), the LW-down select (TS:648), the LW-up select (TS:801) and, if non-default, the SW-up select (TS:834). Deallocate in `_end` (TS:946).
  4. Absorber amounts can use `q` (specific humidity, the `_down` argument) and `carbon_conc`. Any new namelist knobs go in TS:153.
  5. Note that `_up` reuses `lw_dtrans` and `b` from `_down`, so the layer transmissivity must be computed in `_down`.
- **Add a gas to RRTM.** RRTMG already accepts H2O, O3, CO2, CH4, N2O, O2, CFC11/12/22 and CCl4. Values for the minor gases are uniform namelist values (RR:867-940).
  - For a spatially varying field, follow the CO2 pattern: an `interpolate_type` in `rrtm_vars` (RR:38-43), `interpolator_init` in init (RR:462), `interpolator` and reshape-with-flip in `run_rrtmg` (RR:770-777, RR:841).
  - Replace the corresponding `*_val*ones` argument.
  - Inputs must be vmr on RRTM levels (k=1 at the surface).
- **Add a gas to SOCRATES.** Add a `*_mix_ratio` and an `inc_*` to `socrates_config_mod.f90` and its namelist, then map it in `read_control.F90:46-87` (`control%l_<gas>`) and `set_atm.F90:90-198` (`case(ip_<gas>)`). The spectral file must contain the absorber. For 3-D fields, mimic `co2_in` through `run_socrates` → `socrates_interface` → `socrates_calc` → `set_atm`.
- **Change the solar constant.** Use `solar_constant` (grey), `solr_cnst` (RRTM) or `stellar_constant` (SOCRATES). `constants_mod::solar_const` is not used by any of them.
- **Change the orbit.**
  - `astronomy_nml` `ecc`/`obliq`/`per`, or call `set_orbital_parameters` (AST:654), which re-runs `orbit`, AST:712.
  - Equinox phase: each scheme's `equinox_day`.
  - Year and day length: `constants_nml orbital_period`/`rotation_period` plus `calendar='no_calendar'`.
  - Tidal locking: use SOCRATES `tidally_locked`.
  - The grey recipe in the TS header comment (TS:57: set `2π/orbital_period = omega`) makes `orbital_rate - omega = 0`, so `seconds_per_sol = 2π/0` (`constants.F90:336`). This is only safe for grey with `use_time_average_coszen=.false.` and floating-point traps off. With time averaging, `dt_rad_radians` becomes 0 and `diurnal_solar` evaluates 0/0. RRTM/SOCRATES init also take `int(length_of_day())` (RR:394-395, SI:159-160).
- **New insolation pattern.** Every scheme computes `coszen` (and `rrsun`) just before its SW call: TS:486-564, RR:668-706, SI:1237-1280. Insert a branch there; `frierson_solar_rad` and `tidally_locked` are worked examples.
- **Feed clouds to RRTM.** This is currently FATAL (IMP:409). It would require setting `icld>0` and passing `cf_rad`/`reff_rad`/`qcl_rad` into the zero cloud slots of `rrtmg_sw`/`rrtmg_lw` (RR:875-878, RR:889-892, RR:922-923, RR:935-936). The commented argument tail at IMP:1261-1262 shows the intended start.

## 8. Gotchas

1. **Grey + SOCRATES is not guarded.** `two_stream_gray` defaults to `.true.` and IMP:402-410 does not check it against `do_socrates_radiation`. Grey + clouds is already FATAL (IMP:406), so this only affects **clear-sky** SOCRATES runs. Such a run that forgets `two_stream_gray=.false.` adds **both** heating rates into `dt_tg`. The surface fluxes are first set by grey and then overwritten by SOCRATES.
2. **RRTM ignores the orbital distance.** The `rrsun` from `diurnal_solar` (RR:701/704) is discarded. `rrtmg_sw` receives `solrad` (namelist, default 1) as `adjes`, a multiplicative flux factor, not a distance in AU as the comment at RR:189 says (`rrtmg_sw_rad.nomcica.f90:955-973`). Eccentricity therefore changes only the timing of the seasons in RRTM runs, not the insolation amplitude.
3. **`use_dyofyr=.true.` passes an uninitialised `dyofyr`.** RR:740 assigns it only in the `.not.use_dyofyr` branch. If `use_dyofyr` is honoured, RRTMG's `earth_sun(dyofyr)` assumes a 365-day Earth year.
4. **`astronomy_nml` `period`, `year_ae`/`month_ae`/`day_ae`/... do nothing for radiation.** These are used only by the calendar `diurnal_solar_cal_*`/`orbital_time` paths (AST:1683-1754, AST:3745). The schemes pass explicit `gmt`/`time_since_ae`, built from `length_of_year()`, `length_of_day()` and their own `equinox_day`.
5. **`solday` conventions differ.** Grey treats `solday>=0` as perpetual and defaults to -10 (TS:84, TS:501). RRTM and SOCRATES treat `solday>0` as perpetual and default to 0 (RR:190, RR:656; SI:1229). `solday=0` therefore means "perpetual day 0" in grey and "seasonal" in the others.
6. **Uninitialised `true_anomaly` with default settings.** With `use_old_r_inv_squared=.true.`, `diurnal_solar_2d` never assigns `true_anom` (AST:1197-1206). The `true_anomaly` and `mars_solar_long` diagnostics in grey (TS:545, TS:553) and SOCRATES (SI:1277-1279) are then garbage.
7. **Kepler may be applied twice.** `orb_angle` from `orbit()` already integrates Kepler's law, so `ang - per` is the true anomaly. The default `r_inv_squared` is therefore consistent. `use_mean_anom_in_rrsun_calc=.false.` treats `ang - per` as a mean anomaly and solves Kepler again (AST:3343-3347), contrary to the namelist comment that `.FALSE.` "seems more correct". This is our reading of the code and has not been tested numerically.
8. **Non-Earth day length requires `no_calendar`.** Under a real calendar `length_of_day()=86400` (`time_manager.F90:2865-2875`), whatever `rotation_period` is. Grey's non-86400 branch (TS:504-528, commit ea8e155) is then never taken. Grey keeps a separate Earth-day branch for bit-reproducibility; RRTM and SOCRATES always use the total-seconds form.
9. **`frierson_solar_rad` in RRTM/SOCRATES sets `coszen` to the annual-mean factor.** `coszen` becomes about 0.1–0.35 (RR:668-672, SI:1242-1245). This gives the right TOA flux, but the SW slant path `1/coszen` (`set_bound.F90:119`) is about 3–10 airmasses, which enhances absorption and Rayleigh scattering. The grey annual-mean mode has no such path effect.
10. **SOCRATES SW sees LW-updated temperature.** `tg_tmp_soc += heating_lw·delta_t` (SI:1380), with `delta_t = 2·dt` under leapfrog (IMP:903-907). The SW pass therefore uses `T + 2Δt·Q_LW`.
11. **SOCRATES chunking.** The check at SI:424 uses `size(latb,1)-1` (= nlon, because `latb` is 2-D), so it tests nlon² instead of nlon·nlat. `n_chunk_loop = (si*sj)/chunk_size` truncates (SI:812). An indivisible per-PE column count can pass the check and leave trailing columns uncomputed.
12. **`use_pressure_interp_for_half_levels=.true.` is broken.** It loops `DO i = nlat, nlat` with `nlat` uninitialised and indexes `input_t(:,0)`/`input_t(:,n_layer+1)` out of bounds (SI:746-766).
13. **SOCRATES hires spectral OLR shape.** SI:910 reshapes with `n_soc_bands_lw` even when `socrates_hires_mode` uses the hires band count (SI:436-440).
14. **SOCRATES cloud handling.** All cloud is treated as liquid: `ice_frac=0`, and `liq_dim = reff_rad`, which `cloud_simple` blends from liquid and ice radii (`socrates_calc.F90:190-197`, `cloud_simple.F90:158`). `cca_rad` from `cloud_spookie` is never passed. `soc_spectral_olr` is the **clear-sky** band OLR (`socrates_calc.F90:223`). `soc_tot_cloud_cover` is sent only on radiation steps.
15. **Off-steps with `store_intermediate_rad=.false.`** (RRTM RR:644-648, SOCRATES SI:1085-1117). Heating and both surface fluxes are **zero** on non-radiation steps, so `mixed_layer` receives no radiation. Only use this setting with `dt_rad=dt`.
16. **RRTM `do_precip_albedo` is dead.** Nothing increments `rrtm_precip`/`num_precip`, so the branch at RR:780 is never taken.
17. **RRTM `do_fixed_water` units.** `fixed_water_lat` (degrees) is compared with `lat` in radians (RR:811), so the latitude limit is effectively always satisfied. `fixed_water_pres` is in Pa despite the "hPa" comment (RR:154, RR:812).
18. **RRTM init operator precedence.** `.not.a .or. .not.b .and. .not.c` (RR:412) parses as `(.not.a) .or. (.not.b .and. .not.c)`. With `do_read_radiation` and only one of the flux reads set, the gas arrays are not allocated although RRTMG still runs.
19. **Other RRTM quirks.**
    - The CO2 file is sampled at `Time`, while ozone and h2o use `Time_loc` (RR:772 vs RR:744). Perpetual or slowdown settings are therefore not applied to CO2.
    - `slowdown_rad` builds integer total seconds (RR:659), which can overflow after about 68 model years.
    - The heating-rate conversion uses a fixed 86400 s/day (RR:103). Only the per-day unit is consistent here, because RRTMG's `heatfac = grav·secdy/(cpdair·100)` also uses `secdy = 86400` (`rrtmg_lw_init.f90:248,279`).
    - `rrtm_radiation_end` is never called.
    - The `co2` diagnostic is labelled 'mmr' but holds vmr (RR:319-322).
20. **Grey diagnostics.**
    - `coszen` is never set when `do_seasonal=.false.`, yet `id_coszen` is still sent (TS:768-770).
    - `fracsun` is registered (TS:409) but never sent.
    - `tau_lw`/`tau_sw` are only filled for the prescribed-τ variants; GEEN and BYRNE leave them uninitialised.
    - `huygens_sw_profile_values(61)` limits that option to at most 60 levels.
    - Grey `swdn_sfc` is the **net absorbed** SW, despite its name.
21. **Diagnostic sign and meaning differ between schemes.**
    - Grey `flux_lw`/`flux_sw`/`flux_rad` are net and positive upward on half levels.
    - RRTM `flux_lw` is **downward** surface LW and `flux_sw` is net downward surface SW.
    - SOCRATES `soc_surf_flux_lw` is net **upward** surface LW, and `soc_flux_lw`/`soc_flux_sw` are net positive upward.
22. **Ozone defaults to zero** in RRTM and SOCRATES unless it is read from a file. Grey CO2 from file is collapsed to a single global scalar by `maxval` (TS:644).
23. **RRTMG uses hard-coded Earth gravity and air molar mass.**
    - `grav = 9.8066` is hard-coded (`rrtmg_lw_init.f90:228`, `rrtmg_sw_init.f90:188`). It enters both the heating factor (`:279`/`:239`) and the absorber column amounts `coldry` (`rrtmg_lw_rad.nomcica.f90:783-784`, `rrtmg_sw_rad.nomcica.f90:1014-1015`).
    - `amd = 28.966` g/mol is also hard-coded (`rrtmg_lw_rad.nomcica.f90:702`).
    - Only `cp_air` is passed in from the model (IMP:836-837). For non-Earth `constants_nml grav`/`rdgas`, RRTM column amounts and heating rates are therefore inconsistent with the model.
    - `run_rrtmg`'s sphum→vmr conversion uses the model's `gas_constant/rdgas` (RR:820), which can disagree with RRTMG's internal `amd`.
    - SOCRATES and grey use the model's `grav` and `cp_air` (SI:771-773, TS:878-881).
24. **Temperature input differs between schemes.** RRTM receives `tg_interp` (a copy of `tg(previous)`). Its half-level T comes from `interp_temp`, which writes the module array `t_half` and leaves `tg_interp` unchanged. SOCRATES does the same per column internally.
25. **No sub-stepping in grey.** Grey is computed every step. `dt_rad_avg` and `use_time_average_coszen` only widen the coszen averaging window.

## 9. Graph discrepancies

> **Status (extractor updated after this section was written):** These items remain as described. The McICA and nomcica duplicates are a build-membership issue (use `--build`). Procedure `description` fields are heuristic (see `../SCHEMA.md`). The items below record what the doc author originally observed.

Each item compares `graph.json`/`query.py` output with the source.

**Disagreements (minor):**
- `rrtm_radiation::rrtm_radiation_end` (RR:1151): its graph `description` field is the unrelated comment "Full-level temperatures" from `write_diag_rrtm`. The routine itself is real and has no callers, which the graph correctly shows.
- The graph contains duplicate definitions of `rrtmg_sw_rad::rrtmg_sw`, McICA (`rrtmg_sw_rad.f90:80`) and nomcica (`rrtmg_sw_rad.nomcica.f90:78`), and likewise of `rrtmg_lw`. Only the **nomcica** files are in the isca and column `path_names`. Build-filtered queries (`callees run_rrtmg --build isca`) resolve correctly; build-agnostic lookups (`callers rrtmg_sw`) list both.

**Ambiguities and notes (graph is consistent with the code):**
- `compress_spectrum_mod` is `use`d by SI:607, but `compress_spectrum` has no callers. Its `yomhook`/`parkind1` imports therefore look like interface dependencies but are never executed.
- `set_cld_mod::set_cld` (`set_cld.F90:12`) is compiled but unused. The routine called at `socrates_calc.F90:190` is `socrates_set_cld::set_cld` (`socrates_set_cld.F90:15`), which the graph resolves correctly. Name-only lookups of `set_cld` are ambiguous.
- `get_grid_domain` in `rrtm_radiation_init` always resolves to `spec_mpp_mod::get_grid_domain`. This is correct, because `transforms_mod` re-exports it (`src/atmos_spectral/tools/transforms.F90:37,182`).
- The graph cannot show the run-time possibility of grey and SOCRATES both being active (Gotcha 1). Statically, both calls in `callees idealized_moist_phys --build socrates` are correct.
