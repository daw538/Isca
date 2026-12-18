# Spectral dynamical core (atmos_spectral: model / tools / init)

Hand-written companion to the auto-generated module pages. All line references are `src/...:<line>` and were read from the source. "SD" below means `src/atmos_spectral/model/spectral_dynamics.F90`.

## 1. Purpose & scope

Isca's 3-D primitive-equation dynamical core is the GFDL/FMS "spectral" core. It integrates **spectral vorticity, divergence, temperature and ln(surface pressure)** on a Gaussian grid with spherical-harmonic transforms. Tracers can be **spectral or grid-point** (finite-volume). The scheme is a **leapfrog** step with a semi-implicit gravity-wave correction, implicit ∇^(2n) hyperdiffusion and a Robert(-Asselin-Williams) filter. The vertical coordinate is a σ/hybrid coordinate with Simmons & Burridge differencing.

**Scope:**
- `src/atmos_spectral/model/*.F90`: the time step, implicit solver, damping, leapfrog, pressure/geopotential, FV advection, hole filling and global integrals.
- `src/atmos_spectral/tools/*.F90`: transforms and the MPI decomposition.
- `src/atmos_spectral/init/*.F90`: vertical coordinate, initial conditions and topography.

**Not covered:**
- The physics drivers that call this core: `src/atmos_spectral/driver/solo/atmosphere.F90` and `idealized_moist_phys.F90`. Only their interface with the core is described here.
- `vert_advection_mod` (`src/atmos_shared/vert_advection/vert_advection.F90`).
- The barotropic and shallow-water cores. They reuse `leapfrog`, `spectral_damping`, `fv_advection` and `tools/` (see `../generated/builds.md`), so any edit to those files also changes the `barotropic` and `shallow` builds.

## 2. Files & modules

| File | Module (link = auto-generated API page) | Role |
|---|---|---|
| model/spectral_dynamics.F90 | [`spectral_dynamics_mod`](../generated/modules/spectral_dynamics_mod.md) | Owns all prognostic arrays. Reads `spectral_dynamics_nml`, runs the time step, applies corrections, writes restarts, sends `dynamics` diagnostics, and provides accessors (`get_pk_bk`, `get_surf_geopotential`, …). |
| model/implicit.F90 | [`implicit_mod`](../generated/modules/implicit_mod.md) | Semi-implicit correction of the div/T/ln_ps tendencies about an isothermal reference state. |
| model/leapfrog.F90 | [`leapfrog_mod`](../generated/modules/leapfrog_mod.md) | Leapfrog step plus Robert/RAW filter, either one-shot (`leapfrog`) or split (`leapfrog_2level_A/B`). |
| model/press_and_geopot.F90 | [`press_and_geopot_mod`](../generated/modules/press_and_geopot_mod.md) | Builds p_half, p_full and ln p from pk/bk/ps (S&B or `mcm` differencing). Hydrostatic geopotential. |
| model/spectral_damping.F90 | [`spectral_damping_mod`](../generated/modules/spectral_damping_mod.md) | Implicit ∇^(2n) hyperdiffusion and top-level sponges. |
| model/fv_advection.F90 | [`fv_advection_mod`](../generated/modules/fv_advection_mod.md) | Horizontal van Leer FV advection for `grid` tracers. Has its own `advection_domain`. |
| model/water_borrowing.F90 | [`water_borrowing_mod`](../generated/modules/water_borrowing_mod.md) | Negative-value hole filling for **spectral** tracers. |
| model/global_integral.F90 | [`global_integral_mod`](../generated/modules/global_integral_mod.md) | `mass_weighted_global_integral` = area mean of ∫field dp/g. |
| model/every_step_diagnostics.F90 | [`every_step_diagnostics_mod`](../generated/modules/every_step_diagnostics_mod.md) | `dynamics_every` diag module (`*_every`, `2dt_*` 2Δt-wave amplitudes). |
| model/tracer_type.F90 | [`tracer_type_mod`](../generated/modules/tracer_type_mod.md) | `tracer_type`: name, numerical_representation, advect_horiz, advect_vert, hole_filling, robert_coeff (`:33-36`). |
| model/matrix_invert.F90 | [`matrix_invert_mod`](../generated/modules/matrix_invert_mod.md) | `invert(matrix, det)`, used for the implicit wave matrices. |
| tools/transforms.F90 | [`transforms_mod`](../generated/modules/transforms_mod.md) | Public facade: grid↔spectral transforms, vor/div↔u/v, advection, global mean. Re-exports `spherical`, `spherical_fourier`, `grid_fourier` and `spec_mpp`. |
| tools/spherical.F90 | [`spherical_mod`](../generated/modules/spherical_mod.md) | Spectral-space operators: ∇², gradients, eigenvalues, truncation masks. |
| tools/spherical_fourier.F90 | [`spherical_fourier_mod`](../generated/modules/spherical_fourier_mod.md) | Legendre transforms and Gaussian latitudes (sin/cos/weights). |
| tools/grid_fourier.F90 | [`grid_fourier_mod`](../generated/modules/grid_fourier_mod.md) | FFT in longitude (`fft_mod`). |
| tools/gauss_and_legendre.F90 | [`gauss_and_legendre_mod`](../generated/modules/gauss_and_legendre_mod.md) | Gaussian nodes/weights and associated Legendre functions. |
| tools/spec_mpp.F90 | [`spec_mpp_mod`](../generated/modules/spec_mpp_mod.md) | Defines `grid_domain`, `spectral_domain` and `global_spectral_domain`. |
| init/vert_coordinate.F90 | [`vert_coordinate_mod`](../generated/modules/vert_coordinate_mod.md) | `compute_vert_coord`: pk/bk for each `vert_coord_option`. Owns `vert_coordinate_nml`. |
| init/spectral_init_cond.F90 | [`spectral_init_cond_mod`](../generated/modules/spectral_init_cond_mod.md) | Cold start for `quiescent`/`input`: vertical coordinate, topography, fields. Owns `spectral_init_cond_nml`. |
| init/spectral_initialize_fields.F90 | [`spectral_initialize_fields_mod`](../generated/modules/spectral_initialize_fields_mod.md) | Isothermal resting state with a tiny vorticity perturbation. |
| init/ic_from_external_file.F90 | [`ic_from_external_file_mod`](../generated/modules/ic_from_external_file_mod.md) | Reads u, v, T, ps and tracers from a netCDF file (`ic_from_external_file_nml`). |
| init/jablonowski_2006.F90, polvani_2004.F90, polvani_2007.F90 | [`jablonowski_2006_mod`](../generated/modules/jablonowski_2006_mod.md), [`polvani_2004_mod`](../generated/modules/polvani_2004_mod.md), [`polvani_2007_mod`](../generated/modules/polvani_2007_mod.md) | Analytic benchmark initial conditions, each with its own namelist. |
| init/topog_regularization.F90 | [`topog_regularization_mod`](../generated/modules/topog_regularization_mod.md) | Lindberg & Broccoli (1996) regularisation of spectral topography over ocean. |

