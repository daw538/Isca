# Namelist index (auto-generated)

All `namelist /group/` statements. These groups are what the Python `Experiment.namelist` (f90nml) dict keys must match. Defaults are the initialisers in the module declaration (blank = set elsewhere / uninitialised).

## `&astronomy_nml` — module `astronomy_mod` (`src/shared/astronomy/astronomy.f90:166`)

| variable | type | default |
|---|---|---|
| `ecc` | real | 0.0 |
| `obliq` | real | 23.439 |
| `per` | real | 102.932 |
| `period` | integer | 0 |
| `year_ae` | integer | 1998 |
| `month_ae` | integer | 9 |
| `day_ae` | integer | 23 |
| `hour_ae` | integer | 5 |
| `minute_ae` | integer | 37 |
| `second_ae` | integer | 0 |
| `num_angles` | integer | 3600 |
| `use_mean_anom_in_rrsun_calc` | logical | .TRUE. |
| `use_old_r_inv_squared` | logical | .TRUE. |

## `&atmosphere_nml` — module `atmosphere_mod` (`src/atmos_spectral/driver/solo/atmosphere.F90:83`)

| variable | type | default |
|---|---|---|
| `idealized_moist_model` | logical | .false. |

## `&atmosphere_nml` — module `atmosphere_mod` (`src/atmos_spectral_barotropic/atmosphere.F90:110`)

| variable | type | default |
|---|---|---|
| `print_interval` | integer | 86400 |

## `&atmosphere_nml` — module `atmosphere_mod` (`src/atmos_spectral_shallow/atmosphere.F90:118`)

| variable | type | default |
|---|---|---|
| `print_interval` | integer |  |

## `&barotropic_dynamics_nml` — module `barotropic_dynamics_mod` (`src/atmos_spectral_barotropic/barotropic_dynamics.F90:150`)

| variable | type | default |
|---|---|---|
| `check_fourier_imag` | logical | .false. |
| `south_to_north` | logical | .true. |
| `triang_trunc` | logical | .true. |
| `num_lon` | integer | 256 |
| `num_lat` | integer | 128 |
| `num_fourier` | integer | 85 |
| `num_spherical` | integer | 86 |
| `fourier_inc` | integer | 1 |
| `longitude_origin` | real | 0.0 |
| `damping_option` | character(len=64) | 'resolution_dependent' |
| `damping_order` | integer | 4 |
| `damping_coeff` | real | 1.e-04 |
| `damping_coeff_r` | real | 0.0 |
| `robert_coeff` | real | 0.04 |
| `spec_tracer` | logical | .true. |
| `grid_tracer` | logical | .true. |
| `eddy_lat` | real | 45.0 |
| `eddy_width` | real | 15.0 |
| `zeta_0` | real | 8.e-05 |
| `m_0` | integer | 4 |
| `valid_range_v` | real(2) | (/-1.e3,1.e3/) |
| `initial_zonal_wind` | character(len=64) | 'two_jets' |
| `cutoff_wn` | integer | 30 |

## `&barotropic_physics_nml` — module `barotropic_physics_mod` (`src/atmos_spectral_barotropic/barotropic_physics.F90:85`)

| variable | type | default |
|---|---|---|
| `empty` | logical |  |

## `&betts_miller_nml` — module `betts_miller_mod` (`src/atmos_param/betts_miller/betts_miller.f90:53`)

| variable | type | default |
|---|---|---|
| `tau_bm` | real | 7200. |
| `rhbm` | real | .8 |
| `do_simp` | logical | .true. |
| `do_shallower` | logical | .false. |
| `do_changeqref` | logical | .false. |
| `do_envsat` | logical | .false. |
| `do_taucape` | logical | .false. |
| `capetaubm` | real | 900. |
| `tau_min` | real | 2400. |
| `buoyancy_kick` | real | 0. |

## `&cg_drag_nml` — module `cg_drag_mod` (`src/atmos_param/cg_drag/cg_drag.f90:134`)

| variable | type | default |
|---|---|---|
| `cg_drag_freq` | integer | 0 |
| `cg_drag_offset` | integer | 0 |
| `source_level_pressure` | real | 315.e+02 |
| `nk` | integer | 1 |
| `cmax` | real | 99.6 |
| `dc` | real | 1.2 |
| `bt_0` | real | .004 |
| `bt_aug` | real | .000 |
| `bt_sh` | real | -.001 |
| `bt_nh` | real | .001 |
| `bt_eq` | real | .000 |
| `bt_eq_width` | real | 4.0 |
| `calculate_ked` | logical | .false. |
| `num_diag_pts_ij` | integer | 0 |
| `num_diag_pts_latlon` | integer | 0 |
| `i_coords_gl` | integer(max_pts) | -100 |
| `j_coords_gl` | integer(max_pts) | -100 |
| `lat_coords_gl` | real(max_pts) | -999. |
| `lon_coords_gl` | real(max_pts) | -999. |
| `phi0n` | real | 30. |
| `phi0s` | real | -30. |
| `dphin` | real | 5. |
| `dphis` | real | -5. |

## `&cloud_cover_diag_nml` — module `cloud_cover_diags_mod` (`src/atmos_param/cloud_simple/cloud_cover_diags.F90:30`)

| variable | type | default |
|---|---|---|
| `overlap_assumption` | character(len=32) | 'maximum-random' |
| `cf_min` | real | 0.0 |
| `mid_cld_bottom` | real | 7.0e4 |
| `high_cld_bottom` | real | 4.0e4 |

## `&cloud_locking_nml` — module `cloud_simple_mod` (`src/atmos_param/cloud_simple/cloud_simple.F90:59`)

| variable | type | default |
|---|---|---|
| `do_cloud_locking` | logical | .false. |
| `cloud_locking_file` | character(len=256) | '' |
| `cloud_locking_field` | character(len=64) | 'cf' |

## `&cloud_simple_nml` — module `cloud_simple_mod` (`src/atmos_param/cloud_simple/cloud_simple.F90:54`)

| variable | type | default |
|---|---|---|
| `t_min` | real | -40 |
| `t_max` | real | -5 |
| `reff_liq` | real | 14.0 |
| `reff_ice` | real | 25.0 |
| `qcl_val` | real | 0.2 |
| `do_qcl_with_temp` | logical | .true. |
| `do_add_stratocumulus` | logical | .false. |
| `do_cloud_cover_diags` | logical | .true. |

## `&cloud_spookie_nml` — module `cloud_spookie_mod` (`src/atmos_param/cloud_simple/cloud_spookie.F90:55`)

| variable | type | default |
|---|---|---|
| `cca_lower_limit` | real | 0.0 |
| `spookie_protocol` | integer | 2 |
| `rhc_sfc` | real | 1.0 |
| `rhc_base` | real | 0.7 |
| `rhc_top` | real | 0.2 |
| `rh_min_top` | real | 0.9 |
| `rh_min_sfc` | real | 1.0 |
| `rh_min_base` | real | 0.8 |
| `rh_max_top` | real | 1.0 |
| `rh_max_sfc` | real | 1.0 |
| `rh_max_base` | real | 1.0 |

## `&column_grid_nml` — module `column_grid_mod` (`src/atmos_column/column_grid.F90:54`)

| variable | type | default |
|---|---|---|
| `lat_value` | real | 0.0 |
| `global_average` | logical | .false. |

## `&column_init_cond_nml` — module `column_init_cond_mod` (`src/atmos_column/column_init_cond.F90:33`)

| variable | type | default |
|---|---|---|
| `initial_temperature` | real | 264. |
| `surf_geopotential` | real | 0.0 |
| `surface_wind` | real | 5. |

## `&column_nml` — module `column_mod` (`src/atmos_column/column.F90:100`)

