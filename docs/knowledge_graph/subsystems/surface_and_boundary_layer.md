# Surface exchange, mixed layer, boundary layer, drag/damping and prescribed forcing

Hand-written subsystem guide. All citations are `src/<path>:<line>` against the tree at commit `d1321ac`.
Auto-generated reference tables (signatures, full namelist lists, diag fields) are linked, not repeated.
The caller of most of this code is `idealized_moist_phys`. Its overall sequence is documented in
[`moist_physics_and_convection.md`](moist_physics_and_convection.md). This page covers the part of that
sequence from `surface_flux` to `gcm_vert_diff_up`, plus `hs_forcing`.

**Citation abbreviations** (used throughout). A bare `:NNN` refers to the most recently named file in the same item. That is imp in §3.1–3.2, hs in §3.4, the file in the group header (for example `surface_flux_nml` (sf:…)) in §5, and the file cited earlier in the same bullet in §2 and §6–§8.

| Abbrev. | File |
|---|---|
| imp | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90` |
| atm | `src/atmos_spectral/driver/solo/atmosphere.F90` |
| sf | `src/coupler/surface_flux.F90` |
| ml | `src/atmos_spectral/driver/solo/mixed_layer.F90` |
| vd | `src/atmos_param/vert_diff/vert_diff.F90` |
| vtd / `vert_turb_driver.F90` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90` |
| `diffusivity.F90` | `src/atmos_param/diffusivity/diffusivity.F90` |
| `frierson_monin_obukhov.F90` | `src/atmos_param/frierson_monin_obukhov/frierson_monin_obukhov.F90` |
| `monin_obukhov_kernel.F90` | `src/atmos_param/monin_obukhov/monin_obukhov_kernel.F90` |
| hs / `hs_forcing.F90` | `src/atmos_param/hs_forcing/hs_forcing.F90` |
| `damping_driver.f90` | `src/atmos_param/damping_driver/damping_driver.f90` |
| `topo_drag.f90` | `src/atmos_param/topo_drag/topo_drag.f90` |
| `my25_turb.F90` | `src/atmos_param/my25_turb/my25_turb.F90` |

---

## 1. Purpose & scope

This page covers:

- **Bulk surface fluxes** (`surface_flux_mod`). These use Monin–Obukhov exchange coefficients from either `monin_obukhov_mod` or `frierson_monin_obukhov_mod`.
- **The slab-ocean / land surface energy balance** (`mixed_layer_mod`, with q-fluxes from `qflux_mod`). It owns the prognostic `t_surf` and the surface albedo.
- **Boundary-layer diffusivities** (`vert_turb_driver_mod` → `diffusivity_mod` (Frierson-style K-profile), `my25_turb`, `edt`, `entrain`, `stable_bl_turb`, `shallow_conv`).
- **The implicit tridiagonal vertical diffusion** (`vert_diff_mod`), which is coupled implicitly to the surface through `mixed_layer`.
- **Drag and damping:**
  - `rayleigh_bottom_drag_mod`, for giant-planet runs with `gp_surface`.
  - `damping_driver_mod`, which includes the sponge, `mg_drag`, `cg_drag` and `topo_drag`.
- **Held–Suarez forcing** (`hs_forcing_mod`). It is the whole physics package when `idealized_moist_model=.false.`. Moist runs reuse its `local_heating`.

There is **no `pbl_mod`** in this tree (grep of `src/` finds none). The "Frierson PBL" is `diffusivity_mod::diffusivity`, reached through `vert_turb_driver` with `do_diffusivity=.true.` and `do_mellor_yamada=.false.`.

## 2. Files & modules

Builds come from [`../generated/builds.md`](../generated/builds.md). Every module below is compiled into **all six atmospheric builds** (`dry`/held_suarez.x, `grey`, `isca`, `socrates`, `column`, `socrates_column`). The choice between `hs_forcing` and `idealized_moist_phys` is made at **run time**, not at build time (§3.4).

| File | Module | Role | Reference |
|---|---|---|---|
| `src/coupler/surface_flux.F90` | `surface_flux_mod` | Bulk formulae for SH, evaporation, upward LW and stress, plus their derivatives. Also `gp_surface_flux` (prescribed internal heat flux). | [md](../generated/modules/surface_flux_mod.md) |
| `src/atmos_spectral/driver/solo/mixed_layer.F90` | `mixed_layer_mod` | Prognostic `t_surf` with an implicit surface energy balance. Also heat capacity, albedo, prescribed SST, q-flux and ice; restart `mixed_layer.res`. | [md](../generated/modules/mixed_layer_mod.md) |
| `src/atmos_param/qflux/qflux.f90` | `qflux_mod` | Analytic ocean heat transport (Merlis et al. 2013) and a "warmpool" pattern. | [md](../generated/modules/qflux_mod.md) |
| `src/atmos_param/vert_diff/vert_diff.F90` | `vert_diff_mod` | Implicit vertical diffusion with a split down/up sweep. Defines `surf_diff_type`. | [md](../generated/modules/vert_diff_mod.md) |
| `src/atmos_param/vert_turb_driver/vert_turb_driver.F90` | `vert_turb_driver_mod` | Chooses the diffusivity scheme and returns `diff_m`, `diff_t`, `gust` and `z_pbl`. | [md](../generated/modules/vert_turb_driver_mod.md) |
| `src/atmos_param/diffusivity/diffusivity.F90` | `diffusivity_mod` | K-profile PBL: PBL depth from bulk Ri or a parcel, MO-scaled K, optional free-atmosphere K. | [md](../generated/modules/diffusivity_mod.md) |
| `src/atmos_param/monin_obukhov/monin_obukhov.F90` | `monin_obukhov_mod` | Full MO similarity: `mo_drag`, `mo_profile`, `mo_diff`, `stable_mix` (thin wrappers). | [md](../generated/modules/monin_obukhov_mod.md) |
| `src/atmos_param/monin_obukhov/monin_obukhov_kernel.F90` | external (non-module) procedures plus interface-only module `monin_obukhov_inter` | The actual MO numerics: `monin_obukhov_drag_1d`:122, `_diff`:42, `_profile_1d`:525, `_solve_zeta`:245, `_stable_mix`:811. | [md](../generated/modules/monin_obukhov_inter.md) |
| `src/atmos_param/frierson_monin_obukhov/frierson_monin_obukhov.F90` | `frierson_monin_obukhov_mod` | Simplified MO drag (Frierson et al. 2006): neutral when unstable, (1−Ri)-type when stable. | [md](../generated/modules/frierson_monin_obukhov_mod.md) |
| `src/atmos_param/my25_turb/my25_turb.F90` | `my25_turb_mod` | Mellor–Yamada 2.5 with prognostic TKE; restart `my25_turb.res.nc` (:710). | [md](../generated/modules/my25_turb_mod.md) |
| `src/atmos_param/stable_bl_turb`, `edt`, `entrain`, `shallow_conv` | same names `_mod` | Optional add-on K schemes called only from `vert_turb_driver`. | see `../generated/modules/` |
| `src/atmos_param/rayleigh_bottom_drag/rayleigh_bottom_drag.F90` | `rayleigh_bottom_drag_mod` | Linear drag on u,v near σ=1 (or at mid-depth), used with `gp_surface`. | [md](../generated/modules/rayleigh_bottom_drag_mod.md) |
| `src/atmos_param/damping_driver/damping_driver.f90` | `damping_driver_mod` | Top sponge (`do_rayleigh`), `mg_drag`, `cg_drag`, `const_drag`, `topo_drag`. | [md](../generated/modules/damping_driver_mod.md) |
| `src/atmos_param/mg_drag/mg_drag.f90`, `cg_drag/cg_drag.f90`, `topo_drag/topo_drag.f90` | `mg_drag_mod`, `cg_drag_mod`, `topo_drag_mod` | Orographic GWD, convective (Alexander–Dunkerton) GWD spectrum, and a **FATAL stub** (topo_drag). | see `../generated/modules/` |
| `src/atmos_param/hs_forcing/hs_forcing.F90` | `hs_forcing_mod` | Held–Suarez Newtonian cooling, Rayleigh friction, tracer source/sink, `local_heating`. | [md](../generated/modules/hs_forcing_mod.md) |