## 3. Control flow

### 3.1 Init (`atmosphere_init` → `spectral_dynamics_init`, SD:233)

```
atmosphere_init                         driver/solo/atmosphere.F90:120
└ spectral_dynamics_init                SD:233   [#ifndef COLUMN_MODEL, atmosphere.F90:157]
  ├ read spectral_dynamics_nml          SD:255-266
  ├ damping_*_vor/div = -1 → inherit damping_order/coeff   SD:276-279
  ├ check_dynamics_nml                  SD:281 → 669  (lon_max>=3*num_fourier+1, 2*lat_max>=3(5)*(num_spherical-1)+1, ...)
  ├ map vert_advect_uv / vert_advect_t strings → scheme ints  SD:283-305
  ├ transforms_init                     SD:312 → tools/transforms.F90:219
  │  ├ spec_mpp_init                    transforms.F90:298 → spec_mpp.F90:48   (domains)
  │  ├ spherical_fourier_init           transforms.F90:303 → spherical_init (wave numbers, eigenvalues, triangle_mask)
  │  └ grid_fourier_init                transforms.F90:308 (FFT)
  ├ get_grid_domain / get_spec_domain   SD:315-316   (is:ie,js:je / ms:me,ns:ne)
  ├ allocate_fields                     SD:318 → 639
  ├ per-tracer field_table query → tracer_attributes   SD:320-372
  ├ find humidity tracer nhum ('sphum' or 'mix_rat')    SD:375-393
  ├ tracer_vert_advect_scheme(ntr)      SD:397-412
  ├ read_restart_or_do_coldstart        SD:414 → 498
  │  ├ if INPUT/spectral_dynamics.res.nc: read both time levels + pk,bk,surf_geopotential  SD:512-578
  │  └ else cold start                  SD:583-634
  │     ├ grid_tracers = initial_sphum (sphum) or 0     SD:583-590
  │     ├ 'quiescent'|'input' → spectral_init_cond      SD:596 → init/spectral_init_cond.F90:80
  │     │   ├ compute_vert_coord        spectral_init_cond.F90:120
  │     │   ├ get_topography            :122 → 162
  │     │   ├ press_and_geopot_init     :123
  │     │   └ spectral_initialize_fields :126  |  ic_from_external_file :129
  │     ├ 'polvani_2004'  → polvani_2004       SD:602
  │     ├ 'polvani_2007'  → polvani_2007 + get_polvani_2007_tracers  SD:606-609
  │     ├ 'jablonowski_2006' → jablonowski_2006 SD:611
  │     ├ copy level 1 → level 2            SD:619-627
  │     └ grid_tracers → spec_tracers (all tracers)  SD:629-632
  ├ press_and_geopot_init               SD:416  (no-op if an IC routine already called it)
  ├ spectral_diagnostics_init           SD:418 → 1590
  ├ every_step_diagnostics_init         SD:420
  ├ coriolis = 2Ω sinφ                  SD:446-448
  ├ fv_advection_init                   SD:454
  ├ dpk, dbk                            SD:461-465
  ├ spectral_damping_init               SD:467
  ├ if use_implicit: implicit_init(T_ref=300 K, ps_ref=reference_sea_level_press)  SD:471-486 → implicit.F90:79 → build_matrix :171
  └ dt_real = Time_step in seconds      SD:490-491
atmosphere_init then: get_surf_geopotential (atmosphere.F90:194), get_initial_fields (:226, cold start only)
```

### 3.2 One time step (`atmosphere` → `spectral_dynamics`, SD:783)

The driver zeroes `dt_ug, dt_vg, dt_tg, dt_psg, dt_tracers` (atmosphere.F90:286-290). It then calls physics, `idealized_moist_phys` or `hs_forcing` (`:300-312`). Physics fills the tendencies from **previous**-level grid fields. The driver then calls `spectral_dynamics` (`:325`).