| variable | type | default |
|---|---|---|
| `use_virtual_temperature` | logical | .false. |
| `valid_range_t` | real(2) | (/100.,500./) |
| `lon_max` | integer | 1 |
| `lat_max` | integer | 1 |
| `num_levels` | integer | 31 |
| `print_interval` | integer(2) | (/1,0/) |
| `vert_coord_option` | character(len=64) | 'even_sigma' |
| `vert_difference_option` | character(len=64) | 'simmons_and_burridge' |
| `use_virtual_temperature` | logical | .false. |
| `reference_sea_level_press` | real | 101325. |
| `scale_heights` | real | 4. |
| `surf_res` | real | .1 |
| `p_press` | real | .1 |
| `p_sigma` | real | .3 |
| `exponent` | real | 2.5 |
| `initial_state_option` | character(len=64) | 'default' |
| `initial_sphum` | real | 0.0 |
| `graceful_shutdown` | logical | .false. |
| `raw_filter_coeff` | real | 1.0 |
| `robert_coeff` | real | 0.0 |
| `json_logging` | logical | .false. |
| `q_decrease_only` | logical | .false. |

## `&constants_nml` — module `constants_mod` (`src/shared/constants/constants.F90:283`)

| variable | type | default |
|---|---|---|
| `radius` | real | 6376.0e3 |
| `grav` | real | EARTH_GRAV (= 9.80) |
| `omega` | real | EARTH_OMEGA (= 7.2921150e-5) |
| `orbital_period` | real | EARTH_ORBITAL_PERIOD (= 365.25*SECONDS_PER_DAY) |
| `pstd` | real | 1.013250E+06 |
| `pstd_mks` | real | PSTD_MKS_EARTH (= 101325.0) |
| `rdgas` | real | EARTH_RDGAS (= 287.04) |
| `kappa` | real | EARTH_KAPPA (= 2./7.) |
| `solar_const` | real | 1368.22 |
| `earthday_multiple` | logical | .false. |
| `rotation_period` | real | -1.0 |
| `es0` | real | DEF_ES0 (= 1.0) |
| `rvgas` | real | RVGAS_WATER (= 461.50) |
| `hlv` | real | HLV_WATER (= 2.500e6) |
| `hlf` | real | HLF_WATER (= 3.34e5) |
| `tfreeze` | real | TFREEZE_WATER (= 273.16) |
| `triple_point_pres` | real | TRIPLE_POINT_PRES_WATER (= 610.78) |
| `dens_vapor` | real | DENS_H2O (= 1000.) |

## `&damping_driver_nml` — module `damping_driver_mod` (`src/atmos_param/damping_driver/damping_driver.f90:58`)

| variable | type | default |
|---|---|---|
| `trayfric` | real | 0. |
| `do_rayleigh` | logical | .false. |
| `sponge_pbottom` | real | 50. |
| `do_cg_drag` | logical | .false. |
| `do_topo_drag` | logical | .false. |
| `do_mg_drag` | logical | .false. |
| `do_conserve_energy` | logical | .false. |
| `do_const_drag` | logical | .false. |
| `const_drag_amp` | real | 3.e-04 |
| `const_drag_off` | real | 0. |

## `&diffusivity_nml` — module `diffusivity_mod` (`src/atmos_param/diffusivity/diffusivity.F90:150`)

| variable | type | default |
|---|---|---|
| `fixed_depth` | logical | .false. |
| `depth_0` | real | 5000.0 |
| `frac_inner` | real | 0.1 |
| `rich_crit_pbl` | real | 1.0 |
| `entr_ratio` | real | 0.2 |
| `parcel_buoy` | real | 2.0 |
| `znom` | real | 1000.0 |
| `free_atm_diff` | logical | .false. |
| `free_atm_skyhi_diff` | logical | .false. |
| `pbl_mcm` | logical | .false. |
| `rich_crit_diff` | real | 0.25 |
| `mix_len` | real | 30. |
| `rich_prandtl` | real | 1.00 |
| `background_m` | real | 0.0 |
| `background_t` | real | 0.0 |
| `ampns` | logical | .false. |
| `ampns_max` | real | 1.0E20 |
| `do_entrain` | logical | .true. |
| `do_simple` | logical | .false. |
| `use_pog_bug_fix` | logical | .true. |

## `&dry_convection_nml` — module `dry_convection_mod` (`src/atmos_param/dry_convection/dry_convection.f90:37`)

| variable | type | default |
|---|---|---|
| `tau` | real | 7200. |
| `gamma` | real | 1. |

## `&edt_nml` — module `edt_mod` (`src/atmos_param/edt/edt.F90:173`)

| variable | type | default |
|---|---|---|
| `sftype` | character | "z" |
| `qcminfrac` | real | 1.e-3 |
| `use_qcmin` | logical | .true. |
| `kappa` | real | 0.5 |
| `mesovar` | real | 0.02 |
| `edt_pts` | integer(2) | 0 |
| `do_gaussian_cloud` | logical | .false. |
| `n_print_levels` | integer | 14 |
| `use_extrapolated_ql` | logical | .false. |
| `min_adj_time` | real | 0.25 |
| `i_edtprt_gl` | integer (max_pts) | 0 |
| `j_edtprt_gl` | integer (max_pts) | 0 |
| `num_pts_ij` | integer | 0 |
| `num_pts_latlon` | integer | 0 |
| `lat_edtprt` | real(max_pts) | 999. |
| `lon_edtprt` | real(max_pts) | 999. |

## `&entrain_nml` — module `entrain_mod` (`src/atmos_param/entrain/entrain.F90:214`)

| variable | type | default |
|---|---|---|
| `wentrmax` | real | 0.05 |
| `parcel_buoy` | real | 1.0 |
| `frac_inner` | real | 0.1 |
| `beta_surf` | real | 0.23 |
| `ashear` | real | 25.0 |
| `beta_rad` | real | 0.23 |
| `radfmin` | real | 30. |
| `qdotmin` | real | 10. |
| `radperturb` | real | 0.3 |
| `critjump` | real | 0.3 |
| `zcldtopmax` | real | 3.e3 |
| `pr` | real | 0.75 |
| `qamin` | real | 0.3 |
| `parcel_option` | integer | 1 |
| `do_jump_exit` | logical | .true. |
| `convect_shutoff` | logical | .false. |
| `apply_entrain` | logical | .true. |
| `ent_pts` | integer(2) | 0 |
| `i_entprt_gl` | integer (max_pts) | 0 |
| `j_entprt_gl` | integer (max_pts) | 0 |
| `num_pts_ij` | integer | 0 |
| `num_pts_latlon` | integer | 0 |
| `lat_entprt` | real(max_pts) | 999. |
| `lon_entprt` | real(max_pts) | 999. |

## `&fms_io_nml` — module `fms_io_mod` (`src/shared/fms/fms_io.F90:385`)

| variable | type | default |
|---|---|---|
| `fms_netcdf_override` | logical | .true. |
| `fms_netcdf_restart` | logical | .true. |
| `threading_read` | character(len=32) | 'multi' |
| `threading_write` | character(len=32) | 'multi' |
| `fileset_write` | character(len=32) | 'multi' |
| `format` | character(len=32) | 'netcdf' |
| `read_all_pe` | logical | .TRUE. |
| `iospec_ieee32` | character(len=64) | '-N ieee_32' |
| `max_files_w` | integer | 40 |
| `max_files_r` | integer | 40 |
| `read_data_bug` | logical | .false. |
| `time_stamp_restart` | logical | .true. |
| `print_chksum` | logical | .false. |
| `show_open_namelist_file_warning` | logical | .false. |
| `debug_mask_list` | logical | .false. |
| `checksum_required` | logical | .true. |

## `&fms_nml` — module `fms_mod` (`src/shared/fms/fms.F90:291`)