## 3. Control flow

### 3.1 Initialisation (`idealized_moist_phys_init`, `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:344`)

1. **Allocations and defaults.**
   - `gust = 1.0` (:507). Rough lengths come from the namelist (:504-506).
   - `land = .false.` (:538) and `avail = .true.` (:540).
   - `t_surf` (:500), `rough` (:542) and `pbltop` (:582) are allocated **without values**.
2. **Land mask** from `land_option`, set in `idealized_moist_phys_nml`:
   - `'input'` reads a file (:593-617).
   - `'zsurf'` sets land where z_surf > 10 m (:619-621).
   - `'all_land'` sets land everywhere (:622-623).
   - With `'input'` only, the roughness lengths are multiplied by `land_roughness_prefactor` over land (:627-634).
3. `if(gp_surface) rayleigh_bottom_drag_init` (:644-645).
4. `if(do_damping) damping_driver_init(..., pref, ..., sgsmtn)`, where `pref` is the reference full-level pressure plus PSTD at the bottom (:653-662).
5. **Surface temperature.**
   - `if(mixed_layer_bc)`: `t_surf = t_surf_init + 1.0` (lowest-level T + 1 K), then `mixed_layer_init`, which may overwrite `t_surf` and sets `albedo` (:664-671).
   - `elseif(gp_surface)`: `albedo = 0` (:673-678).
6. `if(turb) vert_diff_init(Tri_surf, ..., do_conserve_energy=.true., use_virtual_temp_vert_diff=do_virtual)` (:681-686).
7. `if(turb) vert_turb_driver_init` (:854-856).
8. `if(do_local_heating) hs_forcing_init` (:872-874).

### 3.2 Per-step sequence inside `idealized_moist_phys` (`:879`)

`delta_t = dt_real` on the first (forward) step, otherwise `2*dt_real` (leapfrog) (:903-907). Items marked [this doc] are covered here.

```
convection / lscale_cond / clouds                         (moist doc)
two_stream_gray_rad_down                                  :1116   SW_net_down, LW_down (no t_surf dependence)
if (.not.gp_surface)  surface_flux(...)                   :1138-1199   [this doc]  explicit fluxes + derivatives
   diagnostics (cd_*, drag_*, flux_u/v, 2 m/10 m)         :1196-1232
two_stream_gray_rad_up / run_rrtmg / run_socrates         :1242 / :1259 / :1286   use t_surf (still old value), add to dt_tg
if (do_local_heating) local_heating -> dt_tg              :1266-1271   [this doc] hs_forcing_mod
if (gp_surface) gp_surface_flux; compute_rayleigh_bottom_drag   :1297-1311   [this doc]
z_pbl = pbltop (from PREVIOUS step)                       :1319
if (do_damping) damping_driver(...)                       :1320-1331   [this doc]
if (turb) then                                            :1332
   vert_turb_driver -> diff_t, diff_m, gust, z_pbl        :1334-1353
   pbltop = z_pbl                                         :1355
   FATAL unless mixed_layer_bc .or. gp_surface            :1368-1370
   non_diff_dt_* = dt_*  (for diagnostics only)           :1379-1382
   gcm_vert_diff_down(...)  -> Tri_surf                   :1384-1396
   if (mixed_layer_bc) mixed_layer(... Tri_surf ...)      :1400-1420  t_surf update + Tri_surf%delta_t/delta_tr overwrite
   gcm_vert_diff_up(Tri_surf, dt_tg, dt_q, dt_tr)         :1422
   dt_*_diffusion diagnostics = dt_* - non_diff_dt_*      :1424-1427
endif                                                     :1429
bucket leapfrog                                           :1444-  (moist doc)
```

Call relationships were checked with `query.py callees idealized_moist_phys`.

**Consequences of this ordering:**

- **`turb` gates everything implicit.** `mixed_layer` is only called inside `if(turb)`. With `mixed_layer_bc=.true.` but `turb=.false.`, `t_surf` never changes. `surface_flux` still runs, but its fluxes are never applied to the atmosphere.
- **Radiation sees the start-of-step `t_surf`.** The new `t_surf` is used by `surface_flux` and radiation on the next step.
- **`gust` lags one step.** `vert_turb_driver` writes `gust` after `surface_flux` has already used it, so `surface_flux` sees the previous step's value (1.0 on step 1).
- **`damping_driver` uses last step's PBL top.** Its `z_pbl` argument is `pbltop` from the previous step, and `pbltop` is uninitialised on step 1.