```
spectral_dynamics                         SD:783
└ step_loop do step_number=1,num_steps    SD:835
  ├ delta_t = dt/num_steps (first step, previous==current) else 2dt/num_steps   SD:837-841
  ├ future = 3 - current                  SD:843
  ├ copy physics tendencies → *_tmp       SD:848-852   (caller's dt_* are never modified)
  ├ initialize_corrections                SD:854 → 1342   (targets for mass/energy/water fixers)
  ├ pressure_variables(psg(current))      SD:856   (fills caller's p_half/p_full, intent(out))
  ├ compute_pressure_gradient             SD:858 → 1228   (∇ps = ps∇ln ps, via spectral gradient)
  ├ virtual_t (if use_virtual_temperature & moist)  SD:860-864
  ├ four_in_one                           SD:866 → 1041
  │    adds −R T_v ∇ln p to dt_u,dt_v; adds energy-conversion κT ω/p to dt_T;
  │    accumulates −∫∇·(v dp) into dt_psg; produces wg (half-level mass flux) and wg_full (ω)
  ├ compute_geopotential(tg(current))     SD:869-874   (virtual T computed inside if enabled)
  ├ dt_ln_ps = trans_grid_to_spherical(dt_psg/psg)   SD:876-877
  ├ vert_advection of u, v (ADVECTIVE_FORM, w=wg, dz=dp)  SD:881-886
  ├ vert_advection of T                   SD:888-891
  ├ horizontal_advection(ts(current)) → dt_tg; transform → dt_ts   SD:893-894
  ├ dt_u += (ζ+f)v ; dt_v −= (ζ+f)u       SD:896-901
  ├ vor_div_from_uv_grid(dt_u,dt_v) → dt_vors, dt_divs   SD:903
  ├ dt_divs −= ∇²(Φ + KE)                 SD:905-907
  ├ implicit_correction (if use_implicit) SD:909 → implicit.F90:241
  ├ compute_spectral_damping_vor/div/(T)  SD:911-913 (acts on the PREVIOUS level)
  ├ leapfrog_2level_A (last substep) or leapfrog (earlier substeps) on ln_ps, vors, divs, ts   SD:922-933
  ├ transform future: divg, vorg, ug/vg, tg, psg=exp(ln_psg)   SD:936-941
  ├ valid_range_t check → FATAL (or graceful_shutdown handshake)  SD:943-1007
  ├ update_tracers                        SD:1010 → 1119
  ├ compute_corrections(p_full)           SD:1014 → 1249   (mass → energy → water)
  ├ previous=current; current=future      SD:1016-1017
  └ every_step_diagnostics                SD:1022
├ copy current → *_final (the caller's future slot)   SD:1027-1031
└ complete_robert_filter                  SD:1034 → 1492   (leapfrog_2level_B on all fields/tracers)
back in atmosphere: compute_pressures_and_heights(future) :331-338, spectral_diagnostics :344, pointer swap :348-349
```

### 3.3 End

```
atmosphere_end → spectral_dynamics_end    atmosphere.F90:390 → SD:1529
  write RESTART/spectral_dynamics.res(.nc): previous,current,pk,bk, both levels of vors/divs/ts/ln_ps (real+imag),
        ug,vg,tg,psg, every grid tracer, spectral tracers (_real/_imag), vorg, divg, surf_geopotential   SD:1538-1567
  implicit_end, spectral_damping_end, fv_advection_end, every_step_diagnostics_end (writes 2dt_*),
  spectral_diagnostics_end, press_and_geopot_end, transforms_end   SD:1577-1583
```

## 4. Data flow

Shapes: grid `(is:ie, js:je, …)`; spectral `(ms:me, ns:ne, …)` complex. The spectral index n is **not** total wavenumber: L = m·fourier_inc + n (`spherical.F90:181-183`). Level k=1 is the model top and k=num_levels is next to the surface. Half levels run 1..num_levels+1. `TL` is the time-level index (2 levels; `previous`, `current` and `future` are integer pointers into it).