| variable | type | default |
|---|---|---|
| `read_all_pe` | logical | .true. |
| `clock_grain` | character(len=16) | 'NONE' |
| `clock_flags` | character(len=16) | 'NONE' |
| `warning_level` | character(len=8) | 'warning' |
| `iospec_ieee32` | character(len=64) | '-N ieee_32' |
| `stack_size` | integer | 0 |
| `domains_stack_size` | integer | 0 |
| `print_memory_usage` | logical | .FALSE. |

## `&frierson_monin_obukhov_nml` — module `frierson_monin_obukhov_mod` (`src/atmos_param/frierson_monin_obukhov/frierson_monin_obukhov.F90:280`)

| variable | type | default |
|---|---|---|
| `rich_crit` | real | 2.0 |
| `neutral` | logical | .false. |
| `drag_min` | real | 1.e-05 |
| `relax_time` | real | 0. |
| `stable_option` | integer | 1 |
| `zeta_trans` | real | 0.5 |

## `&gaussian_topog_nml` — module `gaussian_topog_mod` (`src/shared/topography/gaussian_topog.F90:91`)

| variable | type | default |
|---|---|---|
| `height` | real(maxmts) | 0. |
| `olon` | real(maxmts) | 0. |
| `olat` | real(maxmts) | 0. |
| `wlon` | real(maxmts) | 0. |
| `wlat` | real(maxmts) | 0. |
| `rlon` | real(maxmts) | 0. |
| `rlat` | real(maxmts) | 0. |

## `&get_cal_time_nml` — module `get_cal_time_mod` (`src/shared/time_manager/get_cal_time.F90:60`)

| variable | type | default |
|---|---|---|
| `allow_calendar_conversion` | logical | .true. |

## `&horiz_interp_spherical_nml` — module `horiz_interp_spherical_mod` (`src/shared/horiz_interp/horiz_interp_spherical.F90:81`)

| variable | type | default |
|---|---|---|
| `search_method` | character(len=32) | "radial_search" |

## `&hs_forcing_nml` — module `hs_forcing_mod` (`src/atmos_param/hs_forcing/hs_forcing.F90:113`)

| variable | type | default |
|---|---|---|
| `no_forcing` | logical | .false. |
| `t_zero` | real | 315. |
| `t_strat` | real | 200. |
| `delh` | real | 60. |
| `delv` | real | 10. |
| `eps` | real | 0. |
| `sigma_b` | real | 0.7 |
| `ka` | real | -40. |
| `ks` | real | -4. |
| `kf` | real | -1. |
| `do_conserve_energy` | logical | .true. |
| `trflux` | real | 1.e-5 |
| `trsink` | real | -4. |
| `local_heating_srfamp` | real | 0.0 |
| `local_heating_xwidth` | real | 10. |
| `local_heating_ywidth` | real | 10. |
| `local_heating_xcenter` | real | 180. |
| `local_heating_ycenter` | real | 45. |
| `local_heating_vert_decay` | real | 1.e4 |
| `local_heating_option` | character(len=256) | '' |
| `local_heating_file` | character(len=256) | '' |
| `relax_to_specified_wind` | logical | .false. |
| `u_wind_file` | character(len=256) | 'u' |
| `v_wind_file` | character(len=256) | 'v' |
| `equilibrium_t_option` | character(len=256) | 'Held_Suarez' |
| `equilibrium_t_file` | character(len=256) | 'temp' |
| `p_trop` | real | 1.e4 |
| `alpha` | real | 2./7 |
| `peri_time` | real | 0.25 |
| `smaxis` | real | 1.5e6 |
| `albedo` | real | 0.3 |
| `lapse` | real | 6.5 |
| `h_a` | real | 2 |
| `tau_s` | real | 5 |
| `orbital_period` | ? |  |
| `heat_capacity` | real | 4.2e6 |
| `ml_depth` | real | 1 |
| `spinup_time` | real | 10800. |
| `stratosphere_t_option` | character(len=256) | 'extend_tp' |
| `equinox_day` | real | 0. |
| `p00` | real | 1.e5 |

## `&ic_from_external_file_nml` — module `ic_from_external_file_mod` (`src/atmos_spectral/init/ic_from_external_file.F90:60`)

| variable | type | default |
|---|---|---|
| `file_name` | character(len=128) | 'INPUT/init_cond.nc' |
| `u_name` | character(len=128) | 'u' |
| `v_name` | character(len=128) | 'v' |
| `t_name` | character(len=128) | 't' |
| `ps_name` | character(len=128) | 'ps' |

## `&idealized_moist_phys_nml` — module `idealized_moist_phys_mod` (`src/atmos_spectral/driver/solo/idealized_moist_phys.F90:166`)

| variable | type | default |
|---|---|---|
| `turb` | logical | .false. |
| `lwet_convection` | logical | .false. |
| `do_bm` | logical | .false. |
| `do_ras` | logical | .false. |
| `roughness_heat` | real | 0.05 |
| `do_cloud_simple` | logical | .false. |
| `do_cloud_spookie` | logical | .false. |
| `two_stream_gray` | logical | .true. |
| `do_rrtm_radiation` | logical | .false. |
| `do_damping` | logical | .false. |
| `mixed_layer_bc` | logical | .false. |
| `do_simple` | logical | .false. |
| `roughness_moist` | real | 0.05 |
| `roughness_mom` | real | 0.05 |
| `do_virtual` | logical | .false. |
| `land_option` | character(len=256) | 'none' |
| `land_file_name` | character(len=256) | 'INPUT/land.nc' |
| `land_field_name` | character(len=256) | 'land_mask' |
| `land_roughness_prefactor` | real | 1.0 |
| `gp_surface` | logical | .false. |
| `convection_scheme` | character(len=256) | 'unset' |
| `bucket` | logical | .false. |
| `init_bucket_depth` | real | 1000. |
| `init_bucket_depth_land` | real | 20. |
| `max_bucket_depth_land` | real | 0.15 |
| `robert_bucket` | real | 0.04 |
| `raw_bucket` | real | 0.53 |
| `do_lscale_cond` | logical | .true. |
| `do_socrates_radiation` | logical | .false. |
| `do_lcl_diffusivity_depth` | logical | .false. |
| `damping_coeff_bucket` | real | 0. |
| `finite_bucket_depth_over_land` | logical | .true. |
| `do_local_heating` | logical | .false. |

## `&interpolator_nml` — module `interpolator_mod` (`src/atmos_shared/interpolator/interpolator.F90:232`)

| variable | type | default |
|---|---|---|
| `read_all_on_init` | logical | .false. |
| `verbose` | integer | 0 |
| `interp_method` | character(len=64) | "conserve_latlon" |

## `&interpolator_nml` — module `test` (`src/atmos_shared/interpolator/interpolator.F90:3429`)

| variable | type | default |
|---|---|---|
| `src_file` | character(len=128) |  |

## `&jablonowski_2006_nml` — module `jablonowski_2006_mod` (`src/atmos_spectral/init/jablonowski_2006.F90:80`)

| variable | type | default |
|---|---|---|
| `n0` | real | .252 |
| `u0` | real | 35. |
| `nt` | real | .20 |
| `lapse` | real | .005 |
| `t0` | real | 288. |
| `up` | real | 1. |
| `lonc` | real | 20. |
| `latc` | real | 40. |
| `deltat` | real | 4.8e5 |

## `&large_scale_cloud_nml` — module `large_scale_cloud_mod` (`src/atmos_param/cloud_simple/large_scale_cloud.F90:60`)