### 3.3 Implicit surface/diffusion coupling (detail)

`gcm_vert_diff_down` (`src/atmos_param/vert_diff/vert_diff.F90:270`, abbreviated vd) does the following:

1. **Static-energy variable.** It sets `tt = t + g z/cp` (vd:318). Temperature is diffused as dry static energy divided by cp.
2. **Coefficients.**
   - `mu = g/Δp` per layer (vd:1033-1048).
   - `nu = ρ_half K / Δz` at interfaces 2..n (vd:1053-1084). ρ uses virtual T if `do_virtual` (vd:1066-1070). Units are kg m⁻² s⁻¹.
3. **Momentum, solved completely here.** `uv_vert_diff` (vd:560) runs down-sweep → `diff_surface` → up-sweep for u and v.
   - The surface stress is linearised as `tau += dtau_du·Δu_n` (vd:882-910). `flux_u`/`flux_v` are therefore updated in place to the implicit value.
   - It adds the dissipative heating `diss_heat = −[(u+½δt·du)du + (v+½δt·dv)dv]/cp` to `dt_t` (vd:611-616), because `do_conserve_energy` is hard-wired `.true.` at imp:685.
   - Momentum is **not** coupled to `mixed_layer`.
4. **Passive tracers.** For each tracer with `do_vert_diff` it runs down-sweep and fills `Tri_surf%delta_tr`/`dflux_tr` (vd:344-377).
   - Tracers without surface exchange (in Isca, every tracer that is not in a land or ice model) are finished immediately with zero surface flux (vd:366-375).
   - `sphum` is excluded here (`do_vert_diff=.false.`, vd:185-187) and handled together with T.
5. **T and q down-sweep.** `vert_diff_down_2` (vd:384-390, vd:814-878) folds the incoming **total** tendencies `dt_t`, `dt_q` (radiation, convection and so on, accumulated so far) into the right-hand side through `explicit_tend` + `compute_f`. The coefficients `e`, `f_t`, `f_q` are stored in the module arrays `e_global`, `f_t_global`, `f_q_global` (vd:77, vd:386-388).
6. **Hand-off fields for `mixed_layer`** (vd:394-402):
   - `Tri_surf%delta_t = δT_n + μ_nΔt·ν_n·f_{n-1}Δt`: the lowest-layer increment (K over `delt`) with zero surface flux.
   - `Tri_surf%dflux_t = −ν_n(1−e_{n−1})`: the implicit response of the lowest-layer diffusive flux.
   - `Tri_surf%dtmass = μ_n·Δt` (m² s kg⁻¹).
   - The same pair is stored for `sphum` in `delta_tr`/`dflux_tr`.

`mixed_layer` (`src/atmos_spectral/driver/solo/mixed_layer.F90:573`) closes the lowest-level equations. Line numbers in the block below are ml: lines. It uses `cp = CP_AIR`, `F_t = flux_t`, `F_q = flux_q (+ anomaly)`, and `dtm = Tri_surf%dtmass`:

```
γ_t = 1/(1 − dtm·(dflux_t + dhdt_atm/cp))              :642
γ_q = 1/(1 − dtm·(dflux_tr(q) + dedq_atm))             :643
fn_t = γ_t(delta_t + dtm·flux_t/cp);  en_t = γ_t·dtm·dhdt_surf/cp      :645,648
fn_q = γ_q(delta_q + dtm·flux_q);      en_q = γ_q·dtm·dedt_surf         :646,649
   =>  ΔT_n = fn_t + en_t·ΔTs ,  Δq_n = fn_q + en_q·ΔTs
H/cp  = alpha_t + beta_t·ΔTs   (alpha_t = flux_t/cp + dhdt_atm/cp·fn_t ; beta_t = dhdt_surf/cp + dhdt_atm/cp·en_t)   :655,659
E     = alpha_q + beta_q·ΔTs   (alpha_q = flux_q + dedq_atm·fn_q ; beta_q = dedt_surf + dedq_atm·en_q)             :656,660
LW↑   = flux_r + drdt_surf·ΔTs                                                                                     :657,661
corrected_flux = −SW_net↓ − LW↓ + cp·alpha_t + alpha_lw − Q_ocean (+ L·alpha_q if evaporation)                     :676-682
ΔTs = −corrected_flux·dt / (C + (cp·beta_t + beta_lw + L·beta_q)·dt)                                               :735-748
Tri_surf%delta_t = fn_t + en_t·ΔTs ;  Tri_surf%delta_tr(q) = fn_q + en_q·ΔTs  (q only if evaporation)              :755-756
```

`gcm_vert_diff_up` (vd:410) back-substitutes with `vert_diff_up` (vd:914). `dt_xi(n) = delta_n/delt`, then `dt_xi(k) = e_k·dt_xi(k+1) + f_k` (vd:939-942). This is done for T (`f_t_global`), q (`f_q_global`) and any tracer with surface exchange.

**Explicit vs implicit.**

| Implicit (backward Euler over `delta_t`, linearised) | Explicit (lagged or held fixed during the step) |
|---|---|
| Diffusion of u, v, s/cp, q and tracers | Exchange coefficients `cd_m`, `cd_t`, `cd_q` and `w_atm`, from the `previous` state |
| SH and E dependence on T_n, q_n and T_s | Diffusivities `diff_m`, `diff_t` (from `current` levels, because `use_tau=.true.`, :202-207) |
| Stress dependence on u_n, v_n | SW and LW↓, ocean q-flux, `gust` (previous step) |
| LW↑(T_s), T_s itself | |

The derivatives ignore the dependence of the MO coefficients on the state (comment at idealized_moist_phys.F90:1357-1365).

### 3.4 `hs_forcing` (dry / Held–Suarez configuration)

`atmosphere_nml` contains `idealized_moist_model` (default `.false.`, `src/atmos_spectral/driver/solo/atmosphere.F90:81-83`).

- **When `.false.`:** `hs_forcing_init` (atm:266) and `hs_forcing(…, previous-level u,v,t,r, …)` (atm:304-311) run instead of `idealized_moist_phys` (atm:300-302). Both the "now" and "previous" argument slots receive `previous` fields.
- **When `.true.`:** moist runs can still call `hs_forcing_mod::local_heating` through `do_local_heating` (idealized_moist_phys.F90:1266-1271).