| Array (SD module scope unless noted) | Shape | Rep. | Units / meaning | Written by | Read by |
|---|---|---|---|---|---|
| `vors`, `divs` | ms:me,ns:ne,nlev,TL | spec | ζ, δ (s⁻¹) | leapfrog SD:922-933; corrections; restart | uv_grid_from_vor_div SD:938; implicit; damping |
| `ts` | same | spec | T (K) | leapfrog; energy fix SD:1277 | horizontal_advection SD:893; implicit |
| `ln_ps` | ms:me,ns:ne,TL | spec | ln ps (ps in Pa) | leapfrog; mass fix SD:1267 | compute_pressure_gradient SD:858 |
| `spec_tracers` | ms:me,ns:ne,nlev,TL,ntr | spec | tracer (spectral tracers only) | update_tracers SD:1151-1157 | update_tracers |
| `ug`,`vg`,`tg` | is:ie,js:je,nlev,TL | grid | m s⁻¹, K | transforms of the future level, SD:938-939 | four_in_one, vert_advection, corrections, `*_final` |
| `psg` | is:ie,js:je,TL | grid | ps (Pa) | exp(ln_psg) SD:941; mass fix SD:1265 | pressure_variables SD:856 |
| `grid_tracers` | is:ie,js:je,nlev,TL,ntr | grid | tracer (kg/kg for sphum) | update_tracers; water fix | physics via `grid_tracers_final` SD:1031 |
| `vorg`,`divg` | is:ie,js:je,nlev | grid | ζ, δ at the latest level | SD:936-937 | four_in_one (divg), Coriolis term SD:898 |
| `surf_geopotential` | is:ie,js:je | grid | Φ_s (m² s⁻²) | get_topography / IC routine / restart | compute_geopotential; `get_surf_geopotential` |
| `pk`,`bk` (`dpk`,`dbk`) | nlev+1 | – | p_half = pk + bk·ps (pk in Pa) | compute_vert_coord / restart SD:537 | press_and_geopot, four_in_one, implicit, `get_pk_bk` |
| `wg` (local) | is:ie,js:je,nlev+1 | grid | downward mass flux at half levels (Pa s⁻¹), 0 at top and bottom | four_in_one SD:1085,1101,1106-1112 | vert_advection (u,v,T,tracers) |
| `wg_full` (arg out) | is:ie,js:je,nlev | grid | ω = dp/dt at full levels (Pa s⁻¹) | four_in_one SD:1083,1099 | atmosphere → physics; diag `omega` |
| `dt_ug,dt_vg,dt_tg,dt_psg,dt_tracers` (args) | grid | grid | physics tendencies (unit/s) | physics (`atmosphere.F90:300-312`) | copied to `*_tmp` SD:848-852 |
| `dt_vors,dt_divs,dt_ts,dt_ln_ps` (local) | spec | spec | total tendencies | SD:877-913 | implicit, damping, leapfrog |
| `p_half,p_full` (args out) | grid | grid | Pa, at the **current** level | pressure_variables SD:856 | update_tracers (dp), water fix mask |
| `dx_psg,dy_psg` (local) | is:ie,js:je | grid | ∂ps/(a cosφ ∂λ), ∂ps/(a ∂φ) (Pa m⁻¹) | compute_pressure_gradient | four_in_one |
| `part_filt_*` (local) | spec/grid | – | x_prev − 2x_curr, saved for the second filter half | leapfrog_2level_A / SD:1199 | complete_robert_filter |

Spectral normalisation: the code treats coefficient (0,0) as √2 × the global mean (SD:1267, SD:1277). Only the PE that owns `ms==0 .and. ns==0` applies these corrections.

### 4.1 Vertical coordinate (`compute_vert_coord`, `init/vert_coordinate.F90:89-157`)

Half-level pressure is p_half(k) = pk(k) + bk(k)·ps (`press_and_geopot.F90:127-129`), with N = num_levels:
- `even_sigma`: pk = 0 and bk(k) = (k−1)/N (`vert_coordinate.F90:237-241`).
- `uneven_sigma`: pk = 0. With ζ = 1−(k−1)/N, z = surf_res·ζ + (1−surf_res)·ζ^exponent and bk = exp(−z·scale_heights), with bk(N+1) = 1 and bk(1) = 0 (`:263-270`).
- `hybrid` (`:141-147`):
  - Builds the uneven profile s(k) **without** a zero top.
  - Blends it with f = transition(s) = sin²(π/2·(s−p_press)/(p_sigma−p_press)), clipped to 0 and 1 (`:161-183`).
  - Result: bk = s·f and pk = reference_sea_level_press·s·(1−f). Levels are pure pressure where s ≤ p_press and pure σ where s ≥ p_sigma.
  - Requires p_sigma > p_press (`:124-131`).
- `mcm`: a fixed 14-level σ table (`:296-310`).
- `v197`: a fixed 18-level σ table (`:276-294`).
- `input`: pk and bk are read verbatim from `&vert_coordinate_nml` (pk in Pa, at most 100 levels, level-count checks at `:210-221`).
- After the cold start, `check_vert_coord` makes it FATAL for p_half to decrease downward (`spectral_init_cond.F90:140-159`).
- Full levels: with S&B differencing, ln p_full(k) = ln p_half(k+1) − [1 − p_half(k)·Δln p/Δp]. With pk(1) = bk(1) = 0 the top level uses ln p_half(2) − 1 (`press_and_geopot.F90:167-194`). With `mcm` differencing, p_full is the mean of the half levels (`:196-201`).

### 4.2 Initial conditions and topography (cold start only)

- `quiescent` (`spectral_initialize_fields.F90:87-121`):
  - T = `initial_temperature` (264 K default, `spectral_init_cond.F90:68`).
  - ps = p_ref·exp(−Φ_s/(R_d·T)).
  - u = v = 0 plus ζ = 1e-7 in spectral modes (m, n) = (1,2), (1,3), (5,2), (5,3) on the lowest 3 levels.
  - All fields are round-tripped through the transforms.
- `input` (`ic_from_external_file.F90:101-154`):
  - Reads `u`, `v`, `t` and `ps` from `INPUT/init_cond.nc`. Their shape must be (lon_max, lat_max, num_levels) (`:114-119`).
  - **Every** field_table tracer must also be present in the file (FATAL otherwise, `:131-138`).
  - u and v are converted to ζ/δ and back, so divergent and rotational parts are truncated.
- `jablonowski_2006`: honours `vert_coord_option` and builds an analytic, balanced Φ_s (`jablonowski_2006.F90:134,186`).
- `polvani_2004`: forces `even_sigma` and Φ_s = 0 (`polvani_2004.F90:134-136`) and requires `num_levels = 20` (FATAL otherwise, `polvani_2004.F90:143-144`).
- `polvani_2007`: builds its own log-σ levels from `sigma_top` (`polvani_2007.F90:175-180`) and sets Φ_s = 0. Its tracers are filled by `get_polvani_2007_tracers` (SD:609).
- `topography_option` (`spectral_init_cond_nml`; used only by `quiescent` and `input`, `spectral_init_cond.F90:181-306`):
  - `flat`: Φ_s = 0.
  - `input`: `zsurf` (m) and `land_mask` read from `INPUT/<topog_file_name>`.
  - `interpolated`: high-resolution data averaged onto the grid boxes via `topography_mod::get_topog_mean`.
  - `gaussian`: `gaussian_topog_init` (`gaussian_topog_nml`).
  - For `input` and `interpolated`, Φ_s is either plainly truncated (`ocean_topog_smoothing = 0`) or regularised. Regularisation (`topog_regularization.F90:75-153`) searches for a penalty λ until the fraction of spectral roughness removed over ocean matches `ocean_topog_smoothing`, following Lindberg & Broccoli (1996).