| variable | type | default |
|---|---|---|
| `rhcsfc` | real | 0.95 |
| `rhc700` | real | 0.7 |
| `rhc200` | real | 0.3 |
| `do_fitted_rhcrit` | logical | .false. |
| `do_poly_rhcrit` | logical | .false. |
| `rhc_surf` | real | 0.8 |
| `rhc_top` | real | 0.4 |
| `n_rhc` | real | 3.1 |
| `cf_diag_formula_name` | character(len=32) | 'linear' |
| `linear_a_surf` | real | 42 |
| `linear_a_top` | real | 12 |
| `linear_power` | real | 8.5 |
| `slingo_rhc_low` | real | 0.8 |
| `slingo_rhc_mid` | real | 0.65 |
| `slingo_rhc_high` | real | 0.8 |
| `do_adjust_cld_by_omega` | logical | .false. |
| `omega_adj_threshold` | real | 0.1 |
| `adj_pres_threshold` | real | 7.0e4 |
| `do_freezedry` | logical | .false. |
| `qv_polar_val` | real | 0.003 |
| `freezedry_power` | real | 2.5 |

## `&lscale_cond_nml` — module `lscale_cond_mod` (`src/atmos_param/lscale_cond/lscale_cond.F90:60`)

| variable | type | default |
|---|---|---|
| `hc` | real | 1.00 |
| `do_evap` | logical | .false. |
| `do_simple` | logical | .false. |

## `&main_nml` — module `atmos_model` (`src/atmos_solo/atmos_model.F90:111`)

| variable | type | default |
|---|---|---|
| `current_date` | integer(6) | (/ 0, 0, 0, 0, 0, 0 /) |
| `dt_atmos` | integer | 0 |
| `days` | integer | 0 |
| `hours` | integer | 0 |
| `minutes` | integer | 0 |
| `seconds` | integer | 0 |
| `memuse_interval` | integer | 72 |
| `print_memuse` | logical | .true. |
| `atmos_nthreads` | integer | 1 |
| `calendar` | character(len=17) | '                 ' |
| `current_time` | integer(4) | (/ 0, 0, 0, 0 /) |

## `&marine_strat_cloud_nml` — module `marine_strat_cloud_mod` (`src/atmos_param/cloud_simple/marine_strat_cloud.F90:41`)

| variable | type | default |
|---|---|---|
| `sc_diag_method` | character(len=32) | 'Park_ELF' |
| `intermediate_outputs_diags` | logical | .false. |
| `dthdp_min_threshold` | real | -0.05 |
| `park_a` | real | 1.272 |
| `park_b` | real | -0.366 |

## `&mg_drag_nml` — module `mg_drag_mod` (`src/atmos_param/mg_drag/mg_drag.f90:74`)

| variable | type | default |
|---|---|---|
| `do_netcdf_restart` | logical | .true. |
| `xl_mtn` | real | 1.0e5 |
| `gmax` | real | 2.0 |
| `acoef` | real | 1.0 |
| `rho` | real | 1.13 |
| `low_lev_frac` | real | .23 |
| `do_conserve_energy` | logical | .false. |
| `do_mcm_mg_drag` | logical | .false. |
| `source_of_sgsmtn` | character(len=128) | 'input' |
| `flux_cut_level` | real | 0.0 |

## `&mixed_layer_nml` — module `mixed_layer_mod` (`src/atmos_spectral/driver/solo/mixed_layer.F90:142`)

| variable | type | default |
|---|---|---|
| `evaporation` | logical | .true. |
| `depth` | real | 40.0 |
| `qflux_amp` | real | 0.0 |
| `qflux_width` | real | 16.0 |
| `tconst` | real | 305.0 |
| `delta_t` | real | 40.0 |
| `prescribe_initial_dist` | logical | .false. |
| `albedo_value` | real | 0.06 |
| `land_depth` | real | -1. |
| `trop_depth` | real | -1. |
| `trop_cap_limit` | real | 15. |
| `heat_cap_limit` | real | 60. |
| `np_cap_factor` | real | 1. |
| `do_qflux` | logical | .false. |
| `do_warmpool` | logical | .false. |
| `albedo_choice` | integer | 1 |
| `higher_albedo` | real | 0.10 |
| `albedo_exp` | real | 2. |
| `albedo_cntr` | real | 45. |
| `albedo_wdth` | real | 10. |
| `lat_glacier` | real | 60. |
| `do_read_sst` | logical | .false. |
| `do_sc_sst` | logical | .false. |
| `sst_file` | character(len=256) |  |
| `land_option` | character(len=256) | 'none' |
| `slandlon` | real(10) | 0 |
| `slandlat` | real(10) | 0 |
| `elandlon` | real(10) | -1 |
| `elandlat` | real(10) | -1 |
| `land_h_capacity_prefactor` | real | 1.0 |
| `land_albedo_prefactor` | real | 1.0 |
| `load_qflux` | logical | .false. |
| `qflux_file_name` | character(len=256) | 'ocean_qflux' |
| `time_varying_qflux` | logical | .false. |
| `update_albedo_from_ice` | logical | .false. |
| `ice_file_name` | character(len=256) | 'siconc_clim_amip' |
| `ice_albedo_value` | real | 0.7 |
| `specify_sst_over_ocean_only` | logical | .false. |
| `ice_concentration_threshold` | real | 0.5 |
| `ice_albedo_method` | character(len=256) | 'step_function' |
| `add_latent_heat_flux_anom` | logical | .false. |
| `flux_lhe_anom_file_name` | character(len=256) | 'INPUT/flux_lhe_anom.nc' |
| `flux_lhe_anom_field_name` | character(len=256) | 'flux_lhe_anom' |
| `specify_constant_sst` | logical | .false. |
| `sst_prescribed_constant` | real | 273. |
| `do_ape_sst` | logical | .false. |
| `qflux_field_name` | character(len=256) | 'ocean_qflux' |

## `&moist_processes_nml` — module `moist_processes_mod` (`src/atmos_param/ras/moist_processes.f90:179`)

| variable | type | default |
|---|---|---|
| `do_mca` | logical | .true. |
| `do_lsc` | logical | .true. |
| `do_ras` | logical | .false. |
| `do_strat` | logical | .false. |
| `do_dryadj` | logical | .false. |
| `pdepth` | real | 150.e2 |
| `tfreeze` | real | 273.16 |
| `use_tau` | logical | .false. |
| `do_rh_clouds` | logical | .false. |
| `do_diag_clouds` | logical | .false. |
| `do_donner_deep` | logical | .false. |
| `do_cmt` | logical | .false. |
| `do_gust_cv` | logical | .false. |
| `gustmax` | real | 3. |
| `gustconst` | real | 10./86400. |
| `do_bm` | logical | .false. |
| `do_bmmass` | logical | .false. |
| `do_bmomp` | logical | .false. |
| `do_sbms` | logical | .false. |
| `use_df_stuff` | logical | .false. |

## `&monin_obukhov_nml` — module `monin_obukhov_mod` (`src/atmos_param/monin_obukhov/monin_obukhov.F90:95`)

| variable | type | default |
|---|---|---|
| `rich_crit` | real | 2.0 |
| `neutral` | logical | .false. |
| `drag_min` | real | 1.e-05 |
| `stable_option` | integer | 1 |
| `zeta_trans` | real | 0.5 |

## `&mpp_domains_nml` — module `mpp_domains_mod` (`src/shared/mpp/mpp_domains.F90:558`)

| variable | type | default |
|---|---|---|
| `debug_update_domain` | character(len=32) | "none" |
| `domain_clocks_on` | logical | .FALSE. |
| `debug_message_passing` | logical | .false. |

## `&mpp_io_nml` — module `mpp_io_mod` (`src/shared/mpp/mpp_io.F90:814`)

| variable | type | default |
|---|---|---|
| `header_buffer_val` | integer | 16384 |
| `global_field_on_root_pe` | logical | .true. |
| `io_clocks_on` | logical | .false. |
| `shuffle` | integer | 0 |
| `deflate_level` | integer | -1 |

## `&mpp_nml` — module `mpp_mod` (`src/shared/mpp/mpp.F90:1200`)

| variable | type | default |
|---|---|---|
| `etc_unit_is_stderr` | logical | .false. |
| `request_multiply` | integer | 20 |