`hs_forcing` (`src/atmos_param/hs_forcing/hs_forcing.F90:149`) runs these steps in order:

1. `no_forcing` → return (:176).
2. **Rayleigh friction** `rayleigh_damping` (:197, :614-678):
   - `udt = −kf·(σ−σ_b)/(1−σ_b)·u` for σ > σ_b, else 0.
   - Alternatively, with `relax_to_specified_wind`, it relaxes the zonal mean toward winds read from file (:648-654).
   - Dissipative heating is added if `do_conserve_energy` (:199-213).
3. **Newtonian cooling** `newtonian_damping` (:228, :507-610), or `top_down_newtonian_damping` (:226, :909):
   - The `equilibrium_t_option` values are `Held_Suarez` (:565-569), `from_file` (zonal-mean file, :559-564), `exoplanet` (:570-576), `exoplanet2` (:577-582) and `top_down`.
   - The rate is `k_a + (k_s−k_a)·max(0,(σ−σ_b)/(1−σ_b))·cos⁴φ` (:589-595).
   - `top_down` keeps its own slab `tg_prev` with restart `hs_forcing.res.nc` (:333-368, :496-497).
4. **Local heating** if `local_heating_option /= ''` (:234-237). See `local_heating` (:727-772):
   - `'from_file'` interpolates a 3-D heating file (:749-750).
   - `'Isidoro'` uses a Gaussian in lon/lat × exp((p−ps)/vert_decay), amplitude `local_heating_srfamp` in K/day (:751-765).
5. **Tracer source/sink** for **every** tracer (:247-267):
   - Surface source `trflux/Δp_n` and linear sink `r/trsink` (:682-723).
   - Each tracer can override these via the field_table `tracer_sms` method (`none` skips the tracer, `off` zeroes both terms, or `flux=`, `sink=`).

## 4. Data flow

Shapes: `(i,j)` = `(is:ie,js:je)` local grid; `k` = `num_levels`. "upward +" means a positive value is a flux from the surface into the atmosphere. imp = `src/atmos_spectral/driver/solo/idealized_moist_phys.F90`, sf = `src/coupler/surface_flux.F90`, ml = `src/atmos_spectral/driver/solo/mixed_layer.F90`, vd = `src/atmos_param/vert_diff/vert_diff.F90`.

| Name (in imp) | Shape | Units / meaning | Written by | Read by |
|---|---|---|---|---|
| `t_surf` | (i,j) | K, surface (slab) temperature; single time level, not leapfrogged | ml:332/347/352 (init), ml:696-747 (step) | sf (`t_surf` and `t_ca` slots, imp:1147-1148), radiation (imp:1242,1259,1286), `mixed_layer_end` restart |
| `flux_t` | (i,j) | W m⁻², SH upward + = ρc_p C_t \|v\|(T_s − θ_atm), θ referenced to p_s | sf:611 | ml:645,655 (`alpha_t`); diag `mixed_layer/flux_t` (explicit value) |
| `flux_q` | (i,j) | kg m⁻² s⁻¹, evaporation upward + | sf:626-675 (bucket or land prefactors) | ml:630-646; diag `flux_lhe` = L·flux_q (explicit value) |
| `flux_r` | (i,j) | W m⁻², σT_s⁴ (emissivity 1) | sf:692 | ml:657 (`alpha_lw`) |
| `flux_u`, `flux_v` | (i,j) | N m⁻², ρC_m\|v\|(u_surf−u_atm): momentum flux into the atmosphere (negative for westerlies) | sf:697-698; **updated in place** to the implicit value in vd:603-605 | `gcm_vert_diff_down` (`tau_u/v`); diag at imp:1214 (pre-implicit) |
| `dhdt_surf` | (i,j) | W m⁻² K⁻¹ = ρc_p C_t\|v\| | sf:612 | ml:648,659; diag `rho_drag` |
| `dhdt_atm` | (i,j) | W m⁻² K⁻¹ = −ρc_p C_t\|v\|·(p_s/p_n)^κ | sf:613 | ml:642,655,659 |
| `dedt_surf` | (i,j) | kg m⁻² s⁻¹ K⁻¹, ∂E/∂T_s by finite difference (δT = 0.1 K) | sf:650-677 | ml:649,660 |
| `dedq_atm` | (i,j) | kg m⁻² s⁻¹ per (kg/kg) = −ρC_q\|v\| | sf:646/679 | ml:643,656,660 |
| `dedq_surf` | (i,j) | always 0 | sf:642-676 | passed to ml but **unused** |
| `drdt_surf` | (i,j) | W m⁻² K⁻¹ = 4σT_s³ | sf:693 | ml:661 |
| `dtaudu_atm`, `dtaudv_atm` | (i,j) | kg m⁻² s⁻¹, ∂τ/∂u_atm | sf:721-732 | vd `uv_vert_diff` → `diff_surface` |
| `drag_m/t/q` | (i,j) | **dimensionless** C_m, C_t, C_q. The imp arrays occupy sf's `cd_*` slots; diag `drag_*` = C·w_atm | sf:600-604 (C_m rescaled by `rough_scale`, = `rough_mom` here, so the factor is 1) | diag only |
| `w_atm` | (i,j) | m s⁻¹, √(Δu²+Δv²+gust²), or max(\|Δv\|, gust_const) with `alt_gustiness` | sf:497-527 | diag |
| `ustar`, `bstar`, `qstar` | (i,j) | m s⁻¹, m s⁻², kg/kg | sf: MO call :532-539, :687 | `vert_turb_driver` (`diffusivity` uses u*, b*; `edt` uses q*) |
| `q_surf_out` | (i,j) | kg/kg, q_sat(T_s) (×0.98 if `raoult_sat_vap`); q_atm where the bucket is empty | sf:455-480 | diag only |
| `gust` | (i,j) | m s⁻¹ | vert_turb_driver:400-409 (`constant_gust` or Beljaars) | sf on the **next** step |
| `diff_m`, `diff_t` | (i,j,k) | m² s⁻¹. Index k is the interface **above** layer k; index 1 is unused (vd:1076-1080) | vert_turb_driver (diffusivity :340-350) | `gcm_vert_diff_down` |
| `z_pbl` → `pbltop` | (i,j) | m, PBL depth (−999 if the scheme does not set it) | vert_turb_driver:245; diffusivity:315-327 | `damping_driver` (topo_drag) on the next step |
| `Tri_surf` (`surf_diff_type`, vd:64-74) | fields (i,j)/(i,j,ntr) | `dtmass` m² s kg⁻¹; `dflux_t`, `dflux_tr` kg m⁻² s⁻¹; `delta_t` K; `delta_tr` kg/kg (increments over `delt`); `delta_u/v` m s⁻¹ (diag only); `sst_miz` unused | vd:358-360, 394-402 | ml:642-656; ml overwrites `delta_t` and `delta_tr(q)` (:755-756); read by vd:431-463 |
| `e_global`, `f_t_global`, `f_q_global`, `tracers(n)%f` | (i,j,k−1) module vars | elimination coefficients kept between the sweeps | vd:384-390, 364 | vd:431-463 |
| `net_surf_sw_down`, `surf_lw_down` | (i,j) | W m⁻², downward + | radiation | ml:676 |
| `albedo` | (i,j) | 1 | ml:438-496 (init); `albedo_calc` each step at ml:624 | radiation (on the next step) |
| `ocean_qflux` (ml module var) | (i,j) | W m⁻², **positive heats the slab** (enters as `−ocean_qflux` in `corrected_flux`) | ml:386-424 (file, `qflux`, `warmpool`); ml:664-671 (time-varying) | ml:676 |
| `diss_heat` | (i,j,k) | K s⁻¹, frictional heating from diffusion (already added to `dt_tg`) | vd:614-616 | not sent |
| `dt_ug/vg/tg`, `dt_tracers` | (i,j,k) | tendencies. **`gcm_vert_diff_up` overwrites** `dt_tg`, `dt_q` and the surface-exchanging tracers with the total (pre-existing + diffusive) | vd:939-942 | dynamics |