## 5. Namelists (behaviour-changing switches)

The full list with defaults is in `../generated/namelists.md` (`&spectral_dynamics_nml` is declared at SD:210).

| Switch (default) | Effect |
|---|---|
| `num_fourier, num_spherical, lon_max, lat_max, num_levels, fourier_inc, triang_trunc` (42, 43, 128, 64, 18, 1, T) | Resolution. Triangular truncation keeps L ≤ num_spherical−1 (`spherical.F90:184`). Rhomboidal truncation zeroes only n=num_spherical (`:637`). Must match the restart file (SD:515-533). |
| `use_implicit` (T), `alpha_implicit` (0.5) | Semi-implicit gravity waves. ξ = α·Δt (`implicit.F90:262`). The reference state is fixed at T=300 K and ps=`reference_sea_level_press` (SD:476-477). |
| `damping_option` ('resolution_dependent') | `resolution_dependent`: coefficient × (L(L+1)/L_max(L_max+1))^order, so `damping_coeff` is the e-folding rate at the truncation limit (`spectral_damping.F90:127`). `resolution_independent`: coefficient × eigen^order (`:150`). `exponential_cutoff`: active only above `cutoff_wn` (`:138-147`). |
| `damping_order` (2 = ∇⁴), `damping_coeff` (1.157e-4 s⁻¹ = 1/(0.1 day)) | Hyperdiffusion applied to T and spectral tracers. The vor/div versions default to these (SD:276-279). |
| `damping_order_vor/div`, `damping_coeff_vor/div` (−1 → inherit) | Separate hyperdiffusion for vorticity and divergence. |
| `eddy_sponge_coeff`, `zmu_sponge_coeff`, `zmv_sponge_coeff` (0) | ∇² sponge on **level 1 only**: eddy (m≠0) components of ζ and δ, and zonal-mean (m=0) ζ (zmu) and δ (zmv) (`spectral_damping.F90:231-243, 276-288`). |
| `robert_coeff` (0.04), `raw_filter_coeff` (1.0) | Robert-Asselin ν. RAW α: 1 means pure Robert, 0.5 means the Williams filter (the source comment calls it "unstable", SD:203). Tracers can override ν via the field_table `robert_filter` (SD:343-355). |
| `do_mass_correction` (T) | Rescales global-mean ps(future) to the global mean of ps(previous) (SD:1262-1268). |
| `do_energy_correction` (T) | Adds a uniform ΔT so that ∫(KE + c_p T) matches the previous level plus physics (SD:1271-1278). Requires mass correction (SD:426). |
| `do_water_correction` (T), `water_correction_limit` (0 Pa) | Rescales humidity to conserve ∫q dp. Only levels with p_full ≥ limit are rescaled (SD:1288-1316). Default T is **FATAL in a dry model** (SD:1283). Requires mass correction. |
| `vert_advect_uv`, `vert_advect_t` ('second_centered') | One of SECOND_CENTERED, FOURTH_CENTERED, VAN_LEER_LINEAR, FINITE_VOLUME_PARABOLIC (SD:283-305). Upwind/FV choices read the **previous** level (SD:882,889). |
| `vert_difference_option` ('simmons_and_burridge') | `mcm` switches to the older full-level pressure (mean of half levels) and pressure-gradient forms (SD:1087-1102; `press_and_geopot.F90:196-211`; `implicit.F90:404,447`). |
| `vert_coord_option` ('even_sigma'), `scale_heights, surf_res, exponent, p_press, p_sigma` | See §4.1 and `vert_coordinate.F90:135-154`. Values: `even_sigma`, `uneven_sigma`, `hybrid`, `mcm` (14 levels only), `v197` (18 levels only), and `input` (`&vert_coordinate_nml pk,bk`, up to 100 levels, pk in Pa). |
| `use_virtual_temperature` (F) | Uses T_v in the pressure-gradient/ω terms (SD:860) and in the geopotential (`press_and_geopot.F90:340`). |
| `initial_state_option` ('quiescent') | `quiescent`, `input`, `polvani_2004`, `polvani_2007`, `jablonowski_2006` (SD:595-617). Ignored on restart. |
| `initial_sphum` (0), `reference_sea_level_press` (101325) | Cold-start sphum. Reference ps for the IC, the implicit scheme and `hybrid` pk. |
| `ocean_topog_smoothing` (0.93) | With topography `input`/`interpolated`: 0 means plain spectral truncation; otherwise the target fraction for `regularize` (`spectral_init_cond.F90:230-249, 267-296`). |
| `make_symmetric` (F) | Zeroes m>0 in the triangle mask, giving a zonally symmetric model (`spherical.F90:185`). |
| `num_steps` (1) | Number of dynamics substeps per physics step (SD:835-841). |
| `do_spec_tracer_filter` (F) | Grid tracers additionally get spectral hyperdiffusion on their total tendency (Titan) (SD:1161-1183). |
| `valid_range_t` (100,500 K), `graceful_shutdown` (F) | Out-of-range T is FATAL. Graceful mode adds an every-step all-PE handshake and calls `diag_manager_end` before aborting (SD:979-1007). |
| `print_interval`, `json_logging` | Interval for global-integral printouts (SD:1874; formats at SD:1941-1946). |