## `&my25_turb_nml` — module `my25_turb_mod` (`src/atmos_param/my25_turb/my25_turb.F90:107`)

| variable | type | default |
|---|---|---|
| `tkemax` | real | 5.0 |
| `tkemin` | real | 0.0 |
| `init_iters` | integer | 20 |
| `akmax` | real | 1.0e4 |
| `akmin_land` | real | 5.0 |
| `akmin_sea` | real | 0.0 |
| `nk_lim` | integer | 2 |
| `el0max` | real | 1.0e6 |
| `el0min` | real | 0.0 |
| `alpha_land` | real | 0.10 |
| `alpha_sea` | real | 0.10 |
| `do_thv_stab` | logical | .true. |
| `use_old_cons` | logical | .false. |
| `kcrit` | real | 0.01 |

## `&polvani_2004_nml` — module `polvani_2004_mod` (`src/atmos_spectral/init/polvani_2004.F90:81`)

| variable | type | default |
|---|---|---|
| `h` | real | 7.340e3 |
| `z0` | real | 22.e3 |
| `delta_z0` | real | 5.e3 |
| `z1` | real | 30.e3 |
| `u0` | real | 50. |
| `perturb_amp` | real | 1.0 |

## `&polvani_2007_nml` — module `polvani_2007_mod` (`src/atmos_spectral/init/polvani_2007.F90:127`)

| variable | type | default |
|---|---|---|
| `type_of_init` | character(len=8) | 'LC1     ' |
| `t_hat` | real | 1.0 |
| `m` | integer | 6 |
| `theta_hat` | real | 45. |
| `h` | real | 7.5e3 |
| `u0` | real | 45. |
| `sigma_top` | real | .02 |
| `zt` | real | 13.e3 |
| `lapse` | real | -6.5e-3 |
| `t0` | real | 300. |
| `alpha` | real | 10. |
| `us` | real | 45. |
| `zs` | real | 1.e4 |
| `theta_s` | real | 35. |
| `delta_s` | real | 20. |

## `&qe_moist_convection_nml` — module `qe_moist_convection_mod` (`src/atmos_param/qe_moist_convection/qe_moist_convection.F90:79`)

| variable | type | default |
|---|---|---|
| `tau_bm` | real | 7200. |
| `rhbm` | real | .8 |
| `tmin` | real | 173. |
| `tmax` | real | 335. |
| `val_inc` | real | 0.01 |

## `&qflux_nml` — module `qflux_mod` (`src/atmos_param/qflux/qflux.f90:19`)

| variable | type | default |
|---|---|---|
| `qflux_amp` | real | 30. |
| `qflux_width` | real | 16. |
| `warmpool_amp` | real | 5. |
| `warmpool_width` | real | 20. |
| `warmpool_k` | integer | 1 |

## `&ras_nml` — module `ras_mod` (`src/atmos_param/ras/ras.f90:161`)

| variable | type | default |
|---|---|---|
| `fracs` | real | 0.25 |
| `rasal0` | real | 0.25 |
| `puplim` | real | 20.0E2 |
| `aratio` | real | 1.4 |
| `cufric` | logical | .false. |
| `ncrnd` | integer | 0 |
| `iseed` | integer | 123 |
| `krmin` | integer | 2 |
| `krmax` | integer | 2 |
| `botop` | logical | .true. |
| `rn_ptop` | real | 500.0E2 |
| `rn_pbot` | real | 800.0E2 |
| `rn_frac_top` | real | 1.0 |
| `rn_frac_bot` | real | 0.8 |
| `evap_on` | logical | .true. |
| `cfrac` | real | 0.05 |
| `hcevap` | real | 0.80 |
| `rh_trig` | real | 0.0 |
| `alm_min` | real | 0.0 |
| `tokioka_on` | logical | .false. |
| `tokioka_con` | real | 0.05 |
| `tokioka_plim` | real | 500.0E2 |
| `modify_pbl` | logical | .false. |
| `prevent_unreasonable` | logical | .false. |
| `ph` | real(15) |  |
| `a` | real(15) |  |

## `&rayleigh_bottom_drag_nml` — module `rayleigh_bottom_drag_mod` (`src/atmos_param/rayleigh_bottom_drag/rayleigh_bottom_drag.F90:41`)

| variable | type | default |
|---|---|---|
| `sigma_b` | real | 0.85 |
| `rc` | real | 0.84 |
| `h_lambda` | real | 100.0e3 |
| `kf_days` | real | 1. |
| `do_energy_conserv_ray` | logical | .true. |
| `variable_drag` | logical | .false. |
| `do_drag_at_surface` | logical | .true. |
| `sigma_bot` | real | ((1./3.)+0.05) |
| `sigma_mid` | real | 1./3. |
| `sigma_top` | real | ((1./3.)-0.05) |

## `&rrtm_radiation_nml` — module `rrtm_vars` (`src/atmos_param/rrtm_radiation/rrtm_radiation.F90:205`)

| variable | type | default |
|---|---|---|
| `include_secondary_gases` | logical | .false. |
| `do_read_ozone` | logical | .false. |
| `ozone_file` | character(len=256) | 'ozone' |
| `input_o3_file_is_mmr` | logical | .true. |
| `do_read_h2o` | logical | .false. |
| `h2o_file` | character(len=256) | 'h2o' |
| `convert_sphum_to_vmr` | logical | .true. |
| `ch4_val` | real(kind=rb) | 0. |
| `n2o_val` | real(kind=rb) | 0. |
| `o2_val` | real(kind=rb) | 0. |
| `cfc11_val` | real(kind=rb) | 0. |
| `cfc12_val` | real(kind=rb) | 0. |
| `cfc22_val` | real(kind=rb) | 0. |
| `ccl4_val` | real(kind=rb) | 0. |
| `do_read_radiation` | logical | .false. |
| `radiation_file` | character(len=256) | 'radiation' |
| `rad_missing_value` | real(kind=rb) | -1.e19 |
| `do_read_sw_flux` | logical | .false. |
| `sw_flux_file` | character(len=256) | 'sw_flux' |
| `do_read_lw_flux` | logical | .false. |
| `lw_flux_file` | character(len=256) | 'lw_flux' |
| `h2o_lower_limit` | real(kind=rb) | 2.e-7 |
| `temp_lower_limit` | real(kind=rb) | 100. |
| `temp_upper_limit` | real(kind=rb) | 370. |
| `co2ppmv` | real(kind=rb) | 300. |
| `do_fixed_water` | logical | .false. |
| `fixed_water` | real(kind=rb) | 2.e-06 |
| `fixed_water_pres` | real(kind=rb) | 100.e02 |
| `fixed_water_lat` | real(kind=rb) | 90. |
| `slowdown_rad` | real(kind=rb) | 1.0 |
| `store_intermediate_rad` | logical | .true. |
| `do_rad_time_avg` | logical | .true. |
| `frierson_solar_rad` | logical | .false. |
| `del_sol` | real(kind=rb) | 0.95 |
| `del_sw` | real(kind=rb) | 0.0 |
| `dt_rad` | integer(kind=im) | 0 |
| `dt_rad_avg` | integer(kind=im) | -1 |
| `lonstep` | integer(kind=im) | 1 |
| `do_zm_tracers` | logical | .false. |
| `do_zm_rad` | logical | .false. |
| `do_precip_albedo` | logical | .false. |
| `precip_albedo_mode` | character(len=14) | 'full' |
| `precip_albedo` | real(kind=rb) | 0.35 |
| `precip_lat` | real(kind=rb) | 0.0 |
| `do_read_co2` | logical | .false. |
| `co2_file` | character(len=256) | 'co2' |
| `co2_variable_name` | character(len=256) | 'co2' |
| `use_dyofyr` | logical | .false. |
| `solrad` | real(kind=rb) | 1.0 |
| `solday` | integer(kind=im) | 0 |
| `equinox_day` | real(kind=rb) | 0.75 |
| `solr_cnst` | real(kind=rb) | 1368.22 |
| `do_scm_ozone` | logical | .false. |
| `scm_ozone` | real(kind=rb)(100) | -1 |