## 5. Namelists (behaviour-changing switches)

The full lists are in [`../generated/namelists.md`](../generated/namelists.md).

**`idealized_moist_phys_nml`** (imp:166-178):

- `turb` (F): enables `vert_turb_driver` and the whole implicit down/mixed_layer/up block. Without it, `mixed_layer` is never stepped.
- `mixed_layer_bc` (F): calls `mixed_layer_init` and `mixed_layer`. With `turb`, either this or `gp_surface` is mandatory (:1368).
- `gp_surface` (F): skips `surface_flux`. Instead it adds `gp_surface_flux` heating to the lowest layer and `compute_rayleigh_bottom_drag`, and sets `albedo=0`.
- `do_virtual` (F): virtual T in the ρ used by `compute_nu` (passed to `vert_diff_init` at :685).
- `do_simple` (F): **only** affects `rh_calc` (:1566). `surface_flux_nml`, `vert_turb_driver_nml`, `diffusivity_nml`, `lscale_cond_nml` and `sat_vapor_pres_nml` have their own `do_simple` switches.
- `roughness_mom/heat/moist` (0.05 m) and `land_roughness_prefactor` (×, only with `land_option='input'`).
- `land_option` (`'none'`|`'input'`|`'zsurf'`|`'all_land'`) with `land_file_name` and `land_field_name`: builds the `land` mask passed to `surface_flux` and `mixed_layer`.
- `do_damping` (F): `damping_driver`.
- `do_local_heating` (F): `hs_forcing_mod::local_heating` (needs `hs_forcing_nml:local_heating_option`).
- `bucket` and related switches: evaporation limitation in `surface_flux` (see the moist doc for the bucket itself).

**`surface_flux_nml`** (sf:276-291):

- `use_frierson_mo_drag` (F): `frierson_mo_drag` instead of `mo_drag`. This swap applies to the drag only; `mo_profile` (2 m/10 m values) still uses full MO.
- `use_virtual_temp` (T): if F, `d608 = 0`, so stability uses θ instead of θ_v (:980).
- `gust_min`, `alt_gustiness` with `gust_const`: gustiness handling (:497-527).
- `old_dtaudv`: `dtau/du = −ρC_m|v|` instead of the exact derivative.
- `use_mixing_ratio` / `do_simple`: alternative q_sat formula (:442-453).
- `ncar_ocean_flux[_orig]`: Large–Yeager coefficients over `seawater`, i.e. `.not.land` (:593-596).
- `raoult_sat_vap`: q_surf × 0.98 over seawater.
- `land_evap_prefactor`, `land_humidity_prefactor`: "dry land" without bucket (:666-673).
- `use_actual_surface_temperatures` (T): if F, `escomp` is evaluated at 200 K. FATAL if q > 0 (:410-439).
- `flux_heat_gp` (5.7 W m⁻²) and `diabatic_acce`: used by `gp_surface_flux`. See Gotcha 9.

**`mixed_layer_nml`** (ml:142-161):

- Heat capacity:
  - `depth` (40 m), giving C = depth·ρc_p.
  - `trop_depth`, `trop_cap_limit`, `heat_cap_limit`, `np_cap_factor`: a latitude profile, only when `land_option /= 'input'` (:520-537).
  - `land_depth` with `land_option='zsurf'|'lonlat'` (and `slandlon/lat`, `elandlon/lat`): land capacity (:539-557).
  - `land_h_capacity_prefactor` with `land_option='input'` (:559).
  - Note that **this `land_option` is a separate variable from the one in `idealized_moist_phys_nml`**.
- `evaporation` (T): includes the latent heat flux in the balance and applies the q increment.
- `prescribe_initial_dist`, `tconst`, `delta_T`: cold-start t_surf profile (:349-352).
- Q-flux:
  - `do_qflux`, `do_warmpool`: analytic patterns from `qflux_nml` (`qflux_amp`=30, `qflux_width`=16, `warmpool_*`).
  - `load_qflux`, `qflux_file_name`, `qflux_field_name`, `time_varying_qflux`: file input (:389-414).
- Prescribed SST:
  - `do_read_sst` with `sst_file`: initialises the interpolator (:322-324). It also uses the file for the initial t_surf when no restart exists (:345-347).
  - `do_sc_sst`: every step, sets `t_surf` to the SST at `Time_next` (:686-702).
  - `specify_constant_sst`, `sst_prescribed_constant`.
  - `specify_sst_over_ocean_only`: land and ice keep the prognostic slab (:694-696, :742-744).
  - `do_ape_sst`: analytic APE profile (:704-727).