Related namelists:
- `spectral_init_cond_nml` (`spectral_init_cond.F90:74`): `initial_temperature`=264 and `topography_option` (`flat` | `input` | `interpolated` | `gaussian`). `input` also needs `topog_file_name`, `topog_field_name` and `land_field_name`.
- `ic_from_external_file_nml`: file `INPUT/init_cond.nc` with variables `u`, `v`, `t`, `ps`.
- `transforms_nml`: `check_fourier_imag`.
- Benchmark initial-condition namelists: `jablonowski_2006_nml`, `polvani_2004_nml`, `polvani_2007_nml`.

**Per-tracer field_table methods** (SD:320-372; tracer_type fields):
- `numerical_representation`: `spectral` (default) or `grid`. This is the only switch that selects the advection path.
- `advect_vert`: any of the four vertical-advection schemes.
- `hole_filling`: `on`/`off`. It is honoured only for spectral tracers.
- `robert_filter`: `off`, or `on` with optional `robert_coeff=`.
- Isca's shipped field_tables use sphum = grid, finite_volume_parabolic, hole_filling off (e.g. `src/extra/model/isca/field_table`).

## 6. CPP-conditional behaviour

- `INTERNAL_FILE_NML` (always defined by compile.sh) means namelists are read from `input_nml_file` (SD:24-28, 254-266). The other branch reads the namelist file directly. This is the only CPP flag inside `model/`, `tools/` and `init/`.
- `COLUMN_MODEL` is set in the **driver**. In the `column` and `socrates_column` builds, `atmosphere.F90:38-51,153-159,319-329,340-346` replaces `spectral_dynamics_*` with `column_mod`. The accessors `get_num_levels`, `get_surf_geopotential`, `get_axis_id` and `get_initial_fields` then come from `column_mod` (also in `idealized_moist_phys.F90:40-46` and `mixed_layer.F90:46-53`). The column build compiles only `press_and_geopot.F90` and `tracer_type.F90` from `model/`.
- `diffuse_surf_water` (bucket diffusion, SD:1970) is used only when COLUMN_MODEL is not defined (`idealized_moist_phys.F90:1467`).

## 7. Extension points

**Add a dynamical tendency term** (forcing on u, v or T that must pass through the implicit and damping steps):
- Add it to `dt_ug_tmp`/`dt_vg_tmp`/`dt_tg_tmp` between SD:866 and SD:903. For u and v this must happen before `vor_div_from_uv_grid` at SD:903. For T it must happen before the transform at SD:894.
- Physics-type forcing normally goes into `dt_ug` etc. in the driver instead (`atmosphere.F90:300-312`).

**Change the hyperdiffusion or sponge shape:**
- Edit `spectral_damping_init` (`spectral_damping.F90:126-163`) and add a new `damping_option` branch.
- The tendencies are applied implicitly in `compute_spectral_damping_*` (`:172-317`).

**Add a vertical-coordinate option:**
- Add a branch in `compute_vert_coord` (`vert_coordinate.F90:135-154`).
- Note that `polvani_2004`/`polvani_2007` override the coordinate (`polvani_2004.F90:134`; `polvani_2007.F90:175-180`).

**Add an initial-condition option:**
- Add an `else if` in `read_restart_or_do_coldstart` (SD:595-617). The new routine must:
  - fill level 1 of vors, divs, ts, ln_ps, ug, vg, tg, psg, vorg, divg, surf_geopotential, pk and bk;
  - call `press_and_geopot_init`;
  - round-trip the grid fields through the transforms, as in `ic_from_external_file.F90:143-154`.

**Add a topography option:** add a branch in `get_topography` (`spectral_init_cond.F90:181-306`).

**Change tracer advection:**
- Spectral and grid branches are in `update_tracers` (SD:1135-1221).
- A new `numerical_representation` also needs code in the validation at SD:357-364 and in the restart I/O (SD:567, 1559).

**Change the conservation fixers:**
- Targets are set in `initialize_corrections` (SD:1342) and applied in `compute_corrections` (SD:1249). Order is mass → energy → water.

**New `dynamics` diagnostic:**
- Register it in `spectral_diagnostics_init` (SD:1590-1743).
- Send it in `spectral_diagnostics` (SD:1745). The driver calls this with **future**-level grid fields (`atmosphere.F90:344`).

**Physics developers: converting fields.** Use `transforms_mod` (all are collective MPI calls, so every PE must call them):
- `trans_grid_to_spherical(grid(is:ie,js:je[,k]), spec(ms:me,ns:ne[,k]) [,do_truncation])`. It truncates by default (`transforms.F90:462-533`).
- `trans_spherical_to_grid(spec, grid)` (`:379`).
- `vor_div_from_uv_grid(u,v,vor,div,triang)` (`:742`) and `uv_grid_from_vor_div(vor,div,u,v)` (`:700`).
- `compute_laplacian(spec[,power])` (`spherical.F90:354`; power<0 gives the inverse Laplacian).
- `compute_gradient_cos(spec,dx,dy)`. Its output is cosφ-weighted, so call `divide_by_cos` after transforming to grid (pattern at SD:1236-1242).
- `horizontal_advection(spec, u, v, tend)` subtracts u·∇X (`transforms.F90:808-831`).
- `trans_filter`, `area_weighted_global_mean(field2d)` (`:1059`) and `mass_weighted_global_integral(field3d, ps)` (`global_integral.F90:49`).
- `get_eigen_laplacian` and `get_spherical_wave` accept global `(0:num_fourier,0:num_spherical)` or local arrays (`spherical.F90:219-266`).
- Grid geometry: `get_deg_lon/lat`, `get_grid_boundaries`, `get_sin_lat`, `get_wts_lat`. Latitudes are Gaussian and ordered south→north (SD:242).