## `&sat_vapor_pres_nml` — module `sat_vapor_pres_mod` (`src/shared/sat_vapor_pres/sat_vapor_pres.F90:551`)

| variable | type | default |
|---|---|---|
| `show_bad_value_count_by_slice` | logical | .true. |
| `show_all_bad_values` | logical | .false. |
| `use_exact_qs` | logical | .false. |
| `do_simple` | logical | .false. |
| `construct_table_wrt_liq` | logical | .false. |
| `construct_table_wrt_liq_and_ice` | logical | .false. |
| `do_not_calculate` | logical | .false. |
| `tcmin` | integer | -160 |
| `tcmax` | integer | 100 |
| `tcmin_simple` | integer | -173 |
| `tcmax_simple` | integer | 350 |

## `&shallow_conv_nml` — module `shallow_conv_mod` (`src/atmos_param/shallow_conv/shallow_conv.F90:77`)

| variable | type | default |
|---|---|---|
| `lipps` | logical | .false. |
| `ldetran` | logical | .true. |
| `theqvcr` | real | 0.0 |
| `pshalow` | real | 750.0E2 |
| `akhsc0` | real | 5.0 |
| `kctop` | integer | 3 |
| `crthum` | real | 0.85 |
| `hc` | real | 1.0 |

## `&shallow_dynamics_nml` — module `shallow_dynamics_mod` (`src/atmos_spectral_shallow/shallow_dynamics.F90:166`)

| variable | type | default |
|---|---|---|
| `check_fourier_imag` | logical | .false. |
| `south_to_north` | logical | .true. |
| `triang_trunc` | logical | .true. |
| `num_lon` | integer | 256 |
| `num_lat` | integer | 128 |
| `num_fourier` | integer | 85 |
| `num_spherical` | integer | 86 |
| `fourier_inc` | integer | 1 |
| `longitude_origin` | real | 0.0 |
| `damping_option` | character(len=64) | 'resolution_dependent' |
| `damping_order` | integer | 4 |
| `damping_coeff` | real | 1.e-04 |
| `robert_coeff` | real | 0.04 |
| `robert_coeff_tracer` | real | 0.04 |
| `h_0` | real | 3.e04 |
| `spec_tracer` | logical | .true. |
| `grid_tracer` | logical | .true. |
| `valid_range_v` | real(2) | (/-1.e3,1.e3/) |
| `cutoff_wn` | integer | 30 |
| `raw_filter_coeff` | real | 1.0 |
| `u_deep_mag` | real | 0. |
| `n_merid_deep_flow` | real | 3. |
| `u_upper_mag_init` | real | 0. |
| `lon_centre_init_cyc` | real | 0. |
| `lat_centre_init_cyc` | real | 60. |
| `lon_centre_init_acyc` | real | 180. |
| `lat_centre_init_acyc` | real | 60. |
| `init_vortex_radius_deg` | real | 5. |
| `init_vortex_vor_f` | real | 0.5 |
| `init_vortex_h_h_0` | real | 0.1 |
| `add_initial_vortex_pair` | logical | .false. |
| `add_initial_vortex_as_height` | logical | .true. |
| `initial_condition_from_input_file` | logical | .false. |
| `init_cond_file` | character(len=64) | 'init_cond_h_vor_div' |
| `input_file_div_name` | character(len=64) | 'div' |
| `input_file_height_name` | character(len=64) | 'height' |
| `input_file_vor_name` | character(len=64) | 'vor' |

## `&shallow_physics_nml` — module `shallow_physics_mod` (`src/atmos_spectral_shallow/shallow_physics.F90:97`)

| variable | type | default |
|---|---|---|
| `fric_damp_time` | real | -20.0 |
| `therm_damp_time` | real | -10.0 |
| `del_h` | real | 1.e04 |
| `h_0` | real | 3.e04 |
| `h_amp` | real | 2.e04 |
| `h_lon` | real | 90.0 |
| `h_lat` | real | 25.0 |
| `h_width` | real | 15.0 |
| `itcz_width` | real | 4.0 |
| `h_itcz` | real | 1.e05 |

## `&socrates_rad_nml` — module `socrates_config_mod` (`src/atmos_param/socrates/interface/socrates_config_mod.f90:121`)

| variable | type | default |
|---|---|---|
| `stellar_constant` | real | 1368.22 |
| `tidally_locked` | logical | .FALSE. |
| `lw_spectral_filename` | character(len=256) | 'unset' |
| `lw_hires_spectral_filename` | character(len=256) | 'unset' |
| `sw_spectral_filename` | character(len=256) | 'unset' |
| `sw_hires_spectral_filename` | character(len=256) | 'unset' |
| `socrates_hires_mode` | logical | .FALSE. |
| `input_planet_emissivity` | real(r_def) | 1.0 |
| `co2_ppmv` | real | 300. |
| `account_for_effect_of_water` | logical | .TRUE. |
| `account_for_effect_of_ozone` | logical | .TRUE. |
| `do_read_ozone` | logical | .FALSE. |
| `ozone_file_name` | character(len=256) | 'ozone' |
| `ozone_field_name` | character(len=256) | 'ozone' |
| `input_o3_file_is_mmr` | logical | .true. |
| `do_read_co2` | logical | .FALSE. |
| `co2_file_name` | character(len=256) | 'co2' |
| `co2_field_name` | character(len=256) | 'co2' |
| `input_co2_mmr` | logical | .false. |
| `solday` | integer | 0 |
| `do_rad_time_avg` | logical | .true. |
| `equinox_day` | real | 0.75 |
| `store_intermediate_rad` | logical | .true. |
| `dt_rad_avg` | integer | -1 |
| `dt_rad` | integer | 0 |
| `chunk_size` | integer | 16 |
| `co_mix_ratio` | real(r_def) | 0.0 |
| `n2o_mix_ratio` | real(r_def) | 4.945e-07 |
| `ch4_mix_ratio` | real(r_def) | 1.006e-06 |
| `n2_mix_ratio` | real(r_def) | 0.0 |
| `o2_mix_ratio` | real(r_def) | 0.2314 |
| `so2_mix_ratio` | real(r_def) | 0.0 |
| `cfc11_mix_ratio` | real(r_def) | 1.110e-09 |
| `cfc12_mix_ratio` | real(r_def) | 2.187e-09 |
| `cfc113_mix_ratio` | real(r_def) | 4.826e-10 |
| `hcfc22_mix_ratio` | real(r_def) | 6.866e-10 |
| `hfc134a_mix_ratio` | real(r_def) | 2.536e-10 |
| `inc_h2o` | logical | .TRUE. |
| `inc_co2` | logical | .TRUE. |
| `inc_co` | logical | .FALSE. |
| `inc_o3` | logical | .TRUE. |
| `inc_n2o` | logical | .FALSE. |
| `inc_n2` | logical | .FALSE. |
| `inc_ch4` | logical | .FALSE. |
| `inc_o2` | logical | .FALSE. |
| `inc_so2` | logical | .FALSE. |
| `inc_cfc11` | logical | .FALSE. |
| `inc_cfc12` | logical | .FALSE. |
| `inc_cfc113` | logical | .FALSE. |
| `inc_hcfc22` | logical | .FALSE. |
| `inc_hfc134a` | logical | .FALSE. |
| `use_pressure_interp_for_half_levels` | logical | .False. |
| `frierson_solar_rad` | logical | .FALSE. |
| `del_sol` | real | 1.4 |
| `del_sw` | real | 0.0 |
| `do_scm_ozone` | logical | .false. |
| `scm_ozone` | real(r_def)(100) | -1 |