- Albedo:
  - `albedo_value` (0.06), `land_albedo_prefactor` (only with `land_option='input'`).
  - `albedo_choice` 1–5 with `higher_albedo`, `lat_glacier`, `albedo_exp`, `albedo_cntr`, `albedo_wdth` (:447-486).
  - `update_albedo_from_ice`, `ice_file_name`, `ice_albedo_value`, `ice_concentration_threshold`, `ice_albedo_method` (`step_function`|`ramp_function`). Ice points are treated as land for prescribed-SST masking (ml:614-622). Their q-flux is zeroed only for a time-varying q-flux file (ml:667-669).
- `add_latent_heat_flux_anom` with `flux_lhe_anom_file_name`: an extra E from file, in kg m⁻² s⁻¹ despite the name (:628-633).

**`vert_turb_driver_nml`** (vert_turb_driver.F90:119-123):

- The main scheme is chosen by an if/else-if chain, so only the first true switch is used:
  1. `do_mellor_yamada` (**default T**)
  2. `do_diffusivity` (F)
  3. `do_edt` (F)
- Add-ons, applied afterwards:
  - `do_entrain`, then `do_stable_bl`, which is blended with the entrain result or takes the max (:345-387).
  - `do_shallow_conv` adds `diff_sc` to `diff_t` (:392-395).
- `do_molecular_diffusion` sets the starting K in the diffusivity branch. It is FATAL with MY25 or EDT.
- `gust_scheme` (`'constant'`→`constant_gust`=1, or `'beljaars'`).
- `use_tau` (T): use the `current` fields instead of `previous + dt·tendency`.
- `do_simple`: θ instead of θ_v in MY25.

**`diffusivity_nml`** (diffusivity.F90:150-155):

- PBL depth:
  - `fixed_depth` with `depth_0`.
  - Otherwise `rich_crit_pbl` (stable side) and a `parcel_buoy` parcel (unstable side) (:358-454).
  - Or the LCL when `do_lcl_diffusivity_depth` is set (imp nml; requires moist convection, imp:476).
- `frac_inner` (0.1): surface layer. K follows MO in the surface layer, then a cubic-ish taper to 0 at h (:458-524).
- `pbl_mcm`; `free_atm_diff` with `rich_crit_diff`, `mix_len`, `free_atm_skyhi_diff`, `ampns`.
- `do_entrain` (**T**) with `entr_ratio` (0.2): entrainment K at the PBL top.
- `background_m/t`, `use_pog_bug_fix` (T), `do_simple`.

**MO namelists.**

- `monin_obukhov_nml`: `rich_crit`=2, `drag_min`, `neutral`, `stable_option`, `zeta_trans`.
- `frierson_monin_obukhov_nml`: the same names, read separately.

**`rayleigh_bottom_drag_nml`:**

- `kf_days` (1 d), `sigma_b` (0.85), `do_drag_at_surface` (T; F gives the mid-depth `interior_drag` between `sigma_top`, `sigma_mid` and `sigma_bot`).
- `variable_drag` (magnetic-drag latitude dependence via `rc`, `H_lambda`), `do_energy_conserv_ray` (T).

**`damping_driver_nml`** (damping_driver.f90:58-62):

- `do_rayleigh` with `trayfric` and `sponge_pbottom` (50 Pa): quadratic sponge above `sponge_pbottom` (:594-637).
- `do_mg_drag` (needs `INPUT/mg_drag.res.nc` 'ghprime', or `source_of_sgsmtn='computed'`).
- `do_cg_drag` (`cg_drag_nml`: `Bt_*`, `cmax`, `cg_drag_freq` must divide 86400).
- `do_const_drag`, `do_topo_drag`, `do_conserve_energy` (F; affects only the sponge).

**`hs_forcing_nml`** (hs_forcing.F90:113-124):

- Equilibrium temperature: `t_zero`, `t_strat`, `delh`, `delv`, `eps`, `sigma_b`.
- Rates: `ka`, `ks`, `kf`. **Negative values mean days; positive values mean s⁻¹** (:390-404).
- Option switches: `equilibrium_t_option`, `stratosphere_t_option`, `local_heating_option`, `local_heating_*`, `relax_to_specified_wind`.
- Tracers: `trflux`, `trsink`.
- Other: `no_forcing`, `do_conserve_energy`. The top-down options are `lapse`, `h_a`, `tau_s`, `ml_depth`, `heat_capacity` and `spinup_time`.

**`atmosphere_nml`:** `idealized_moist_model` (F → Held–Suarez).

## 6. CPP-conditional behaviour

- **`COLUMN_MODEL`:**
  - `mixed_layer.F90:46-54` takes `get_deg_lat`/`get_deg_lon`/`grid_domain` from `column_grid_mod`/`spec_mpp_mod` and `get_surf_geopotential` from `column_mod`; otherwise they come from `transforms_mod` and `spectral_dynamics_mod`.
  - `hs_forcing.F90:52-56` switches the source of `grid_domain` the same way.
  - In imp, `diffuse_surf_water` for the bucket is skipped (:1465-1469).
  - Physics is otherwise identical.
- **`INTERNAL_FILE_NML`** (on in all builds, see builds.md):
  - These modules read their namelist from `input_nml_file`: surface_flux:950-967, vert_turb_driver:591-603, diffusivity:182, monin_obukhov:117, hs_forcing:26-30/308-320.
  - `mixed_layer`, `qflux`, `rayleigh_bottom_drag`, `damping_driver` and `frierson_monin_obukhov` always read their namelists via `open_namelist_file`, unconditionally (no `#ifdef` on the read). `mixed_layer` does carry one preprocessor conditional, but it is a use-block only (`#ifdef COLUMN_MODEL`, ml:46-54, choosing between `column_grid_mod`/`spec_mpp_mod` and `transforms_mod`/`spectral_dynamics_mod`), not a guard on the namelist read.
- **`RRTM_NO_COMPILE` / `SOC_NO_COMPILE`** (imp:1250-1295): decide which radiation can produce `net_surf_sw_down`/`surf_lw_down` for `mixed_layer`. Setting the runtime flag when the scheme is compiled out is FATAL.
- **`monin_obukhov_kernel.F90`:** `_PURE` comes from `fms_platform.h` (:22). Self-test code sits under `_TEST_MONIN_OBUKHOV` (:863).

## 7. Extension points