**Parallel decomposition** (`spec_mpp.F90:48-88`):
- `grid_domain` is split **in latitude only**, with layout (1, npes), and `mod(lat_max, npes)` must be 0 (`:62-75`).
- `spectral_domain` is split **in zonal wavenumber m**, with layout (npes, 1) (`:78-80`). n is always local (ns=0, ne=num_spherical).
- Transforms do FFT in longitude, then a transpose (`transpose_fourier`, `transforms.F90:1014-1056`), then the Legendre sum.
- `fv_advection` defines its own `advection_domain` with layout (1,npes) and `yhalo=2` (`fv_advection.F90:111-115`).
- `water_borrowing` and `topog_regularization` require whole latitude circles on each PE (`water_borrowing.F90:59`; `topog_regularization.F90:175`).

## 8. Gotchas

1. **Time-level pointers.** Arrays hold only 2 levels, and `future` overwrites the `previous` slot (SD:843).
   - The first step from a cold start has previous==current. It is a forward step with Δt; after that the step is 2Δt (SD:837-841).
   - The implicit wave matrices are rebuilt whenever Δt changes (`implicit.F90:260-264`), so they are rebuilt on the first step, the second step and after restarts.
   - The driver keeps its own copies and pointers (`atmosphere.F90:96-109, 314-318, 348-349`), separate from SD's module arrays.
2. **The Robert filter is split across the pointer swap.**
   - With `num_steps=1`, every step uses `leapfrog_2level_A` (SD:922-927). It applies ν·α·(x_p − 2x_c) to x_c and stores `part_filt`.
   - `complete_robert_filter` (SD:1034) runs **after** `previous=current; current=future` (SD:1016-1017). It therefore passes the new (previous, current) as `leapfrog_2level_B`'s (current, future) arguments, adding ν·α·x_f to the old current and ν(α−1)(part+x_f) to the future (`leapfrog.F90:101-102`).
   - Do not move that call before the swap.
   - Because the filter is completed after the fixers, the corrected future enters the filter.
3. **Grid copies are never time-filtered.**
   - Only spectral fields (and grid tracers, inline at SD:1198-1213) are filtered. `ug/vg/tg/psg` are transformed from the **unfiltered** future (SD:936-941) and are not recomputed after filtering.
   - So the grid `previous` level is unfiltered. That level is used by FV/van-Leer vertical advection (SD:882,889), by `initialize_corrections` (SD:1351-1357), and by physics, through the driver's own unfiltered copies.
   - The driver's tracer copies also never receive the filter: SD writes only `grid_tracers_final(:,:,:,time_level_out,:)` (SD:1031).
   - With `raw_filter_coeff≠1`, the RAW change to the future level is applied after `*_final` was copied (SD:1027-1034). The caller's future fields, and SD's grid future, then differ from the spectral future.
   - `leapfrog_2level_A_3d_real` omits the `raw_filter_coeff` factor (`leapfrog.F90:128,130`). It is unused here.
4. **The fixers only remove dycore drift, and mass correction removes physics mass sources.**
   - Energy and water targets include the physics tendencies × delta_t (SD:1355-1357, 1368-1369). The mass target is plain ps(previous) (SD:1351), so any physics `dt_psg` is undone by `do_mass_correction`.
   - `energy` computed at SD:1359-1360 is dead code.
   - The energy is KE + c_p T only (no Φ_s, no latent heat).
5. **The water fixer has a domain mismatch for spectral humidity.** The `where (p_full > limit)` at SD:1313 masks `spec_tracers(ms:me,ns:ne,:)` with the grid array `p_full(is:ie,js:je,:)`. The arrays are not conformable in general, and the comparison is `>` where SD:1290/1307 use `>=`. This is only reached if the humidity tracer is `spectral`; the default field_table uses `grid`.
6. **Defaults that are FATAL.** `do_water_correction=.true.` is the default and is FATAL in a dry model (no sphum or mix_rat tracer) (SD:1283, 1365). Energy and water fixers require mass correction (SD:422-427, 750). `use_virtual_temperature=.true.` in a dry model is FATAL inside `compute_geopotential` (`press_and_geopot.F90:344`), because SD passes no q (SD:870).
7. **press_and_geopot_init is first-call-wins** (`press_and_geopot.F90:93`). `jablonowski_2006`, `polvani_2004` and `polvani_2007` call it with `use_virtual_temperature=.false.` (e.g. `jablonowski_2006.F90:136`), so SD's later call (SD:416) is ignored. Those initial conditions therefore always use non-virtual geopotential in `press_and_geopot`, while `four_in_one` still honours the namelist.
8. **Several settings are ignored on restart.** pk/bk and `surf_geopotential` come from the restart file (SD:537-538, 578). Changing `vert_coord_option`, topography or the IC option has no effect on a restart. Topography is set only by `spectral_init_cond` (`quiescent`/`input`). polvani ICs force Φ_s=0 (`polvani_2004.F90:136`; `polvani_2007.F90:182`), and jablonowski uses an analytic Φ_s (`jablonowski_2006.F90:186`).
9. **Topography `input` quirks:**
   - The grid-size check uses `.or.` instead of `.and.` (`spectral_init_cond.F90:188,207`).
   - The ocean mask is derived from `land_field_name` in the same file (`:222-226`).
   - The solo driver never passes `ocean_mask` (`atmosphere.F90:157`), so the `interpolated` option must find a water data file (`spectral_init_cond.F90:279`).
   - `ocean_topog_smoothing` defaults to 0.93, so regularisation runs unless you set it to 0.