## `&spectral_dynamics_nml` — module `spectral_dynamics_mod` (`src/atmos_spectral/model/spectral_dynamics.F90:210`)

| variable | type | default |
|---|---|---|
| `use_virtual_temperature` | logical | .false. |
| `damping_option` | character(len=64) | 'resolution_dependent' |
| `cutoff_wn` | integer | 15 |
| `damping_order` | integer | 2 |
| `damping_coeff` | real | 1.15740741e-4 |
| `damping_order_vor` | integer | -1 |
| `damping_coeff_vor` | real | -1. |
| `damping_order_div` | integer | -1 |
| `damping_coeff_div` | real | -1. |
| `do_mass_correction` | logical | .true. |
| `do_water_correction` | logical | .true. |
| `do_energy_correction` | logical | .true. |
| `vert_advect_uv` | character(len=64) | default_advect_vert (= 'second_centered') |
| `vert_advect_t` | character(len=64) | default_advect_vert (= 'second_centered') |
| `use_implicit` | logical | .true. |
| `longitude_origin` | real | 0. |
| `robert_coeff` | real | .04 |
| `alpha_implicit` | real | .5 |
| `vert_difference_option` | character(len=64) | 'simmons_and_burridge' |
| `reference_sea_level_press` | real | 101325. |
| `lon_max` | integer | 128 |
| `lat_max` | integer | 64 |
| `num_levels` | integer | 18 |
| `num_fourier` | integer | 42 |
| `num_spherical` | integer | 43 |
| `fourier_inc` | integer | 1 |
| `triang_trunc` | logical | .true. |
| `vert_coord_option` | character(len=64) | 'even_sigma' |
| `scale_heights` | real | 4. |
| `surf_res` | real | .1 |
| `p_press` | real | .1 |
| `p_sigma` | real | .3 |
| `exponent` | real | 2.5 |
| `ocean_topog_smoothing` | real | .93 |
| `initial_sphum` | real | 0.0 |
| `valid_range_t` | real(2) | (/100.,500./) |
| `eddy_sponge_coeff` | real | 0. |
| `zmu_sponge_coeff` | real | 0. |
| `zmv_sponge_coeff` | real | 0. |
| `print_interval` | integer(2) | (/1,0/) |
| `num_steps` | integer | 1 |
| `initial_state_option` | character(len=64) | 'quiescent' |
| `water_correction_limit` | real | 0.0 |
| `raw_filter_coeff` | real | 1.0 |
| `graceful_shutdown` | logical | .false. |
| `json_logging` | logical | .false. |
| `graceful_shutdown` | logical | .false. |
| `make_symmetric` | logical | .false. |
| `do_spec_tracer_filter` | logical | .false. |

## `&spectral_init_cond_nml` — module `spectral_init_cond_mod` (`src/atmos_spectral/init/spectral_init_cond.F90:74`)

| variable | type | default |
|---|---|---|
| `initial_temperature` | real | 264. |
| `topography_option` | character(len=64) | 'flat' |
| `topog_file_name` | character(len=64) | 'topography.data.nc' |
| `topog_field_name` | character(len=64) | 'zsurf' |
| `land_field_name` | character(len=256) | 'land_mask' |

## `&stable_bl_turb_nml` — module `stable_bl_turb_mod` (`src/atmos_param/stable_bl_turb/stable_bl_turb.F90:74`)

| variable | type | default |
|---|---|---|
| `akmax` | real | 1.e4 |
| `alpha` | real | 0.5 |
| `alsm` | real | 150.0 |
| `alsh` | real | 150.0 |
| `fmin` | real | 5.0e-5 |
| `hpbl_cap` | real | 1000. |
| `diff_min` | real | 0.001 |
| `ri_crit` | real | 0.2 |

## `&stirring_nml` — module `stirring_mod` (`src/atmos_spectral_barotropic/stirring.F90:80`)

| variable | type | default |
|---|---|---|
| `decay_time` | real | 2*86400 |
| `amplitude` | real | 0.0 |
| `lat0` | real | 45. |
| `lon0` | real | 180. |
| `widthy` | real | 12. |
| `widthx` | real | 45. |
| `b` | real | 0.0 |
| `do_localize` | logical | .true. |
| `n_total_forcing_max` | integer | 15 |
| `n_total_forcing_min` | integer | 9 |
| `zonal_forcing_min` | integer | 3 |
| `fixed_random_seed` | integer | -1 |

## `&surface_flux_nml` — module `surface_flux_mod` (`src/coupler/surface_flux.F90:276`)

| variable | type | default |
|---|---|---|
| `no_neg_q` | logical | .false. |
| `use_virtual_temp` | logical | .true. |
| `alt_gustiness` | logical | .false. |
| `gust_const` | real | 1.0 |
| `gust_min` | real | 0.0 |
| `old_dtaudv` | logical | .false. |
| `use_mixing_ratio` | logical | .false. |
| `ncar_ocean_flux` | logical | .false. |
| `ncar_ocean_flux_orig` | logical | .false. |
| `raoult_sat_vap` | logical | .false. |
| `do_simple` | logical | .false. |
| `land_humidity_prefactor` | real | 1.0 |
| `land_evap_prefactor` | real | 1.0 |
| `flux_heat_gp` | real | 5.7 |
| `diabatic_acce` | real | 1.0 |
| `use_actual_surface_temperatures` | logical | .true. |
| `use_frierson_mo_drag` | logical | .false. |

## `&test_axis_utils_nml` — module `test` (`src/shared/axis_utils/axis_utils.F90:816`)

| variable | type | default |
|---|---|---|
| `n_src` | integer | 0 |
| `n_dst` | integer | 0 |
| `grid_src` | real(maxsize) | 0 |
| `grid_dst` | real(maxsize) | 0 |
| `data_src` | real(maxsize) | 0 |

## `&test_diag_manager_nml` — module `test` (`src/shared/diag_manager/diag_manager.F90:3346`)

| variable | type | default |
|---|---|---|
| `layout` | integer(2) | (/0,0/) |
| `test_number` | integer | 1 |
| `nlon` | integer | 18 |
| `nlat` | integer | 18 |
| `nlev` | integer | 2 |
| `io_layout` | integer(2) | (/0,0/) |
| `numthreads` | integer | 1 |
| `dt_step` | integer | 0 |
| `months` | integer | 0 |
| `days` | integer | 0 |

## `&test_fms_io_nml` — module `fms_io_test` (`src/shared/fms/test_fms_io.F90:56`)

| variable | type | default |
|---|---|---|
| `sizex_latlon_grid` | integer | 144 |
| `sizey_latlon_grid` | integer | 90 |
| `size_cubic_grid` | integer | 48 |
| `nz` | integer | 10 |
| `nt` | integer | 2 |
| `halo` | integer | 1 |
| `num_step` | integer | 4 |
| `stackmax` | integer | 4000000 |
| `do_write` | logical | .true. |
| `layout_cubic` | integer(2) | (/0,0/) |
| `layout_latlon` | integer(2) | (/0,0/) |
| `io_layout` | integer(2) | (/0,0/) |

## `&test_horiz_interp_nml` — module `horiz_interp_test` (`src/shared/horiz_interp/horiz_interp.F90:1263`)

| variable | type | default |
|---|---|---|
| `ni_src` | integer | 360 |
| `nj_src` | integer | 180 |
| `ni_dst` | integer | 144 |
| `nj_dst` | integer | 72 |

## `&test_mpp_domains_nml` — module `test` (`src/shared/mpp/test_mpp_domains.F90:91`)