- **New surface boundary condition / land model** (replacing the slab):
  - The single place where `t_surf` evolves is `mixed_layer` at ml:676-748.
  - Any replacement must still set `Tri_surf%delta_t` and `Tri_surf%delta_tr(:,:,nhum)` = fn + en·ΔT_s (ml:755-756) before `gcm_vert_diff_up`. It must also use the same linearisation (ml:642-661), or energy and moisture will not be consistent with the fluxes.
  - Hook it in at imp:1400-1420, which is inside `if(turb)`.
  - Land-specific evaporation (soil moisture, β-factor) belongs in `surface_flux_1d` at sf:619-681, where `flux_q`/`dedt_surf` are set. `q_surf` is currently ignored over land and forced to `q_sat` (sf:456-461).
  - A land heat capacity array is `land_sea_heat_capacity` (ml:517-561).
- **New exchange-coefficient formulation:** add a branch beside `use_frierson_mo_drag` at sf:530-540. It must return `cd_m`, `cd_t`, `cd_q`, `u_star` and `b_star`. Remember `mo_profile` at sf:547.
- **New diffusivity scheme:** add an `else if` branch in `vert_turb_driver` at :297-337 and initialise it in `vert_turb_driver_init` :649-657. Output K in m² s⁻¹ on `diff_m`/`diff_t` (interface index k = top of layer k).
- **New column tendency** (drag, heating): it must be added to `dt_*` **before** `gcm_vert_diff_down` (imp:1384) or **after** `gcm_vert_diff_up` (imp:1422). The down-sweep folds the existing `dt_tg`/`dt_q` into the implicit solve and the up-sweep overwrites them (vd:939-942). Anything added between the two calls is lost for T and q (u and v are not touched by the up-sweep).
  - New drag: add a `do_X` flag and branch to `damping_driver` (damping_driver.f90:164-361, init :369-577), modelled on `do_const_drag` :283-310. Alternatively call it next to `compute_rayleigh_bottom_drag` at imp:1301.
- **Prescribed forcing in the dry core:** add an `equilibrium_t_option` branch in `newtonian_damping` (hs_forcing.F90:559-586). For local heating, add a `local_heating_option` branch (:749-768).
- **New q-flux pattern:** add a routine to `qflux_mod` and call it from ml:418-424 (initialised once, static), or use `load_qflux`.

## 8. Gotchas

1. **Sign conventions.**
   - `flux_t`, `flux_q`, `flux_r`: positive upward.
   - `flux_u/v`: momentum flux into the atmosphere, `ρC_m|v|(u_surf − u_atm)`, so it opposes the wind.
   - `ocean_qflux`: positive warms the slab.
   - `net_surf_sw_down`, `surf_lw_down`: positive downward.
   - In `mixed_layer`, `corrected_flux` is the net **upward** energy loss (ml:676).
2. **Time-step mismatch.**
   - `surface_flux`, `gcm_vert_diff_down/up` and `Tri_surf%dtmass` use `delta_t` (= 2·dt_real under leapfrog, imp:903-907).
   - `mixed_layer` is passed `dt_real` (imp:1409) and advances the single-level `t_surf` by one forward step.
   - The coupling `ΔT_n = fn + en·ΔT_s` therefore mixes a 2Δt atmospheric increment with a 1Δt surface increment.
3. **Increments vs tendencies.** `Tri_surf%delta_t`/`delta_tr` are increments over `delt`, not rates. `vert_diff_up` divides by `delt` (vd:939).
4. **Diagnosed fluxes are explicit.** These are the pre-implicit values, not the fluxes actually applied:
   - `mixed_layer/flux_t` and `flux_lhe` (ml:763-764).
   - imp `flux_u/v` (imp:1214).
   - The implicit SH is `cp·(alpha_t + beta_t·ΔT_s)`; it is never output.
   - Several fields are sent twice. `flux_u/v` are sent twice inside the `.not.gp_surface` block (imp:1214-1215 and :1220-1221). `temp_2m`, `u_10m`, `v_10m`, `q_2m` and `rh_2m` are sent inside the block (imp:1222-1226) and again after it (imp:1232-1237). Under `gp_surface` only the second set fires, so it sends arrays that were never set.
5. **Default turbulence is MY2.5, not Frierson.** `do_mellor_yamada` defaults to `.true.` (vert_turb_driver.F90:104). The Frierson setup needs `do_mellor_yamada=.false.` and `do_diffusivity=.true.`. Under MY25 some inputs from imp are unusable:
   - `rough` is never assigned (allocated at imp:542, passed at :1340).
   - `fracland = 0` and `tdtlw = 0` are placeholders.
   - MY25's `z_pbl` is computed only if the `z_pbl` diagnostic is registered (vert_turb_driver.F90:282-294). Otherwise it stays −999, so physics depends on the diag_table.
6. **Mixed MO formulations.** `use_frierson_mo_drag` affects `mo_drag` only.
   - `mo_profile` (sf:547) and `diffusivity`'s `mo_diff` (diffusivity.F90:404,499-500) always use full `monin_obukhov_mod`.
   - Frierson's stable branch is `ln(z/z0)/(1−Ri(1−z0/z))` (frierson_monin_obukhov.F90:455-465), so drag vanishes near Ri≈1 whatever `rich_crit` is. `rich_crit` only sets the cutoff to `drag_min` at Ri ≥ 0.95·rich_crit (:326-327, :399-406).
   - The unstable branch is neutral (:428-435).
7. **Duplicate namelist names with different meanings:**
   - `land_option` in imp vs ml. They must be consistent; for example, the ml albedo and heat-capacity prefactors need ml `land_option='input'`.
   - `do_entrain` in `diffusivity_nml` (default T) vs `vert_turb_driver_nml` (default F).
   - `qflux_amp`/`qflux_width` in `mixed_layer_nml` are **never used** (ml:85-86). The active ones are in `qflux_nml`.
   - `do_simple` appears in six namelists.
8. **Damping time units differ:**
   - `hs_forcing` `ka/ks/kf`: negative = days, positive = s⁻¹.
   - `damping_driver` `trayfric`: positive = seconds, negative = days. The default 0 makes `rfactr = 1/0` when `do_rayleigh=.true.` (damping_driver.f90:415-419).
   - `rayleigh_bottom_drag` `kf_days`: days only.