10. **Tracer path depends only on `numerical_representation`** (SD:1136, 1158). `advect_horiz` is set (SD:357-360) but never read.
    - Grid tracers take a forward step from `previous` with the physics tendency, then FV horizontal advection on that predictor with current winds, then vertical advection, each step operator-split (SD:1159-1195).
    - `hole_filling` ('water_borrowing') acts on `grid_tracers(previous)`, not on the predicted value. It is ignored for grid tracers (SD:366-370).
11. **Sponges act only on level k=1.** `zmu`/`zmv` damp the m=0 parts of vorticity and divergence, not u and v directly (`spectral_damping.F90:231-288`). Under `exponential_cutoff`, `damping_order_vor/div` are ignored (vor/div copy `damping`, `:141-142`) but `damping_coeff_vor/div` still scale the effective rate (`:219,264`).
12. **`make_symmetric` only works with triangular truncation.** It acts through `triangle_mask` (`spherical.F90:185`), which rhomboidal truncation never uses (`:603-644`).
13. **Hard-coded values in the implicit scheme and the T check.** The implicit reference T is 300 K at all levels (SD:476). For very cold or hot atmospheres (Mars, hot Jupiters) the semi-implicit linearisation may be poorly conditioned (interpretation). Similarly, `valid_range_t` (100-500 K) must be widened for such planets.
14. **Vertical-coordinate units differ by option.** `hybrid` multiplies a by `reference_sea_level_press` (`vert_coordinate.F90:147`). `input` takes pk in Pa verbatim (`:223`). `uneven_sigma` sets b(1)=0, giving a zero top pressure, and `press_and_geopot` then sets ln p_half(1)=0 as a placeholder (`press_and_geopot.F90:169-180`). `polvani_2007` requires `num_levels = nint(0.46875*lat_max)` (`polvani_2007.F90:168-172`).
15. **`p_press` and `p_sigma` are not pressures.** In `hybrid` they are compared with the dimensionless uneven-σ profile (`vert_coordinate.F90:144,171-173`), so they are σ fractions (defaults 0.1 and 0.3), not Pa. The `input` initial condition is FATAL unless every field_table tracer exists in the IC file (`ic_from_external_file.F90:133-136`).
16. **Diagnostic timestamp.** `every_step_diagnostics` time is `Time + step_number*int(dt_real/2)` s, independent of `num_steps` (SD:1019-1021).
17. **Dead or unused code.**
    - `complete_update_of_future` (SD:1452) has no callers. `atmosphere.F90:49` imports `complete_robert_filter` but never calls it.
    - `polvani_2007_tracer_init` is imported (SD:87) but not called.
    - The `z_full` argument of `spectral_dynamics` is unused.
    - `graceful_shutdown` appears twice in the namelist group (SD:224-225). This is legal Fortran.
    - `diffuse_surf_water` allocates two arrays per call and never frees them (SD:1988-1989).
18. **Caller-visible side effects.** `p_full`/`p_half` passed in from the driver are `intent(out)` and get overwritten with current-level values (SD:856). The `dt_*` tendency arguments are `intent(inout)` but are never modified (copied at SD:848-852).

## 9. Graph discrepancies

> **Status (extractor updated after this section was written):** Items 1 and 2 are **fixed**: the `spectral_dynamics_mod` getters now show their callers with a `!COLUMN_MODEL` tag, and parameter-valued namelist defaults are shown as `name (= value)`. The items below record what the doc author originally observed.

1. **CPP-switched imports resolve only to `column_mod`.** `atmosphere.F90`, `idealized_moist_phys.F90` and `mixed_layer.F90` import `get_num_levels`, `get_surf_geopotential`, `get_axis_id` and `get_initial_fields` from `column_mod` under `#ifdef COLUMN_MODEL` and from `spectral_dynamics_mod` under `#else`.
   - `query.py callers` attributes every call site only to `column_mod::…`, with no `[cpp]` tag. Examples: `atmosphere.F90:161,194,226,266`, `idealized_moist_phys.F90:396,488,589,645,…` and `mixed_layer.F90:540`.
   - As a result, `spectral_dynamics_mod::get_surf_geopotential`, `get_num_levels`, `get_axis_id` and `get_initial_fields` show **no callers**, although in every non-column build (`isca`, `dry`, `grey`, `socrates`) they are the ones called.
   - The `usedby spectral_dynamics_mod` query does list these imports correctly.
2. **Namelist defaults given as parameter names.** `nml spectral_dynamics_nml` reports `vert_advect_uv`/`vert_advect_t` default as `default_advect_vert`. The actual value is `'second_centered'` (SD:147).
3. All the dycore call edges asserted in §3 match `query.py callees` for `spectral_dynamics`, `spectral_dynamics_init`, `update_tracers`, `compute_corrections`, `read_restart_or_do_coldstart` and `compute_pressure_gradient`. `complete_robert_filter`'s only caller is SD:1034, and `complete_update_of_future` has none; both agree with the code.