| variable | type | default |
|---|---|---|
| `nx` | integer | 128 |
| `ny` | integer | 128 |
| `nz` | integer | 40 |
| `stackmax` | integer | 4000000 |
| `debug` | logical | .FALSE. |
| `mpes` | integer | 0 |
| `check_parallel` | logical | .FALSE. |
| `whalo` | integer | 2 |
| `ehalo` | integer | 2 |
| `shalo` | integer | 2 |
| `nhalo` | integer | 2 |
| `x_cyclic_offset` | integer | 3 |
| `y_cyclic_offset` | integer | -4 |
| `warn_level` | character(len=32) | "fatal" |
| `wide_halo_x` | integer | 0 |
| `wide_halo_y` | integer | 0 |
| `nx_cubic` | integer | 0 |
| `ny_cubic` | integer | 0 |
| `test_performance` | logical | .false. |
| `test_interface` | logical | .true. |
| `num_fields` | integer | 4 |
| `do_sleep` | logical | .false. |
| `num_iter` | integer | 1 |
| `test_nest_domain` | logical | .false. |
| `tile_fine` | integer | 1 |
| `tile_coarse` | integer | 1 |
| `istart_fine` | integer | 0 |
| `iend_fine` | integer | -1 |
| `jstart_fine` | integer | 0 |
| `jend_fine` | integer | -1 |
| `istart_coarse` | integer | 0 |
| `iend_coarse` | integer | -1 |
| `jstart_coarse` | integer | 0 |
| `jend_coarse` | integer | -1 |
| `extra_halo` | integer | 0 |
| `npes_fine` | integer | 0 |
| `npes_coarse` | integer | 0 |
| `mix_2d_3d` | logical | .false. |
| `test_get_nbr` | logical | .FALSE. |
| `test_edge_update` | logical | .false. |
| `test_cubic_grid_redistribute` | logical | .false. |
| `ensemble_size` | integer |  |
| `layout_cubic` | integer(2) | (/0,0/) |
| `layout_ensemble` | integer(2) | (/0,0/) |

## `&test_mpp_io_nml` — module `test` (`src/shared/mpp/test_mpp_io.F90:59`)

| variable | type | default |
|---|---|---|
| `nx` | integer | 128 |
| `ny` | integer | 128 |
| `nz` | integer | 40 |
| `nt` | integer | 2 |
| `halo` | integer | 2 |
| `stackmax` | integer | 1500000 |
| `stackmaxd` | integer | 500000 |
| `debug` | logical | .FALSE. |
| `file` | character(len=64) | 'test' |
| `iospec` | character(len=64) | '-F cachea' |
| `ntiles_x` | integer | 1 |
| `ntiles_y` | integer | 1 |
| `layout` | integer(2) | (/0,0/) |
| `io_layout` | integer(2) | (/0,0/) |

## `&test_nml` — module `test` (`src/shared/time_manager/time_manager.F90:3473`)

| variable | type | default |
|---|---|---|
| `test1` | logical | .true. |
| `test2` | logical | .true. |
| `test3` | logical | .true. |
| `test4` | logical | .true. |
| `test5` | logical | .true. |
| `test6` | logical | .true. |
| `test7` | logical | .true. |
| `test8` | logical | .true. |
| `test9` | logical | .true. |
| `test10` | logical | .true. |
| `test11` | logical | .true. |
| `test12` | logical | .true. |
| `test13` | logical | .true. |
| `test14` | logical | .true. |
| `test15` | logical | .true. |
| `test16` | logical | .true. |
| `test17` | logical | .true. |
| `test18` | logical | .true. |
| `test19` | logical | .true. |

## `&test_time_interp_ext_nml` — module `test_time_interp_ext` (`src/shared/time_interp/time_interp_external.F90:1351`)

| variable | type | default |
|---|---|---|
| `filename` | character(len=128) |  |
| `fieldname` | character(len=128) |  |
| `ntime` | integer | 12 |
| `year0` | integer | 1991 |
| `month0` | integer | 1 |
| `day0` | integer | 1 |
| `days_inc` | integer | 31 |
| `cal_type` | character(len=12) |  |

## `&test_time_interp_nml` — module `test_time_interp` (`src/shared/time_interp/time_interp.F90:965`)

| variable | type | default |
|---|---|---|
| `timelist_len` | integer |  |

## `&time_interp_nml` — module `time_interp_mod` (`src/shared/time_interp/time_interp.F90:224`)

| variable | type | default |
|---|---|---|
| `perthlike_behavior` | logical | .FALSE. |

## `&topography_nml` — module `topography_mod` (`src/shared/topography/topography.F90:101`)

| variable | type | default |
|---|---|---|
| `topog_file` | character(len=128) | 'DATA/navy_topography.data' |
| `water_file` | character(len=128) | 'DATA/navy_pctwater.data' |

## `&transforms_nml` — module `transforms_mod` (`src/atmos_spectral/tools/transforms.F90:214`)

| variable | type | default |
|---|---|---|
| `check_fourier_imag` | logical | .false. |

## `&two_stream_gray_rad_nml` — module `two_stream_gray_rad_mod` (`src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:154`)

| variable | type | default |
|---|---|---|
| `solar_constant` | real | 1360.0 |
| `del_sol` | real | 1.4 |
| `ir_tau_eq` | real | 6.0 |
| `ir_tau_pole` | real | 1.5 |
| `odp` | real | 1.0 |
| `atm_abs` | real | 0.0 |
| `sw_diff` | real | 0.0 |
| `linear_tau` | real | 0.1 |
| `del_sw` | real | 0.0 |
| `wv_exponent` | real | 4.0 |
| `solar_exponent` | real | 4.0 |
| `do_seasonal` | logical | .false. |
| `ir_tau_co2_win` | real | 0.2150 |
| `ir_tau_wv_win1` | real | 147.11 |
| `ir_tau_wv_win2` | real | 1.0814e4 |
| `ir_tau_co2` | real | 0.1 |
| `ir_tau_wv1` | real | 23.8 |
| `ir_tau_wv2` | real | 254.0 |
| `window` | real | 0.3732 |
| `carbon_conc` | real | 360.0 |
| `rad_scheme` | character(len=32) | 'frierson' |
| `do_read_co2` | logical | .false. |
| `co2_file` | character(len=256) | 'co2' |
| `co2_variable_name` | character(len=256) | 'co2' |
| `solday` | integer | -10 |
| `equinox_day` | real | 0.75 |
| `bog_a` | real | 0.8678 |
| `bog_b` | real | 1997.9 |
| `bog_mu` | real | 1.0 |
| `use_time_average_coszen` | logical | .false. |
| `dt_rad_avg` | real | -1 |
| `diabatic_acce` | real | 1.0 |
| `titan_asymmetry_factor` | real | 0.65 |
| `titan_single_albedo` | real | 0.95 |
| `titan_albedo_surface` | real | 0.3 |
| `overwrite_net_sw_flux_with_huygens_data` | logical | .false. |
| `huygens_sw_file` | character(len=256) | 'frac_sw_huygens' |
| `huygens_sw_variable_name` | character(len=256) | 'frac_sw' |
| `huygens_sw_profile_values` | real(61) |  |

## `&vert_coordinate_nml` — module `vert_coordinate_mod` (`src/atmos_spectral/init/vert_coordinate.F90:83`)

| variable | type | default |
|---|---|---|
| `pk` | real(max_levels+1) |  |
| `bk` | real(max_levels+1) |  |

## `&vert_turb_driver_nml` — module `vert_turb_driver_mod` (`src/atmos_param/vert_turb_driver/vert_turb_driver.F90:119`)

| variable | type | default |
|---|---|---|
| `do_shallow_conv` | logical | .false. |
| `do_mellor_yamada` | logical | .true. |
| `gust_scheme` | character(len=24) | 'constant' |
| `constant_gust` | real | 1.0 |
| `use_tau` | logical | .true. |
| `do_molecular_diffusion` | logical | .false. |
| `do_stable_bl` | logical | .false. |
| `do_diffusivity` | logical | .false. |
| `do_edt` | logical | .false. |
| `do_entrain` | logical | .false. |
| `gust_factor` | real | 1.0 |
| `do_simple` | logical | .false. |