9. **`gp_surface` traps.**
   - `surface_flux` is never called, so the private `surface_flux_init` never runs. `surface_flux_nml` is **never read**, and `gp_surface_flux` always uses the default `flux_heat_gp=5.7`, `diabatic_acce=1` (sf:272-273, 406, 1119-1132).
   - With `turb=.true.`, the arrays `flux_u/v` and `dtaudu_atm/dtaudv_atm` passed to `gcm_vert_diff_down` are never assigned.
   - `t_surf` is never initialised, which matters for grey schemes (warning at imp:677).
10. **Uninitialised `t_surf` without `mixed_layer_bc`.** imp only has commented-out alternatives (:1126-1136), but `surface_flux` and radiation still read `t_surf`.
11. **Cold start depends on compiler behaviour.** `mixed_layer_init` declares `t_surf` and `bucket_depth` `intent(out)` (ml:228-229). The "lowest-level T + 1 K" cold start (imp:669) works only because the final `else` branch (ml:354-357) does not assign `t_surf`.
12. **`do_sc_sst` needs `do_read_sst=.true.`** (or `specify_constant_sst`). `sst_interp` is only initialised under `do_read_sst` (ml:322-324 vs :691). The line that would have tied them is commented out (ml:314).
13. **`topo_drag` is a FATAL stub** (topo_drag.f90:62-63). `do_topo_drag=.true.` aborts at the first step.
14. **`do_local_heating=.true.` requires `hs_forcing_nml:local_heating_option`** to be `'from_file'` or `'Isidoro'`. The empty default is FATAL inside `local_heating` (hs_forcing.F90:766-767).
15. **Likely bugs in `surface_flux_1d`, retained as-is:**
    - `q_sat_2m` uses the surface `e_sat`, not `e_sat_2m`, in the default branch (sf:584).
    - The non-bucket land `dedt_surf` applies `land_humidity_prefactor` to `q_sat1` but not to `q_sat` (sf:671). The finite difference is therefore wrong when the prefactor ≠ 1.
    - `q_2m` uses the inout `q_surf` from the previous call (sf:573), which is only reset at :689.
16. **Argument aliasing.** `gcm_vert_diff_up` receives `dt_tracers(:,:,:,nsphum)` and `dt_tracers(:,:,:,:)` as two `intent(out)` dummies (imp:1422, vd:415-416).
    - This works because `sphum` has `do_vert_diff=.false.` and is skipped in the tracer loop (vd:185-187, 458).
    - Tracers that are not surface-exchanging are left unassigned in an `intent(out)` array.
17. **The q-flux is not land-masked.** `ocean_qflux` enters `corrected_flux` at every point (ml:676), so the static-file, `do_qflux` and `warmpool` patterns heat land as well. The only masking is the land/ice zeroing for a time-varying file with `update_albedo_from_ice` (ml:667-669).
18. **`evaporation=.false.` cuts the moisture flux silently.** `Tri_surf%delta_tr(q)` is not overwritten (ml:756), so the atmosphere receives no surface moisture flux, but diag `flux_lhe` still reports L·flux_q (ml:764).
19. **`hs_forcing` tracer source/sink applies to all tracers** (including `sphum` in the dry build's field_table) unless the field_table sets `tracer_sms` to `none`.
20. **`vert_turb_driver` and `gcm_vert_diff_down` use different time levels.** The driver is fed `current` u,v,t,q (imp:1342-1345), while the diffusion acts on `previous`.
21. **`sphum` and `mix_rat` cannot both be in the field_table.** `vert_diff_init` FATALs if both tracers exist (vert_diff.F90:133-135).
22. **Zero heat capacity is FATAL, and prescribed SST switches off the prognostic update.** Inside the ΔTs solve, `any(eff_heat_capacity == 0)` aborts (ml:737-740). With `do_sc_sst` (unless `specify_sst_over_ocean_only`) or `do_ape_sst`, `do_calc_eff_heat_cap` is forced `.false.` (ml:500-513), so the whole implicit update block (ml:730) is skipped and `t_surf` is simply overwritten — prescribed SST replaces the slab balance rather than supplementing it.

## 9. Graph discrepancies

> **Status (extractor updated after this section was written):** Items 1 and 2 are **fixed**: `mixed_layer_init` now resolves to the `transforms`/`spectral_dynamics` getters under `!COLUMN_MODEL`, and the kernel procedures outside any module carry no pseudo-module name. The items below record what the doc author originally observed.

- **`mixed_layer_init` grid helpers are bound to the column build only.** The graph resolves `get_deg_lat`, `get_deg_lon` and `get_surf_geopotential` to `column_grid_mod`/`column_mod` with no CPP tag. The `use` statements are inside `#ifdef COLUMN_MODEL … #else` (ml:46-54). With `--build isca` these edges disappear; the correct non-column targets (`transforms_mod::get_deg_lat`/`get_deg_lon`, `spectral_dynamics_mod::get_surf_geopotential`) are missing. (`hs_forcing_init`'s `get_grid_domain`, under a similar `#ifdef` at hs_forcing.F90:52-56, resolves to `spec_mpp_mod` in both cases and survives `--build isca`.)
- **Kernel procedures get pseudo-module names.** The external procedures in `monin_obukhov_kernel.F90` appear as `monin_obukhov_drag_1d::monin_obukhov_drag_1d`, `monin_obukhov_diff::monin_obukhov_diff` and so on. The procedure name is treated as its own module. They are not module procedures; the only real module in that file is the interface-only `monin_obukhov_inter` (:31-36). The `mo_drag_1d → monin_obukhov_drag_1d` and `mo_diff_2d_n → monin_obukhov_diff` edges themselves are correct.
- **Dead code, not a graph error.** `frierson_monin_obukhov_mod::mo_diff`, `mo_profile` and `stable_mix` have no callers. `vert_diff_mod::gcm_vert_diff`, `vert_diff` and `tr_vert_diff` (the single-sweep paths) are unused by Isca drivers. `query.py callers` correctly shows no caller.
- **No discrepancy for the main path.** Every call edge asserted in §3 (surface_flux, gp_surface_flux, compute_rayleigh_bottom_drag, damping_driver, vert_turb_driver, gcm_vert_diff_down/up, mixed_layer, local_heating, hs_forcing internals, diffusivity→mo_diff, surface_flux_1d→frierson_mo_drag/mo_drag/mo_profile/ncar_ocean_fluxes) matches `query.py`.
