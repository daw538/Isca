# Diagnostic field index (auto-generated)

Every `register_diag_field` / `register_static_field` call. In a diag_table (Python `DiagTable.add_field(module, name)`) the *module* is the value of the first argument (usually a `mod_name` parameter of the module listed) and the *name* is the field. `data sent` shows the Fortran expression passed to `send_data` with the same id variable.

| diag_table module | field | Fortran module | module arg | long_name | units | data sent | location |
|---|---|---|---|---|---|---|---|
| `atmosphere` | `bucket_depth` | `idealized_moist_phys_mod` | mod_name | Depth of surface reservoir | m | `bucket_depth(:,:,future)` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:733` |
| `atmosphere` | `bucket_depth_cond` | `idealized_moist_phys_mod` | mod_name | Tendency of bucket depth induced by Condensation | m/s | `depth_change_cond(:,:)` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:737` |
| `atmosphere` | `bucket_depth_conv` | `idealized_moist_phys_mod` | mod_name | Tendency of bucket depth induced by Convection | m/s | `depth_change_conv(:,:)` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:735` |
| `atmosphere` | `bucket_depth_lh` | `idealized_moist_phys_mod` | mod_name | Tendency of bucket depth induced by LH | m/s | `depth_change_lh(:,:)` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:739` |
| `atmosphere` | `bucket_diffusion` | `idealized_moist_phys_mod` | mod_name | Diffusion rate of bucket | m/s | `bucket_diffusion(:,:)/delta_t` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:741` |
| `atmosphere` | `cape` | `idealized_moist_phys_mod` | mod_name | Convective Available Potential Energy | J/kg | `cape`; `cape` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:700` |
| `atmosphere` | `cd_m` | `idealized_moist_phys_mod` | mod_name | Momentum coeff for surface fluxes | None | `drag_m` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:711` |
| `atmosphere` | `cd_q` | `idealized_moist_phys_mod` | mod_name | Sphum coeff for surface fluxes | None | `drag_q` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:713` |
| `atmosphere` | `cd_t` | `idealized_moist_phys_mod` | mod_name | Temperature coeff for surface fluxes | None | `drag_t` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:709` |
| `atmosphere` | `cin` | `idealized_moist_phys_mod` | mod_name | Convective Inhibition | J/kg | `cin`; `cin` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:702` |
| `atmosphere` | `condensation_rain` | `idealized_moist_phys_mod` | mod_name | Rain from condensation | kg/m/m/s | `rain` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:696` |
| `atmosphere` | `convection_rain` | `idealized_moist_phys_mod` | mod_name | Rain from convection | kg/m/m/s | `rain`; `rain` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:817` |
| `atmosphere` | `diss_heat_ray` | `idealized_moist_phys_mod` | mod_name | dissipated heat from Rayleigh drag | K/s | `diss_heat_ray` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:647` |
| `atmosphere` | `drag_m` | `idealized_moist_phys_mod` | mod_name | momentum drag_m from surface_flux | . | `drag_m*w_atm` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:718` |
| `atmosphere` | `drag_q` | `idealized_moist_phys_mod` | mod_name | q drag_q from surface_flux | . | `drag_q*w_atm` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:720` |
| `atmosphere` | `drag_t` | `idealized_moist_phys_mod` | mod_name | t drag_t from surface_flux | . | `drag_t*w_atm` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:719` |
| `atmosphere` | `dt_qg_condensation` | `idealized_moist_phys_mod` | mod_name | Moisture tendency from condensation | kg/kg/s | `cond_dt_qg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:692` |
| `atmosphere` | `dt_qg_convection` | `idealized_moist_phys_mod` | mod_name | Moisture tendency from convection | kg/kg/s | `conv_dt_qg`; `conv_dt_qg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:813` |
| `atmosphere` | `dt_qg_diffusion` | `idealized_moist_phys_mod` | mod_name | moisture diffusion tendency | kg/kg/s | `dt_tracers(:,:,:,nsphum) - non_diff_dt_qg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:865` |
| `atmosphere` | `dt_tg_condensation` | `idealized_moist_phys_mod` | mod_name | Temperature tendency from condensation | K/s | `cond_dt_tg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:694` |
| `atmosphere` | `dt_tg_convection` | `idealized_moist_phys_mod` | mod_name | Temperature tendency from convection | K/s | `conv_dt_tg`; `conv_dt_tg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:815` |
| `atmosphere` | `dt_tg_diffusion` | `idealized_moist_phys_mod` | mod_name | temperature diffusion tendency | K/s | `dt_tg - non_diff_dt_tg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:863` |
| `atmosphere` | `dt_ug_diffusion` | `idealized_moist_phys_mod` | mod_name | zonal wind tendency from diffusion | m/s^2 | `dt_ug - non_diff_dt_ug` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:859` |
| `atmosphere` | `dt_vg_diffusion` | `idealized_moist_phys_mod` | mod_name | meridional wind tendency from diffusion | m/s^2 | `dt_vg - non_diff_dt_vg` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:861` |
| `atmosphere` | `e_sat` | `idealized_moist_phys_mod` | mod_name | e_sat | . | `e_sat_out` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:730` |
| `atmosphere` | `flux_q_atm_part` | `idealized_moist_phys_mod` | mod_name | flux_q_atm_part | . | `flux_q_atm_part` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:724` |
| `atmosphere` | `flux_q_surf_part` | `idealized_moist_phys_mod` | mod_name | flux_q_surf_part | . | `flux_q_surf_part` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:723` |
| `atmosphere` | `flux_t_atm_part` | `idealized_moist_phys_mod` | mod_name | flux_t_atm_part | . | `flux_t_atm_part` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:728` |
| `atmosphere` | `flux_t_surf_part` | `idealized_moist_phys_mod` | mod_name | flux_t_surf_part | . | `flux_t_surf_part` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:727` |
| `atmosphere` | `flux_u` | `idealized_moist_phys_mod` | mod_name | Zonal momentum flux | Pa | `flux_u`; `flux_u` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:704` |
| `atmosphere` | `flux_v` | `idealized_moist_phys_mod` | mod_name | Meridional momentum flux | Pa | `flux_v`; `flux_v` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:706` |
| `atmosphere` | `interp_t` | `idealized_moist_phys_mod` | mod_name | temperature interp | T/s |  | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:839` |
| `atmosphere` | `precipitation` | `idealized_moist_phys_mod` | mod_name | Precipitation from resolved, parameterised and snow | kg/m/m/s | `precip` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:698` |
| `atmosphere` | `q_surf0` | `idealized_moist_phys_mod` | mod_name | q_surf0 from surface flux | . | `q_surf_out` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:722` |
| `atmosphere` | `rh` | `idealized_moist_phys_mod` | mod_name | relative humidity | percent | `RH*100.` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:869` |
| `atmosphere` | `rh_2m` | `idealized_moist_phys_mod` | mod_name | Relative humidity 2m above surface | percent | `rh_2m*1e2`; `rh_2m*1e2` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:754` |
| `atmosphere` | `rho_drag` | `idealized_moist_phys_mod` | mod_name | rho_drag from sensible heat | . | `dhdt_surf` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:721` |
| `atmosphere` | `sphum_2m` | `idealized_moist_phys_mod` | mod_name | Specific humidity 2m above surface | kg/kg | `q_2m`; `q_2m` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:752` |
| `atmosphere` | `temp_2m` | `idealized_moist_phys_mod` | mod_name | Air temperature 2m above surface | K | `temp_2m`; `temp_2m` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:745` |
| `atmosphere` | `u_10m` | `idealized_moist_phys_mod` | mod_name | Zonal wind 10m above surface | m/s | `u_10m`; `u_10m` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:747` |
| `atmosphere` | `v_10m` | `idealized_moist_phys_mod` | mod_name | Meridional wind 10m above surface | m/s | `v_10m`; `v_10m` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:749` |
| `atmosphere` | `w_atm` | `idealized_moist_phys_mod` | mod_name | Speed component of surface drag | m/s | `w_atm` | `src/atmos_spectral/driver/solo/idealized_moist_phys.F90:715` |
| `barotropic_diagnostics` | `delta_u` | `barotropic_diagnostics_mod` | mod_name | change in zonal wind | m/s | `delta_zonal_u` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:112` |
| `barotropic_diagnostics` | `eddy_vor` | `barotropic_diagnostics_mod` | mod_name | eddy vorticity | 1/s | `grid_tmp` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:111` |
| `barotropic_diagnostics` | `pv` | `barotropic_diagnostics_mod` | mod_name | absolute vorticity | 1/s | `Dyn%Grid%pv      (:,:)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:107` |
| `barotropic_diagnostics` | `stream` | `barotropic_diagnostics_mod` | mod_name | streamfunction | m^2/s | `Dyn%Grid%stream  (:,:)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:108` |
| `barotropic_diagnostics` | `tr` | `barotropic_diagnostics_mod` | mod_name | grid tracer | none | `Dyn%Grid%tr      (:,:,time_index)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:110` |
| `barotropic_diagnostics` | `trs` | `barotropic_diagnostics_mod` | mod_name | spectral tracer | none | `Dyn%Grid%trs     (:,:,time_index)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:109` |
| `barotropic_diagnostics` | `ucomp` | `barotropic_diagnostics_mod` | mod_name | u_wind | m/s | `Dyn%Grid%u       (:,:,time_index)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:104` |
| `barotropic_diagnostics` | `vcomp` | `barotropic_diagnostics_mod` | mod_name | v_wind | m/s | `Dyn%Grid%v       (:,:,time_index)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:105` |
| `barotropic_diagnostics` | `vor` | `barotropic_diagnostics_mod` | mod_name | relative vorticity | 1/s | `Dyn%Grid%vor     (:,:,time_index)` | `src/atmos_spectral_barotropic/barotropic_diagnostics.F90:106` |
| `cg_drag` | `bf_cgwd` | `cg_drag_mod` | mod_name | buoyancy frequency from cg_drag |  /s | `zbf(:,:,1:)` | `src/atmos_param/cg_drag/cg_drag.f90:462` |
| `cg_drag` | `gwfu_cgwd` | `cg_drag_mod` | mod_name | gravity wave forcing on mean zonal flow | m/s^2 | `gwfcng_x` | `src/atmos_param/cg_drag/cg_drag.f90:466` |
| `cg_drag` | `gwfv_cgwd` | `cg_drag_mod` | mod_name | gravity wave forcing on mean meridional flow | m/s^2 | `gwfcng_y` | `src/atmos_param/cg_drag/cg_drag.f90:470` |
| `cg_drag` | `kedx_cgwd` | `cg_drag_mod` | mod_name | effective eddy viscosity from cg_drag | m^2/s | `ked_gwfc_x` | `src/atmos_param/cg_drag/cg_drag.f90:474` |
| `cg_drag` | `kedy_cgwd` | `cg_drag_mod` | mod_name | effective eddy viscosity from cg_drag | m^2/s | `ked_gwfc_y` | `src/atmos_param/cg_drag/cg_drag.f90:478` |
| `climo` | `clim_type%field_name(i)` | `interpolator_mod` | 'climo' | 'climo_'//clim_type%field_name(i) | kg/kg |  | `src/atmos_shared/interpolator/interpolator.F90:1240` |
| `cloud_cover` | `high_cld_amt` | `cloud_cover_diags_mod` | mod_name | high cloud amount (%) | percent | `hgh_ca*1.0e2` | `src/atmos_param/cloud_simple/cloud_cover_diags.F90:65` |
| `cloud_cover` | `low_cld_amt` | `cloud_cover_diags_mod` | mod_name | low cloud amount (%) | percent | `low_ca*1.0e2` | `src/atmos_param/cloud_simple/cloud_cover_diags.F90:69` |
| `cloud_cover` | `mid_cld_amt` | `cloud_cover_diags_mod` | mod_name | mid cloud amount (%) | percent | `mid_ca*1.0e2` | `src/atmos_param/cloud_simple/cloud_cover_diags.F90:67` |
| `cloud_cover` | `tot_cld_amt` | `cloud_cover_diags_mod` | mod_name | total cloud amount (%) | percent | `tot_ca*1.0e2` | `src/atmos_param/cloud_simple/cloud_cover_diags.F90:63` |
| `cloud_simple` | `cf` | `cloud_simple_mod` | mod_name_cld | Cloud fraction for the simple cloud scheme | unitless: values 0-1 | `cf` | `src/atmos_param/cloud_simple/cloud_simple.F90:122` |
| `cloud_simple` | `cf` | `cloud_spookie_mod` | mod_name_cld | Cloud fraction for the simple cloud scheme | unitless: values 0-1 | `cf` | `src/atmos_param/cloud_simple/cloud_spookie.F90:95` |
| `cloud_simple` | `frac_liq` | `cloud_simple_mod` | mod_name_cld | Liquid cloud fraction (liquid, mixed-ice phase, ice) | unitless: values 0-1 | `frac_liq` | `src/atmos_param/cloud_simple/cloud_simple.F90:124` |
| `cloud_simple` | `frac_liq` | `cloud_spookie_mod` | mod_name_cld | Liquid cloud fraction (liquid, mixed-ice phase, ice) | unitless: values 0-1 | `frac_liq` | `src/atmos_param/cloud_simple/cloud_spookie.F90:99` |
| `cloud_simple` | `qcl_rad` | `cloud_simple_mod` | mod_name_cld | Specific humidity of cloud liquid | kg/kg | `qcl_rad` | `src/atmos_param/cloud_simple/cloud_simple.F90:128` |
| `cloud_simple` | `qcl_rad` | `cloud_spookie_mod` | mod_name_cld | Specific humidity of cloud liquid | kg/kg | `qcl_rad` | `src/atmos_param/cloud_simple/cloud_spookie.F90:109` |
| `cloud_simple` | `reff_rad` | `cloud_simple_mod` | mod_name_cld | Effective cloud particle radius | microns | `reff_rad` | `src/atmos_param/cloud_simple/cloud_simple.F90:126` |
| `cloud_simple` | `reff_rad` | `cloud_spookie_mod` | mod_name_cld | Effective cloud particle radius | microns | `reff_rad` | `src/atmos_param/cloud_simple/cloud_spookie.F90:104` |
| `cloud_simple` | `rh_in_cf` | `cloud_simple_mod` | mod_name_cld | RH as a percent | % | `rh_in_cf*100.` | `src/atmos_param/cloud_simple/cloud_simple.F90:130` |
| `cloud_simple` | `rh_in_cf` | `cloud_spookie_mod` | mod_name_cld | RH as a percent | % | `rh_in_cf*100.` | `src/atmos_param/cloud_simple/cloud_spookie.F90:116` |
| `cloud_simple` | `rh_min` | `cloud_spookie_mod` | mod_name_cld | RH as a percent for spookie protocol 2 | % | `rh_min*100.0` | `src/atmos_param/cloud_simple/cloud_spookie.F90:126` |
| `cloud_simple` | `simple_rhcrit` | `cloud_spookie_mod` | mod_name_cld | RH as a percent for spookie protocol 1 | % | `simple_rhcrit*100.0` | `src/atmos_param/cloud_simple/cloud_spookie.F90:121` |
| `column` | `bk` | `column_mod` | mod_name | vertical coordinate sigma values | none | `bk` | `src/atmos_column/column.F90:412` |
| `column` | `height` | `column_mod` | mod_name | geopotential height at full model levels | m | `z_full` | `src/atmos_column/column.F90:437` |
| `column` | `height_half` | `column_mod` | mod_name | geopotential height at half model levels | m | `z_half` | `src/atmos_column/column.F90:440` |
| `column` | `pk` | `column_mod` | mod_name | vertical coordinate pressure values | pascals | `pk` | `src/atmos_column/column.F90:411` |
| `column` | `pres_full` | `column_mod` | mod_name | pressure at full model levels | pascals | `p_full` | `src/atmos_column/column.F90:431` |
| `column` | `pres_half` | `column_mod` | mod_name | pressure at half model levels | pascals | `p_half` | `src/atmos_column/column.F90:434` |
| `column` | `ps` | `column_mod` | mod_name | surface pressure | pascals | `p_surf` | `src/atmos_column/column.F90:419` |
| `column` | `temp` | `column_mod` | mod_name | temperature | deg_k | `t_grid` | `src/atmos_column/column.F90:428` |
| `column` | `tname` | `column_mod` | mod_name | longname | units | `tr_grid(:,:,:,time_level,ntr)` | `src/atmos_column/column.F90:446` |
| `column` | `ucomp` | `column_mod` | mod_name | zonal wind component | m/sec | `u_grid` | `src/atmos_column/column.F90:422` |
| `column` | `vcomp` | `column_mod` | mod_name | meridional wind component | m/sec | `v_grid` | `src/atmos_column/column.F90:425` |
| `column` | `zsurf` | `column_mod` | mod_name | geopotential height at the surface | m | `surf_geopotential/grav` | `src/atmos_column/column.F90:413` |
| `damping` | `diss_heat_gwd` | `damping_driver_mod` | mod_name | Integrated dissipative heating from gravity wave drag | W/m2 | `diag2` | `src/atmos_param/damping_driver/damping_driver.f90:503` |
| `damping` | `diss_heat_rdamp` | `damping_driver_mod` | mod_name | Integrated dissipative heating from Rayleigh damping | W/m2 | `diag2` | `src/atmos_param/damping_driver/damping_driver.f90:458` |
| `damping` | `sgsmtn` | `damping_driver_mod` | mod_name | sub-grid scale topography for gravity wave drag | m | `sgsmtn` | `src/atmos_param/damping_driver/damping_driver.f90:467` |
| `damping` | `taubx` | `damping_driver_mod` | mod_name | x base flux for grav wave drag | kg/m/s2 | `taubx`; `taubx` | `src/atmos_param/damping_driver/damping_driver.f90:483` |
| `damping` | `tauby` | `damping_driver_mod` | mod_name | y base flux for grav wave drag | kg/m/s2 | `tauby`; `tauby` | `src/atmos_param/damping_driver/damping_driver.f90:488` |
| `damping` | `taus` | `damping_driver_mod` | mod_name | saturation flux for gravity wave drag | kg/m/s2 | `taus`; `taus` | `src/atmos_param/damping_driver/damping_driver.f90:493` |
| `damping` | `tdt_diss_gwd` | `damping_driver_mod` | mod_name | Dissipative heating from gravity wave drag | deg_k/s | `ttnd` | `src/atmos_param/damping_driver/damping_driver.f90:498` |
| `damping` | `tdt_diss_rdamp` | `damping_driver_mod` | mod_name | Dissipative heating from Rayleigh damping | deg_k/s | `ttnd` | `src/atmos_param/damping_driver/damping_driver.f90:453` |
| `damping` | `udt_cgwd` | `damping_driver_mod` | mod_name | u wind tendency for cg gravity wave drag | m/s2 | `utnd` | `src/atmos_param/damping_driver/damping_driver.f90:511` |
| `damping` | `udt_cnstd` | `damping_driver_mod` | mod_name | u wind tendency for constant drag | m/s2 | `utnd` | `src/atmos_param/damping_driver/damping_driver.f90:519` |
| `damping` | `udt_gwd` | `damping_driver_mod` | mod_name | u wind tendency for gravity wave drag | m/s2 | `utnd` | `src/atmos_param/damping_driver/damping_driver.f90:473` |
| `damping` | `udt_rdamp` | `damping_driver_mod` | mod_name | u wind tendency for Rayleigh damping | m/s2 | `utnd` | `src/atmos_param/damping_driver/damping_driver.f90:443` |
| `damping` | `udt_topo` | `damping_driver_mod` | mod_name | u wind tendency for topo wave drag | m/s2 | `utnd` | `src/atmos_param/damping_driver/damping_driver.f90:540` |
| `damping` | `vdt_gwd` | `damping_driver_mod` | mod_name | v wind tendency for gravity wave drag | m/s2 | `vtnd` | `src/atmos_param/damping_driver/damping_driver.f90:478` |
| `damping` | `vdt_rdamp` | `damping_driver_mod` | mod_name | v wind tendency for Rayleigh damping | m/s2 | `vtnd` | `src/atmos_param/damping_driver/damping_driver.f90:448` |
| `damping` | `vdt_topo` | `damping_driver_mod` | mod_name | v wind tendency for topo wave drag | m/s2 | `vtnd` | `src/atmos_param/damping_driver/damping_driver.f90:545` |
| `dry_convection` | `CAPE` | `dry_convection_mod` | mod_name | CAPE | J/kg | `cape` | `src/atmos_param/dry_convection/dry_convection.f90:76` |
| `dry_convection` | `CIN` | `dry_convection_mod` | mod_name | CIN | J/kg | `cin` | `src/atmos_param/dry_convection/dry_convection.f90:79` |
| `dry_convection` | `LCL` | `dry_convection_mod` | mod_name | Lifting condensation level | index | `float(lcl)` | `src/atmos_param/dry_convection/dry_convection.f90:88` |
| `dry_convection` | `LZB` | `dry_convection_mod` | mod_name | Level of zero buoyancy | index | `float(lzb)` | `src/atmos_param/dry_convection/dry_convection.f90:85` |
| `dry_convection` | `ambient_temp` | `dry_convection_mod` | mod_name | Ambient temperature | K | `tg` | `src/atmos_param/dry_convection/dry_convection.f90:98` |
| `dry_convection` | `dp` | `dry_convection_mod` | mod_name | Pressure interval | Pa | `dp` | `src/atmos_param/dry_convection/dry_convection.f90:82` |
| `dry_convection` | `dt_tg` | `dry_convection_mod` | mod_name | Temperature tendency | K/s | `dt_tg` | `src/atmos_param/dry_convection/dry_convection.f90:101` |
| `dry_convection` | `nonadj_parcel_temp` | `dry_convection_mod` | mod_name | Relaxation temperature before adjustment | K | `n_tp` | `src/atmos_param/dry_convection/dry_convection.f90:94` |
| `dry_convection` | `parcel_temp` | `dry_convection_mod` | mod_name | Relaxation temperature | K | `tp` | `src/atmos_param/dry_convection/dry_convection.f90:91` |
| `dynamics` | `EKE` | `spectral_dynamics_mod` | mod_name | J/m^2 |  | `EKE` | `src/atmos_spectral/model/spectral_dynamics.F90:1740` |
| `dynamics` | `bk` | `spectral_dynamics_mod` | mod_name | vertical coordinate sigma values | none | `bk` | `src/atmos_spectral/model/spectral_dynamics.F90:1633` |
| `dynamics` | `div` | `spectral_dynamics_mod` | mod_name | divergence | sec**-1 | `divg` | `src/atmos_spectral/model/spectral_dynamics.F90:1688` |
| `dynamics` | `height` | `spectral_dynamics_mod` | mod_name | geopotential height at full model levels | m | `z_full` | `src/atmos_spectral/model/spectral_dynamics.F90:1703` |
| `dynamics` | `height_half` | `spectral_dynamics_mod` | mod_name | geopotential height at half model levels | m | `z_half` | `src/atmos_spectral/model/spectral_dynamics.F90:1715` |
| `dynamics` | `omega` | `spectral_dynamics_mod` | mod_name | dp/dt vertical velocity | Pa/sec | `wg_full` | `src/atmos_spectral/model/spectral_dynamics.F90:1691` |
| `dynamics` | `omega_height` | `spectral_dynamics_mod` | mod_name | dp/dt * geopotential height at full model levels | m*Pa/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1712` |
| `dynamics` | `omega_sq` | `spectral_dynamics_mod` | mod_name | omega squared | (Pa/sec)**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1694` |
| `dynamics` | `omega_temp` | `spectral_dynamics_mod` | mod_name | dp/dt * temperature | Pa*K/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1673` |
| `dynamics` | `pk` | `spectral_dynamics_mod` | mod_name | vertical coordinate pressure values | pascals | `pk` | `src/atmos_spectral/model/spectral_dynamics.F90:1632` |
| `dynamics` | `pres_full` | `spectral_dynamics_mod` | mod_name | pressure at full model levels | pascals | `p_full` | `src/atmos_spectral/model/spectral_dynamics.F90:1697` |
| `dynamics` | `pres_half` | `spectral_dynamics_mod` | mod_name | pressure at half model levels | pascals | `p_half` | `src/atmos_spectral/model/spectral_dynamics.F90:1700` |
| `dynamics` | `ps` | `spectral_dynamics_mod` | mod_name | surface pressure | pascals | `p_surf` | `src/atmos_spectral/model/spectral_dynamics.F90:1640` |
| `dynamics` | `slp` | `spectral_dynamics_mod` | mod_name | sea level pressure | pascals | `slp` | `src/atmos_spectral/model/spectral_dynamics.F90:1718` |
| `dynamics` | `temp` | `spectral_dynamics_mod` | mod_name | temperature | deg_k | `t_grid` | `src/atmos_spectral/model/spectral_dynamics.F90:1679` |
| `dynamics` | `temp_sq` | `spectral_dynamics_mod` | mod_name | temperature squared | deg_k**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1682` |
| `dynamics` | `tname` | `spectral_dynamics_mod` | mod_name | longname | units | `tr_grid(:,:,:,time_level,ntr)` | `src/atmos_spectral/model/spectral_dynamics.F90:1733` |
| `dynamics` | `trim(tname)//trim('_u')` | `spectral_dynamics_mod` | mod_name | trim(longname)//trim(' x u') | trim(units)//trim(' m/s') | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1734` |
| `dynamics` | `trim(tname)//trim('_v')` | `spectral_dynamics_mod` | mod_name | trim(longname)//trim(' x v') | trim(units)//trim(' m/s') | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1735` |
| `dynamics` | `trim(tname)//trim('_w')` | `spectral_dynamics_mod` | mod_name | trim(longname)//trim(' x w') | trim(units)//trim(' m/s') | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1736` |
| `dynamics` | `ucomp` | `spectral_dynamics_mod` | mod_name | zonal wind component | m/sec | `u_grid` | `src/atmos_spectral/model/spectral_dynamics.F90:1643` |
| `dynamics` | `ucomp_height` | `spectral_dynamics_mod` | mod_name | zonal wind * geopotential height at full model levels | m**2/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1706` |
| `dynamics` | `ucomp_omega` | `spectral_dynamics_mod` | mod_name | vertical * zonal wind | m*Pa/sec**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1658` |
| `dynamics` | `ucomp_sq` | `spectral_dynamics_mod` | mod_name | zonal wind squared | (m/sec)**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1649` |
| `dynamics` | `ucomp_temp` | `spectral_dynamics_mod` | mod_name | zonal wind * temperature | m*K/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1664` |
| `dynamics` | `ucomp_vcomp` | `spectral_dynamics_mod` | mod_name | zonal wind * meridional wind | (m/sec)**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1655` |
| `dynamics` | `vcomp` | `spectral_dynamics_mod` | mod_name | meridional wind component | m/sec | `v_grid` | `src/atmos_spectral/model/spectral_dynamics.F90:1646` |
| `dynamics` | `vcomp_height` | `spectral_dynamics_mod` | mod_name | meridional wind * geopotential height at full model levels | m**2/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1709` |
| `dynamics` | `vcomp_omega` | `spectral_dynamics_mod` | mod_name | vertical * meridional wind | m*Pa/sec**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1661` |
| `dynamics` | `vcomp_sq` | `spectral_dynamics_mod` | mod_name | meridional wind squared | (m/sec)**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1652` |
| `dynamics` | `vcomp_temp` | `spectral_dynamics_mod` | mod_name | meridional wind * temperature | m*K/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1667` |
| `dynamics` | `vcomp_vor` | `spectral_dynamics_mod` | mod_name | meridional wind * vorticity | m/sec**2 | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1670` |
| `dynamics` | `vor` | `spectral_dynamics_mod` | mod_name | vorticity | sec**-1 | `vorg` | `src/atmos_spectral/model/spectral_dynamics.F90:1685` |
| `dynamics` | `vort_norm` | `spectral_dynamics_mod` | mod_name | 1/(m*sec) |  | `vort_norm` | `src/atmos_spectral/model/spectral_dynamics.F90:1739` |
| `dynamics` | `wspd` | `spectral_dynamics_mod` | mod_name | wind speed | m/sec | `worka3d` | `src/atmos_spectral/model/spectral_dynamics.F90:1676` |
| `dynamics` | `zsurf` | `spectral_dynamics_mod` | mod_name | geopotential height at the surface | m | `surf_geopotential/grav` | `src/atmos_spectral/model/spectral_dynamics.F90:1634` |
| `dynamics_every` | `'2dt_'//trim(tname)` | `every_step_diagnostics_mod` | mod_name | 'Amplitude of 2*dt wave in '//longname | units | `two_dt_tr(:,:,:,ntr)` | `src/atmos_spectral/model/every_step_diagnostics.F90:139` |
| `dynamics_every` | `2dt_ps` | `every_step_diagnostics_mod` | mod_name | Amplitude of 2*dt wave in surface pressure | pascals | `two_dt_ps` | `src/atmos_spectral/model/every_step_diagnostics.F90:133` |
| `dynamics_every` | `2dt_t` | `every_step_diagnostics_mod` | mod_name | Amplitude of 2*dt wave in temperature | deg_k | `two_dt_t` | `src/atmos_spectral/model/every_step_diagnostics.F90:136` |
| `dynamics_every` | `2dt_u` | `every_step_diagnostics_mod` | mod_name | Amplitude of 2*dt wave in zonal wind | m/sec | `two_dt_u` | `src/atmos_spectral/model/every_step_diagnostics.F90:134` |
| `dynamics_every` | `2dt_v` | `every_step_diagnostics_mod` | mod_name | Amplitude of 2*dt wave in meridional wind | m/sec | `two_dt_v` | `src/atmos_spectral/model/every_step_diagnostics.F90:135` |
| `dynamics_every` | `ps_every` | `every_step_diagnostics_mod` | mod_name | surface pressure | pascals | `p_surf` | `src/atmos_spectral/model/every_step_diagnostics.F90:106` |
| `dynamics_every` | `t_every` | `every_step_diagnostics_mod` | mod_name | temperature | deg_k | `t_grid` | `src/atmos_spectral/model/every_step_diagnostics.F90:109` |
| `dynamics_every` | `trim(tname)//'_every'` | `every_step_diagnostics_mod` | mod_name | longname | units | `tr_grid(:,:,:,time_level,ntr)` | `src/atmos_spectral/model/every_step_diagnostics.F90:115` |
| `dynamics_every` | `u_every` | `every_step_diagnostics_mod` | mod_name | zonal wind component | m/sec | `u_grid` | `src/atmos_spectral/model/every_step_diagnostics.F90:107` |
| `dynamics_every` | `v_every` | `every_step_diagnostics_mod` | mod_name | meridional wind component | m/sec | `v_grid` | `src/atmos_spectral/model/every_step_diagnostics.F90:108` |
| `edt` | `bprod` | `edt_mod` | mod_name | Buoyancy production of TKE from EDT | (meters**2)/(sec**3) | `bprod` | `src/atmos_param/edt/edt.F90:637` |
| `edt` | `diss` | `edt_mod` | mod_name | TKE dissipation from EDT | (meters**2)/(sec**3) | `diss` | `src/atmos_param/edt/edt.F90:649` |
| `edt` | `eddytau` | `edt_mod` | mod_name | large-eddy turnover time from EDT | seconds | `eddytau` | `src/atmos_param/edt/edt.F90:689` |
| `edt` | `evhc` | `edt_mod` | mod_name | Evaporative cooling enhancement factor from EDT | none | `evhc` | `src/atmos_param/edt/edt.F90:669` |
| `edt` | `fq_cv_bot` | `edt_mod` | mod_name | Frequency that the interface is at '//            'the bottom of a convective layer from EDT | none | `tmpdat` | `src/atmos_param/edt/edt.F90:608` |
| `edt` | `fq_cv_int` | `edt_mod` | mod_name | Frequency that the interface is in '//            'the interior of a convective layer from EDT | none | `tmpdat` | `src/atmos_param/edt/edt.F90:598` |
| `edt` | `fq_cv_top` | `edt_mod` | mod_name | Frequency that the interface is at '//            'the top of a convective layer from EDT | none | `tmpdat` | `src/atmos_param/edt/edt.F90:603` |
| `edt` | `fq_st` | `edt_mod` | mod_name | Frequency of stable turbulence from EDT | none | `tmpdat` | `src/atmos_param/edt/edt.F90:613` |
| `edt` | `fq_turb` | `edt_mod` | mod_name | Frequency that the layer is fully '//           'turbulent from EDT | none | `isturb` | `src/atmos_param/edt/edt.F90:617` |
| `edt` | `gh` | `edt_mod` | mod_name | Galperin stability ratio from EDT | none | `gh` | `src/atmos_param/edt/edt.F90:665` |
| `edt` | `leng` | `edt_mod` | mod_name | Turbulent Length Scale from EDT | meters | `leng` | `src/atmos_param/edt/edt.F90:633` |
| `edt` | `n2` | `edt_mod` | mod_name | Moist Vaisala Frequency from EDT | (1/sec)**2 | `n2` | `src/atmos_param/edt/edt.F90:621` |
| `edt` | `qaedt` | `edt_mod` | mod_name | statistical cloud fraction from EDT | fraction | `tmpdat(:,:,1:nlev)` | `src/atmos_param/edt/edt.F90:677` |
| `edt` | `qcedt` | `edt_mod` | mod_name | statistical cloud condensate from EDT | kg condensate/kg air | `tmpdat(:,:,1:nlev)` | `src/atmos_param/edt/edt.F90:681` |
| `edt` | `radf` | `edt_mod` | mod_name | TKE radiative forcing from EDT | (meters**2)/(sec**3) | `radf` | `src/atmos_param/edt/edt.F90:653` |
| `edt` | `ri` | `edt_mod` | mod_name | Moist Richardson number from EDT | none | `ri` | `src/atmos_param/edt/edt.F90:629` |
| `edt` | `s2` | `edt_mod` | mod_name | Shear vector magnitude squared from EDT | (1/sec)**2 | `s2` | `src/atmos_param/edt/edt.F90:625` |
| `edt` | `sh` | `edt_mod` | mod_name | Galperin heat stability coefficient from EDT | none | `sh` | `src/atmos_param/edt/edt.F90:657` |
| `edt` | `sigmas` | `edt_mod` | mod_name | Std. dev. of water perturbation from EDT | (kg water)/(kg air) | `sigmas(is:ie,js:je,:)` | `src/atmos_param/edt/edt.F90:673` |
| `edt` | `sm` | `edt_mod` | mod_name | Galperin momentum stability coefficient from EDT | none | `sm` | `src/atmos_param/edt/edt.F90:661` |
| `edt` | `sprod` | `edt_mod` | mod_name | Shear production of TKE from EDT | (meters**2)/(sec**3) | `sprod` | `src/atmos_param/edt/edt.F90:641` |
| `edt` | `tauinv` | `edt_mod` | mod_name | inverse large-eddy turnover time from EDT | 1/second | `tauinv` | `src/atmos_param/edt/edt.F90:685` |
| `edt` | `trans` | `edt_mod` | mod_name | TKE transport from EDT | (meters**2)/(sec**3) | `trans` | `src/atmos_param/edt/edt.F90:645` |
| `entrain` | `convpbl_fq` | `entrain_mod` | mod_name | Frequency of convective boundary layer | none | `convpbl` | `src/atmos_param/entrain/entrain.F90:563` |
| `entrain` | `entr_pbl_fq` | `entrain_mod` | mod_name | Frequency of surface driven entrainment turbulent layer | none | `rtmp` | `src/atmos_param/entrain/entrain.F90:567` |
| `entrain` | `entr_rad_fq` | `entrain_mod` | mod_name | Frequency of radiative driven entrainment turbulent layer | none | `rtmp` | `src/atmos_param/entrain/entrain.F90:572` |
| `entrain` | `fqinv` | `entrain_mod` | mod_name | Frequency of inversions at altitudes less than 3000 m | fraction | `fqinv` | `src/atmos_param/entrain/entrain.F90:645` |
| `entrain` | `invstr` | `entrain_mod` | mod_name | Strength of strongest inversion at altitudes less '//      'than 3000 m | K | `invstr` | `src/atmos_param/entrain/entrain.F90:640` |
| `entrain` | `k_m_entr` | `entrain_mod` | mod_name | Momentum diffusivity from entrainment module | meters squared per second | `rtmp` | `src/atmos_param/entrain/entrain.F90:630` |
| `entrain` | `k_m_troen` | `entrain_mod` | mod_name | Momentum entrainment diffusivity from PBL | meters squared per second | `rtmp` | `src/atmos_param/entrain/entrain.F90:581` |
| `entrain` | `k_rad` | `entrain_mod` | mod_name | diffusivity from cloud top radiative cooling | meters squared per second | `rtmp` | `src/atmos_param/entrain/entrain.F90:616` |
| `entrain` | `k_t_entr` | `entrain_mod` | mod_name | Heat diffusivity from entrainment module | meters squared per second | `rtmp` | `src/atmos_param/entrain/entrain.F90:625` |
| `entrain` | `k_t_troen` | `entrain_mod` | mod_name | Heat entrainment diffusivity from PBL | meters squared per second | `rtmp` | `src/atmos_param/entrain/entrain.F90:577` |
| `entrain` | `parcelkick` | `entrain_mod` | mod_name | surface parcel excess | K | `parcelkick` | `src/atmos_param/entrain/entrain.F90:549` |
| `entrain` | `radf` | `entrain_mod` | mod_name | Longwave jump in cloud top radiation | Watts/m**2 | `radf` | `src/atmos_param/entrain/entrain.F90:621` |
| `entrain` | `radpbl_fq` | `entrain_mod` | mod_name | Frequency of radiatively driven turbulent layer | none | `radpbl` | `src/atmos_param/entrain/entrain.F90:606` |
| `entrain` | `svpcp` | `entrain_mod` | mod_name | Liquid water virtual potential temperature at cloud top | K | `svpcp` | `src/atmos_param/entrain/entrain.F90:586` |
| `entrain` | `vrad` | `entrain_mod` | mod_name | radiatively driven layer velocity scale | meters per second | `vrad` | `src/atmos_param/entrain/entrain.F90:611` |
| `entrain` | `vshear` | `entrain_mod` | mod_name | surface shear driven velocity scale | meters per second | `vshear` | `src/atmos_param/entrain/entrain.F90:544` |
| `entrain` | `vsurf` | `entrain_mod` | mod_name | surface buoyancy velocity scale | meters per second | `vsurf` | `src/atmos_param/entrain/entrain.F90:539` |
| `entrain` | `wentr_pbl` | `entrain_mod` | mod_name | Entrainment velocity from surface buoyancy flux | meters per second | `wentr_pbl` | `src/atmos_param/entrain/entrain.F90:553` |
| `entrain` | `wentr_rad` | `entrain_mod` | mod_name | Entrainment velocity from cloud top radiative cooling | meters per second | `wentr_rad` | `src/atmos_param/entrain/entrain.F90:558` |
| `entrain` | `zinv` | `entrain_mod` | mod_name | Altitude of strongest inversion at altitudes less '//      'than 3000 m | m | `zinv` | `src/atmos_param/entrain/entrain.F90:635` |
| `entrain` | `zradbase` | `entrain_mod` | mod_name | base of radiatively driven well-mixed layer | m | `zradbase` | `src/atmos_param/entrain/entrain.F90:591` |
| `entrain` | `zradml` | `entrain_mod` | mod_name | depth of radiatively driven well-mixed layer | m | `zradml` | `src/atmos_param/entrain/entrain.F90:601` |
| `entrain` | `zradtop` | `entrain_mod` | mod_name | top of radiatively driven well-mixed layer | m | `zradtop` | `src/atmos_param/entrain/entrain.F90:596` |
| `entrain` | `zsml` | `entrain_mod` | mod_name | depth of surface well-mixed layer | meters | `zsml` | `src/atmos_param/entrain/entrain.F90:535` |
| `hs_forcing` | `diss_heat_rdamp` | `hs_forcing_mod` | mod_name | Vertically integrated dissipative heating from Rayleigh damping (W/m2) | W/m2 | `diss_heat` | `src/atmos_param/hs_forcing/hs_forcing.F90:450` |
| `hs_forcing` | `h_trop` | `hs_forcing_mod` | mod_name | tropopause height (km) | km | `h_trop` | `src/atmos_param/hs_forcing/hs_forcing.F90:418` |
| `hs_forcing` | `local_heating` | `hs_forcing_mod` | mod_name | Local heating (deg/sec) | deg/sec | `tdt` | `src/atmos_param/hs_forcing/hs_forcing.F90:432` |
| `hs_forcing` | `tdt` | `hs_forcing_mod` | mod_name | Total heating: newtonian damping + local heating (deg/sec) | deg/sec | `tdt` | `src/atmos_param/hs_forcing/hs_forcing.F90:427` |
| `hs_forcing` | `tdt_diss_rdamp` | `hs_forcing_mod` | mod_name | Dissipative heating from Rayleigh damping (deg/sec) | deg/sec | `ttnd` | `src/atmos_param/hs_forcing/hs_forcing.F90:446` |
| `hs_forcing` | `tdt_ndamp` | `hs_forcing_mod` | mod_name | Heating due to newtonian damping (deg/sec) | deg/sec | `ttnd` | `src/atmos_param/hs_forcing/hs_forcing.F90:423` |
| `hs_forcing` | `teq` | `hs_forcing_mod` | mod_name | equilibrium temperature (deg K) | deg_K | `teq` | `src/atmos_param/hs_forcing/hs_forcing.F90:413` |
| `hs_forcing` | `udt_rdamp` | `hs_forcing_mod` | mod_name | zonal wind tendency due to rayleigh damping (m/s2) | m/s2 | `utnd` | `src/atmos_param/hs_forcing/hs_forcing.F90:437` |
| `hs_forcing` | `vdt_rdamp` | `hs_forcing_mod` | mod_name | meridional wind tendency due to rayleigh damping (m/s2) | m/s2 | `vtnd` | `src/atmos_param/hs_forcing/hs_forcing.F90:441` |
| `interp` | `colaer` | `test` | 'interp' | column_aerosol_clim | kg/m2 | `col_data(iscomp:iecomp,jscomp:jecomp)` | `src/atmos_shared/interpolator/interpolator.F90:3532` |
| `interp` | `colozone` | `test` | 'interp' | column_ozone_clim | kg/m2 | `col_data(:,:)` | `src/atmos_shared/interpolator/interpolator.F90:3527` |
| `interp` | `ozone` | `test` | 'interp' | interpolated_ozone_clim | kg/kg | `model_data(iscomp:iecomp,jscomp:jecomp,:)` | `src/atmos_shared/interpolator/interpolator.F90:3525` |
| `jablonowski_2006` | `basic_flow` | `jablonowski_2006_mod` | 'jablonowski_2006' | initial zonal wind | m/sec | `basic_flow` | `src/atmos_spectral/init/jablonowski_2006.F90:205` |
| `jablonowski_2006` | `basic_temp` | `jablonowski_2006_mod` | 'jablonowski_2006' | initial basic_temp | K | `basic_temp` | `src/atmos_spectral/init/jablonowski_2006.F90:206` |
| `jablonowski_2006` | `perturbation` | `jablonowski_2006_mod` | 'jablonowski_2006' | initial perturbation | m/sec | `perturbation` | `src/atmos_spectral/init/jablonowski_2006.F90:208` |
| `jablonowski_2006` | `pot_temp` | `jablonowski_2006_mod` | 'jablonowski_2006' | initial potential temp | K | `pot_temp` | `src/atmos_spectral/init/jablonowski_2006.F90:207` |
| `ls_cloud` | `rhcrit` | `large_scale_cloud_mod` | mod_name | critical relative humidity | % | `rhcrit*100.0` | `src/atmos_param/cloud_simple/large_scale_cloud.F90:135` |
| `mixed_layer` | `albedo` | `mixed_layer_mod` | mod_name | surface albedo | none | `albedo`; `albedo_inout` | `src/atmos_spectral/driver/solo/mixed_layer.F90:377` |
| `mixed_layer` | `delta_t_surf` | `mixed_layer_mod` | mod_name | change in sst | K | `delta_t_surf` | `src/atmos_spectral/driver/solo/mixed_layer.F90:374` |
| `mixed_layer` | `flux_lhe` | `mixed_layer_mod` | mod_name | latent heat flux up at surface | watts/m2 | `HLV * flux_q_total` | `src/atmos_spectral/driver/solo/mixed_layer.F90:368` |
| `mixed_layer` | `flux_oceanq` | `mixed_layer_mod` | mod_name | oceanic Q-flux | watts/m2 | `ocean_qflux` | `src/atmos_spectral/driver/solo/mixed_layer.F90:370` |
| `mixed_layer` | `flux_t` | `mixed_layer_mod` | mod_name | sensible heat flux up at surface | watts/m2 | `flux_t` | `src/atmos_spectral/driver/solo/mixed_layer.F90:366` |
| `mixed_layer` | `ice_conc` | `mixed_layer_mod` | mod_name | ice_concentration | none | `ice_concentration`; `ice_concentration` | `src/atmos_spectral/driver/solo/mixed_layer.F90:379` |
| `mixed_layer` | `ml_heat_cap` | `mixed_layer_mod` | mod_name | mixed layer heat capacity | joules/m^2/deg C | `land_sea_heat_capacity` | `src/atmos_spectral/driver/solo/mixed_layer.F90:372` |
| `mixed_layer` | `t_surf` | `mixed_layer_mod` | mod_name | surface temperature | K | `t_surf` | `src/atmos_spectral/driver/solo/mixed_layer.F90:364` |
| `moist` | `AWP` | `moist_processes_mod` | mod_name | Column integrated cloud mass  | kg/m2 | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2683` |
| `moist` | `IWP` | `moist_processes_mod` | mod_name | Ice water path | kg/m2 | `iwp` | `src/atmos_param/ras/moist_processes.f90:2679` |
| `moist` | `LWP` | `moist_processes_mod` | mod_name | Liquid water path | kg/m2 | `lwp` | `src/atmos_param/ras/moist_processes.f90:2675` |
| `moist` | `TRIM(tracer_name)` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units) | `tracer(:,:,:,n)` | `src/atmos_param/ras/moist_processes.f90:2794` |
| `moist` | `TRIM(tracer_name)//'_col'` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units) | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2801` |
| `moist` | `TRIM(tracer_name)//'_donmca'` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units)//'/s' |  | `src/atmos_param/ras/moist_processes.f90:2824` |
| `moist` | `TRIM(tracer_name)//'_donmca_col'` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units)//'/s' |  | `src/atmos_param/ras/moist_processes.f90:2833` |
| `moist` | `TRIM(tracer_name)//'dt_conv'` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units)//'/s' | `tracertnd(:,:,:,n)` | `src/atmos_param/ras/moist_processes.f90:2776` |
| `moist` | `TRIM(tracer_name)//'dt_conv_col'` | `moist_processes_mod` | mod_name | trim(diaglname) | TRIM(tracer_units)//'/s' | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2785` |
| `moist` | `WVP` | `moist_processes_mod` | mod_name | Column integrated water vapor | kg/m2 | `wvp` | `src/atmos_param/ras/moist_processes.f90:2669` |
| `moist` | `bmflag` | `moist_processes_mod` | mod_name | Betts-Miller flag | no units | `bmflag` | `src/atmos_param/ras/moist_processes.f90:2454` |
| `moist` | `cape` | `moist_processes_mod` | mod_name | Convectively available potential energy | J/Kg | `cape` | `src/atmos_param/ras/moist_processes.f90:2657` |
| `moist` | `capeflag` | `moist_processes_mod` | mod_name | Flag: why CAPE is zero | no units | `capeflag` | `src/atmos_param/ras/moist_processes.f90:2473` |
| `moist` | `cin` | `moist_processes_mod` | mod_name | Convective inhibition | J/Kg | `cin` | `src/atmos_param/ras/moist_processes.f90:2661` |
| `moist` | `entrop_ls` | `moist_processes_mod` | mod_name | Entropy tendency from large-scale cond | 1/s | `entrop_ls` | `src/atmos_param/ras/moist_processes.f90:2562` |
| `moist` | `gust_conv` | `moist_processes_mod` | mod_name | Gustiness from deep convection  | m/s | `gust_cv` | `src/atmos_param/ras/moist_processes.f90:2525` |
| `moist` | `invtau_q_relaxation` | `moist_processes_mod` | mod_name | Inverse humidity relaxation time | 1/s | `invtau_q_relaxation` | `src/atmos_param/ras/moist_processes.f90:2488` |
| `moist` | `invtau_t_relaxation` | `moist_processes_mod` | mod_name | Inverse temperature relaxation time | 1/s | `invtau_t_relaxation` | `src/atmos_param/ras/moist_processes.f90:2492` |
| `moist` | `invtaubmq` | `moist_processes_mod` | mod_name | Inverse humidity relaxation time | 1/s | `invtaubmq` | `src/atmos_param/ras/moist_processes.f90:2469` |
| `moist` | `invtaubmt` | `moist_processes_mod` | mod_name | Inverse temperature relaxation time | 1/s | `invtaubmt` | `src/atmos_param/ras/moist_processes.f90:2465` |
| `moist` | `klzbs` | `moist_processes_mod` | mod_name | klzb | no units | `klzbs` | `src/atmos_param/ras/moist_processes.f90:2458` |
| `moist` | `massflux` | `moist_processes_mod` | mod_name | Massflux implied by temperature adjustment | m/s | `massflux` | `src/atmos_param/ras/moist_processes.f90:2480` |
| `moist` | `mc_donner` | `moist_processes_mod` | mod_name | Net Mass Flux from donner | kg/m2/s | `mc_donner` | `src/atmos_param/ras/moist_processes.f90:2746` |
| `moist` | `mc_full` | `moist_processes_mod` | mod_name | Net Mass Flux from donner deep plus RAS | kg/m2/s | `mc_full` | `src/atmos_param/ras/moist_processes.f90:2597` |
| `moist` | `prc_deep_donner` | `moist_processes_mod` | mod_name |  total precip rate - deep portion | kg/m2/s | `rain+snow` | `src/atmos_param/ras/moist_processes.f90:2726` |
| `moist` | `prc_mca_donner` | `moist_processes_mod` | mod_name |  total precip rate - mca  portion | kg/m2/s | `rain+snow` | `src/atmos_param/ras/moist_processes.f90:2731` |
| `moist` | `prec_conv` | `moist_processes_mod` | mod_name | Precipitation rate | kg/m2/s | `rain+snow` | `src/atmos_param/ras/moist_processes.f90:2517` |
| `moist` | `prec_ls` | `moist_processes_mod` | mod_name | Precipitation rate from large-scale cond | kg/m2/s | `rain+snow` | `src/atmos_param/ras/moist_processes.f90:2577` |
| `moist` | `precip` | `moist_processes_mod` | mod_name | Total precipitation rate | kg/m2/s | `precip` | `src/atmos_param/ras/moist_processes.f90:2665` |
| `moist` | `q_conv_col` | `moist_processes_mod` | mod_name | Water vapor path tendency | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2509` |
| `moist` | `q_ls_col` | `moist_processes_mod` | mod_name | Water vapor path tendency from large-scale cond | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2585` |
| `moist` | `qa_conv_col` | `moist_processes_mod` | mod_name | Cloud mass tendency from donner_deep | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2554` |
| `moist` | `qa_ls_col` | `moist_processes_mod` | mod_name | Cloud mass tendency from strat cloud | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2651` |
| `moist` | `qadt_conv` | `moist_processes_mod` | mod_name | Cloud fraction tendency from donner_deep | 1/sec | `tracertnd(:,:,:,nqa)` | `src/atmos_param/ras/moist_processes.f90:2541` |
| `moist` | `qadt_ls` | `moist_processes_mod` | mod_name | Cloud fraction tendency from strat cloud | 1/sec | `tracertnd(:,:,:,nqa)` | `src/atmos_param/ras/moist_processes.f90:2638` |
| `moist` | `qdt_conv` | `moist_processes_mod` | mod_name | Spec humidity tendency | kg/kg/s | `qtnd` | `src/atmos_param/ras/moist_processes.f90:2504` |
| `moist` | `qdt_deep_donner` | `moist_processes_mod` | mod_name |  moistening rate - deep portion | kg/kg/s | `qtnd` | `src/atmos_param/ras/moist_processes.f90:2716` |
| `moist` | `qdt_ls` | `moist_processes_mod` | mod_name | Spec humidity tendency from large-scale cond | kg/kg/s | `qtnd` | `src/atmos_param/ras/moist_processes.f90:2572` |
| `moist` | `qdt_mca_donner` | `moist_processes_mod` | mod_name |  moistening rate - mca  portion | kg/kg/s | `qtnd` | `src/atmos_param/ras/moist_processes.f90:2721` |
| `moist` | `qi_conv_col` | `moist_processes_mod` | mod_name | Ice water path tendency from donner_deep | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2550` |
| `moist` | `qi_ls_col` | `moist_processes_mod` | mod_name | Ice water path tendency from strat cloud | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2647` |
| `moist` | `qidt_conv` | `moist_processes_mod` | mod_name | Ice water tendency from donner_deep | kg/kg/s | `tracertnd(:,:,:,nqi)` | `src/atmos_param/ras/moist_processes.f90:2536` |
| `moist` | `qidt_ls` | `moist_processes_mod` | mod_name | Ice water tendency from strat cloud | kg/kg/s | `tracertnd(:,:,:,nqi)` | `src/atmos_param/ras/moist_processes.f90:2633` |
| `moist` | `ql_conv_col` | `moist_processes_mod` | mod_name | Liquid water path tendency from donner_deep | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2546` |
| `moist` | `ql_ls_col` | `moist_processes_mod` | mod_name | Liquid water path tendency from strat cloud | kg/m2/s | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2643` |
| `moist` | `qldt_conv` | `moist_processes_mod` | mod_name | Liquid water tendency from donner_deep | kg/kg/s | `tracertnd(:,:,:,nql)` | `src/atmos_param/ras/moist_processes.f90:2531` |
| `moist` | `qldt_ls` | `moist_processes_mod` | mod_name | Liquid water tendency from strat cloud | kg/kg/s | `tracertnd(:,:,:,nql)` | `src/atmos_param/ras/moist_processes.f90:2628` |
| `moist` | `qref` | `moist_processes_mod` | mod_name | Adjustment reference specific humidity profile | kg/kg | `q_ref` | `src/atmos_param/ras/moist_processes.f90:2446` |
| `moist` | `rh` | `moist_processes_mod` | mod_name | relative humidity | percent | `RH*100.` | `src/atmos_param/ras/moist_processes.f90:2694` |
| `moist` | `rhsurf` | `moist_processes_mod` | mod_name | Surface relative humidity | percent | `RH(:,:,kx)*100.` | `src/atmos_param/ras/moist_processes.f90:2699` |
| `moist` | `snow_conv` | `moist_processes_mod` | mod_name | Frozen precip rate | kg/m2/s | `snow` | `src/atmos_param/ras/moist_processes.f90:2521` |
| `moist` | `snow_deep_donner` | `moist_processes_mod` | mod_name |  frozen precip rate - deep portion | kg/m2/s | `snow` | `src/atmos_param/ras/moist_processes.f90:2736` |
| `moist` | `snow_ls` | `moist_processes_mod` | mod_name | Frozen precip rate from large-scale cond | kg/m2/s | `snow` | `src/atmos_param/ras/moist_processes.f90:2581` |
| `moist` | `snow_mca_donner` | `moist_processes_mod` | mod_name |  frozen precip rate -  mca portion | kg/m2/s | `snow` | `src/atmos_param/ras/moist_processes.f90:2741` |
| `moist` | `t_conv_col` | `moist_processes_mod` | mod_name | Column static energy tendency | W/m2 | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2513` |
| `moist` | `t_ls_col` | `moist_processes_mod` | mod_name | Column static energy tendency from large-scale cond | W/m2 | `tempdiag` | `src/atmos_param/ras/moist_processes.f90:2589` |
| `moist` | `tdt_conv` | `moist_processes_mod` | mod_name | Temperature tendency | deg_K/s | `ttnd` | `src/atmos_param/ras/moist_processes.f90:2499` |
| `moist` | `tdt_dadj` | `moist_processes_mod` | mod_name | Temperature tendency from dry conv adj | deg_K/s | `ttnd` | `src/atmos_param/ras/moist_processes.f90:2689` |
| `moist` | `tdt_deep_donner` | `moist_processes_mod` | mod_name |  heating rate - deep portion | deg K/s | `ttnd` | `src/atmos_param/ras/moist_processes.f90:2706` |
| `moist` | `tdt_ls` | `moist_processes_mod` | mod_name | Temperature tendency from large-scale cond | deg_K/s | `ttnd` | `src/atmos_param/ras/moist_processes.f90:2567` |
| `moist` | `tdt_mca_donner` | `moist_processes_mod` | mod_name |  heating rate - mca  portion | deg K/s | `ttnd` | `src/atmos_param/ras/moist_processes.f90:2711` |
| `moist` | `tref` | `moist_processes_mod` | mod_name | Adjustment reference temperature profile | K | `t_ref` | `src/atmos_param/ras/moist_processes.f90:2450` |
| `polvani_2004` | `basic_flow` | `polvani_2004_mod` | 'polvani_2004' | initial zonal wind | m/sec | `basic_flow` | `src/atmos_spectral/init/polvani_2004.F90:256` |
| `polvani_2004` | `basic_temp` | `polvani_2004_mod` | 'polvani_2004' | initial basic_temp | K | `basic_temp` | `src/atmos_spectral/init/polvani_2004.F90:258` |
| `polvani_2004` | `perturbation` | `polvani_2004_mod` | 'polvani_2004' | initial temperature perturbation | K | `perturbation` | `src/atmos_spectral/init/polvani_2004.F90:260` |
| `polvani_2004` | `pot_temp` | `polvani_2004_mod` | 'polvani_2004' | initial potential basic_temp | K | `pot_temp` | `src/atmos_spectral/init/polvani_2004.F90:259` |
| `polvani_2004` | `term1_eq10` | `polvani_2004_mod` | 'polvani_2004' | first term of equation 10 | K | `term1_eq10` | `src/atmos_spectral/init/polvani_2004.F90:257` |
| `polvani_2007` | `'initial_'//p2007_tr_name(ntr)` | `polvani_2007_mod` | mod_name | p2007_tr_longname(ntr) | none | `p2007_tr(:,:,ntr)` | `src/atmos_spectral/init/polvani_2007.F90:710` |
| `polvani_2007` | `LC1_pot_temp` | `polvani_2007_mod` | mod_name | initial LC1 potential temperature | K | `LC1_pot_t` | `src/atmos_spectral/init/polvani_2007.F90:225` |
| `polvani_2007` | `LC1_temperature` | `polvani_2007_mod` | mod_name | initial LC1 temperature | K | `LC1_t` | `src/atmos_spectral/init/polvani_2007.F90:224` |
| `polvani_2007` | `LC1_zonal_wind` | `polvani_2007_mod` | mod_name | initial LC1 zonal wind | m/sec | `LC1_u` | `src/atmos_spectral/init/polvani_2007.F90:223` |
| `polvani_2007` | `LC2_Pstar` | `polvani_2007_mod` | mod_name | initial surface pressure | hPa | `LC2_psurf` | `src/atmos_spectral/init/polvani_2007.F90:232` |
| `polvani_2007` | `LC2_Tstar` | `polvani_2007_mod` | mod_name | initial surface temperature | K | `LC2_Tstar` | `src/atmos_spectral/init/polvani_2007.F90:233` |
| `polvani_2007` | `LC2_U1star` | `polvani_2007_mod` | mod_name | initial surface LC1 wind | m/sec | `LC2_U1star` | `src/atmos_spectral/init/polvani_2007.F90:234` |
| `polvani_2007` | `LC2_U2star` | `polvani_2007_mod` | mod_name | initial surface LC2 wind | m/sec | `LC2_U2star` | `src/atmos_spectral/init/polvani_2007.F90:235` |
| `polvani_2007` | `LC2_Ustar` | `polvani_2007_mod` | mod_name | initial surface wind | m/sec | `LC2_Ustar` | `src/atmos_spectral/init/polvani_2007.F90:236` |
| `polvani_2007` | `LC2_lapse00` | `polvani_2007_mod` | mod_name | initial surface lapse rate | K/m | `LC2_lapse00` | `src/atmos_spectral/init/polvani_2007.F90:237` |
| `polvani_2007` | `LC2_pot_temp` | `polvani_2007_mod` | mod_name | initial LC2 potential temperature | K | `LC2_pot_t` | `src/atmos_spectral/init/polvani_2007.F90:230` |
| `polvani_2007` | `LC2_temperature` | `polvani_2007_mod` | mod_name | initial LC2 temperature | K | `LC2_t` | `src/atmos_spectral/init/polvani_2007.F90:229` |
| `polvani_2007` | `LC2_zonal_wind` | `polvani_2007_mod` | mod_name | initial LC2 zonal wind | m/sec | `LC2_u` | `src/atmos_spectral/init/polvani_2007.F90:228` |
| `polvani_2007` | `Tss` | `polvani_2007_mod` | mod_name | Tss temperature | K | `Tss` | `src/atmos_spectral/init/polvani_2007.F90:226` |
| `polvani_2007` | `Uss` | `polvani_2007_mod` | mod_name | Uss zonal wind | m/sec | `Uss` | `src/atmos_spectral/init/polvani_2007.F90:227` |
| `polvani_2007` | `perturbation` | `polvani_2007_mod` | mod_name | initial temperature perturbation | K | `perturbation` | `src/atmos_spectral/init/polvani_2007.F90:231` |
| `ras` | `mc` | `ras_mod` | mod_name | Cumulus Mass Flux from RAS | kg/m2/s | `mc0` | `src/atmos_param/ras/ras.f90:374` |
| `ras` | `pcldb` | `ras_mod` | mod_name | Pressure at cloud base from RAS | hPa | `pcldb0` | `src/atmos_param/ras/ras.f90:341` |
| `ras` | `prec_conv` | `ras_mod` | mod_name | Precipitation rate from RAS | kg/m2/s | `(rain0+snow0)` | `src/atmos_param/ras/ras.f90:357` |
| `ras` | `prec_conv_3d` | `ras_mod` | mod_name | 3D Precipitation rate from RAS | kg/m2/s | `cuprc3d` | `src/atmos_param/ras/ras.f90:336` |
| `ras` | `prec_revap` | `ras_mod` | mod_name | Evap Precip rate from RAS | kg/m2/s | `rain_ev0+snow_ev0` | `src/atmos_param/ras/ras.f90:328` |
| `ras` | `q_conv_col` | `ras_mod` | mod_name | Water vapor path tendency from RAS | kg/m2/s | `tempdiag` | `src/atmos_param/ras/ras.f90:365` |
| `ras` | `qa_conv_col` | `ras_mod` | mod_name | Cloud mass tendency from RAS | kg/m2/s | `tempdiag` | `src/atmos_param/ras/ras.f90:404` |
| `ras` | `qadt_conv` | `ras_mod` | mod_name | Cloud fraction tendency from RAS | 1/sec | `Da0` | `src/atmos_param/ras/ras.f90:391` |
| `ras` | `qdt_conv` | `ras_mod` | mod_name | Spec humidity tendency from RAS | kg/kg/s | `dqvap0` | `src/atmos_param/ras/ras.f90:352` |
| `ras` | `qdt_revap` | `ras_mod` | mod_name | Spec humidity tendency from RAS prec evap | kg/kg/s | `dqvap_ev0` | `src/atmos_param/ras/ras.f90:323` |
| `ras` | `qi_conv_col` | `ras_mod` | mod_name | Ice water path tendency from RAS | kg/m2/s | `tempdiag` | `src/atmos_param/ras/ras.f90:400` |
| `ras` | `qidt_conv` | `ras_mod` | mod_name | Ice water tendency from RAS | kg/kg/s | `Di0` | `src/atmos_param/ras/ras.f90:386` |
| `ras` | `ql_conv_col` | `ras_mod` | mod_name | Liquid water path tendency from RAS | kg/m2/s | `tempdiag` | `src/atmos_param/ras/ras.f90:396` |
| `ras` | `qldt_conv` | `ras_mod` | mod_name | Liquid water tendency from RAS | kg/kg/s | `Dl0` | `src/atmos_param/ras/ras.f90:381` |
| `ras` | `snow_conv` | `ras_mod` | mod_name | Frozen precip rate from RAS | kg/m2/s | `snow0` | `src/atmos_param/ras/ras.f90:361` |
| `ras` | `snow_revap` | `ras_mod` | mod_name | Evap Frozen precip rate from RAS | kg/m2/s | `snow_ev0` | `src/atmos_param/ras/ras.f90:332` |
| `ras` | `t_conv_col` | `ras_mod` | mod_name | Column static energy tendency from RAS | W/m2 | `tempdiag` | `src/atmos_param/ras/ras.f90:369` |
| `ras` | `tdt_conv` | `ras_mod` | mod_name | Temperature tendency from RAS | deg_K/s | `dtemp0` | `src/atmos_param/ras/ras.f90:347` |
| `ras` | `tdt_revap` | `ras_mod` | mod_name | Temperature tendency from RAS prec evap | deg_K/s | `dtemp_ev0` | `src/atmos_param/ras/ras.f90:318` |
| `ras` | `trim(diagname)` | `ras_mod` | mod_name | trim(diaglname) | trim(tendunits) |  | `src/atmos_param/ras/ras.f90:443` |
| `rayleigh_bottom_drag` | `udt_rd` | `rayleigh_bottom_drag_mod` | mod_name | zonal wind tendency | m/sec/sec | `dt_ug`; `dt_ug` | `src/atmos_param/rayleigh_bottom_drag/rayleigh_bottom_drag.F90:105` |
| `rayleigh_bottom_drag` | `vdt_rd` | `rayleigh_bottom_drag_mod` | mod_name | meridional wind tendency | m/sec/sec | `dt_vg`; `dt_vg` | `src/atmos_param/rayleigh_bottom_drag/rayleigh_bottom_drag.F90:109` |
| `rrtm_radiation` | `co2` | `rrtm_radiation` | mod_name_rad | Co2 | mmr | `cotwo` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:323` |
| `rrtm_radiation` | `coszen` | `rrtm_radiation` | mod_name_rad | cosine of zenith angle | none | `zencos` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:295` |
| `rrtm_radiation` | `flux_lw` | `rrtm_radiation` | mod_name_rad | LW surface flux | W/m2 | `lw_flux` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:303` |
| `rrtm_radiation` | `flux_sw` | `rrtm_radiation` | mod_name_rad | Net SW surface flux | W/m2 | `sw_flux` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:299` |
| `rrtm_radiation` | `fracday` | `rrtm_radiation` | mod_name_rad | fracday | none | `fracday` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:327` |
| `rrtm_radiation` | `olr` | `rrtm_radiation` | mod_name_rad | Outgoing LW radiation | W/m2 | `olr` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:307` |
| `rrtm_radiation` | `ozone` | `rrtm_radiation` | mod_name_rad | Ozone | mmr | `ozone` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:319` |
| `rrtm_radiation` | `rrtm_albedo` | `rrtm_radiation` | mod_name_rad | Interactive albedo | none | `albedo_loc` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:315` |
| `rrtm_radiation` | `t_full_rrtm` | `rrtm_radiation` | mod_name_rad | Full level temperatures used by RRTM | K | `t_full` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:335` |
| `rrtm_radiation` | `t_half_rrtm` | `rrtm_radiation` | mod_name_rad | Half level temperatures used by RRTM | K | `t_half` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:331` |
| `rrtm_radiation` | `tdt_lw` | `rrtm_radiation` | mod_name_rad | Temperature tendency due to LW radiation | K/s | `tdt_lw_rad` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:291` |
| `rrtm_radiation` | `tdt_rad` | `rrtm_radiation` | mod_name_rad | Temperature tendency due to radiation | K/s | `tdt_rad` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:283` |
| `rrtm_radiation` | `tdt_sw` | `rrtm_radiation` | mod_name_rad | Temperature tendency due to SW radiation | K/s | `tdt_sw_rad` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:287` |
| `rrtm_radiation` | `toa_sw` | `rrtm_radiation` | mod_name_rad | Net TOA SW flux | W/m2 | `toa_sw` | `src/atmos_param/rrtm_radiation/rrtm_radiation.F90:311` |
| `shallow_diagnostics` | `deep_geopot` | `shallow_diagnostics_mod` | mod_name | deep_geopot | m2/s2 | `Grid%deep_geopot (:,:)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:110` |
| `shallow_diagnostics` | `div` | `shallow_diagnostics_mod` | mod_name | divergence | 1/s | `Grid%div     (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:104` |
| `shallow_diagnostics` | `e_kin` | `shallow_diagnostics_mod` | mod_name | m^2/s^2 |  | `0.5*(area_weighted_global_mean(Grid%u       (:,:, time_index)**2) + area_weighted_global_mean(Grid%v       (:,:, time_index)**2))` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:120` |
| `shallow_diagnostics` | `e_kin_density` | `shallow_diagnostics_mod` | mod_name | m^3/s^2 |  | `0.5*(area_weighted_global_mean(Grid%h       (:,:, time_index)*(Grid%u       (:,:, time_index)**2)) + area_weighted_global_mean(Grid%h       (:,:, time_index)*(Grid%v       (:,:, time_index)**2)))` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:121` |
| `shallow_diagnostics` | `e_kin_real_units` | `shallow_diagnostics_mod` | mod_name | J/kg |  | `e_kin_real_units` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:124` |
| `shallow_diagnostics` | `e_pot_real_units` | `shallow_diagnostics_mod` | mod_name | J/kg |  | `e_pot_real_units` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:125` |
| `shallow_diagnostics` | `e_tot_real_units` | `shallow_diagnostics_mod` | mod_name | J/kg |  | `e_tot_real_units` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:126` |
| `shallow_diagnostics` | `eq_geopot` | `shallow_diagnostics_mod` | mod_name | m^2/s^2 |  | `eq_geopot` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:123` |
| `shallow_diagnostics` | `h` | `shallow_diagnostics_mod` | mod_name | geopotential | m2/s2 | `Grid%h       (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:105` |
| `shallow_diagnostics` | `h_sqd` | `shallow_diagnostics_mod` | mod_name | geopotential_sqd | m4/s4 | `Grid%h       (:,:, time_index)**2` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:114` |
| `shallow_diagnostics` | `h_sqd_mean` | `shallow_diagnostics_mod` | mod_name | m4/s4 |  | `area_weighted_global_mean(Grid%h       (:,:, time_index)**2)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:118` |
| `shallow_diagnostics` | `pv_corrected` | `shallow_diagnostics_mod` | mod_name | potential vorticity | s/m2 | `Grid%pv      (:,:)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:106` |
| `shallow_diagnostics` | `stream` | `shallow_diagnostics_mod` | mod_name | streamfunction | m^2/s | `Grid%stream  (:,:)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:107` |
| `shallow_diagnostics` | `tr` | `shallow_diagnostics_mod` | mod_name | grid tracer | none | `Grid%tr      (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:109` |
| `shallow_diagnostics` | `trs` | `shallow_diagnostics_mod` | mod_name | spectral tracer | none | `Grid%trs     (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:108` |
| `shallow_diagnostics` | `u_rms` | `shallow_diagnostics_mod` | mod_name | m/s |  | `(area_weighted_global_mean(Grid%u       (:,:, time_index)**2) + area_weighted_global_mean(Grid%v       (:,:, time_index)**2))**0.5` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:128` |
| `shallow_diagnostics` | `ucomp` | `shallow_diagnostics_mod` | mod_name | u_wind | m/s | `Grid%u       (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:101` |
| `shallow_diagnostics` | `ucomp_sqd` | `shallow_diagnostics_mod` | mod_name | u_wind_sqd | m^2/s^2 | `Grid%u       (:,:, time_index)**2` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:112` |
| `shallow_diagnostics` | `ucomp_sqd_mean` | `shallow_diagnostics_mod` | mod_name | m^2/s^2 |  | `area_weighted_global_mean(Grid%u       (:,:, time_index)**2)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:116` |
| `shallow_diagnostics` | `ucomp_vcomp` | `shallow_diagnostics_mod` | mod_name | ucomp * vcomp | m^2/s^2 | `Grid%u     (:,:, time_index) * Grid%v     (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:132` |
| `shallow_diagnostics` | `vcomp` | `shallow_diagnostics_mod` | mod_name | v_wind | m/s | `Grid%v       (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:102` |
| `shallow_diagnostics` | `vcomp_sqd` | `shallow_diagnostics_mod` | mod_name | v_wind_sqd | m^2/s^2 | `Grid%v       (:,:, time_index)**2` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:113` |
| `shallow_diagnostics` | `vcomp_sqd_mean` | `shallow_diagnostics_mod` | mod_name | m^2/s^2 |  | `area_weighted_global_mean(Grid%v       (:,:, time_index)**2)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:117` |
| `shallow_diagnostics` | `vcomp_vor` | `shallow_diagnostics_mod` | mod_name | vcomp * relative vorticity | m/s^2 | `Grid%v       (:,:, time_index) * Grid%vor       (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:130` |
| `shallow_diagnostics` | `vor` | `shallow_diagnostics_mod` | mod_name | relative vorticity | 1/s | `Grid%vor     (:,:, time_index)` | `src/atmos_spectral_shallow/shallow_diagnostics.F90:103` |
| `socrates` | `ang` | `socrates_interface_mod` | soc_mod_name | none |  | `ang_out`; `ang_out` | `src/atmos_param/socrates/interface/socrates_interface.F90:403` |
| `socrates` | `dec` | `socrates_interface_mod` | soc_mod_name | none |  | `dec`; `dec` | `src/atmos_param/socrates/interface/socrates_interface.F90:400` |
| `socrates` | `mars_solar_long` | `socrates_interface_mod` | soc_mod_name | deg |  | `mars_solar_long`; `mars_solar_long` | `src/atmos_param/socrates/interface/socrates_interface.F90:388` |
| `socrates` | `rrsun` | `socrates_interface_mod` | soc_mod_name | none |  | `rrsun`; `rrsun` | `src/atmos_param/socrates/interface/socrates_interface.F90:394` |
| `socrates` | `soc_co2` | `socrates_interface_mod` | soc_mod_name | socrates Co2 | mmr | `co2_in`; `co2_in` | `src/atmos_param/socrates/interface/socrates_interface.F90:383` |
| `socrates` | `soc_coszen` | `socrates_interface_mod` | soc_mod_name | socrates Cosine(zenith_angle) | none | `coszen`; `coszen` | `src/atmos_param/socrates/interface/socrates_interface.F90:373` |
| `socrates` | `soc_flux_lw` | `socrates_interface_mod` | soc_mod_name | socrates Net LW flux (up) | watts/m2 | `thd_lw_flux_net`; `thd_lw_flux_net` | `src/atmos_param/socrates/interface/socrates_interface.F90:363` |
| `socrates` | `soc_flux_lw_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates Net LW flux (up) | watts/m2 | `thd_lw_flux_clr_net`; `thd_lw_flux_clr_net` | `src/atmos_param/socrates/interface/socrates_interface.F90:333` |
| `socrates` | `soc_flux_sw` | `socrates_interface_mod` | soc_mod_name | socrates Net SW flux (up) | watts/m2 | `thd_sw_flux_net`; `thd_sw_flux_net` | `src/atmos_param/socrates/interface/socrates_interface.F90:368` |
| `socrates` | `soc_flux_sw_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates Net SW flux (up) | watts/m2 | `thd_sw_flux_clr_net`; `thd_sw_flux_clr_net` | `src/atmos_param/socrates/interface/socrates_interface.F90:338` |
| `socrates` | `soc_olr` | `socrates_interface_mod` | soc_mod_name | socrates TOA LW flux (up) | watts/m2 | `olr`; `olr` | `src/atmos_param/socrates/interface/socrates_interface.F90:298` |
| `socrates` | `soc_olr_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates TOA LW flux (up) | watts/m2 | `olr_clr`; `olr_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:318` |
| `socrates` | `soc_ozone` | `socrates_interface_mod` | soc_mod_name | socrates Ozone | mmr | `ozone_in`; `ozone_in` | `src/atmos_param/socrates/interface/socrates_interface.F90:378` |
| `socrates` | `soc_spectral_olr` | `socrates_interface_mod` | soc_mod_name | socrates substellar LW OLR spectrum | watts/m2 | `outputted_soc_spectral_olr`; `outputted_soc_spectral_olr` | `src/atmos_param/socrates/interface/socrates_interface.F90:252` |
| `socrates` | `soc_surf_flux_lw` | `socrates_interface_mod` | soc_mod_name | socrates Net LW surface flux (up) | watts/m2 | `surf_lw_net`; `surf_lw_net` | `src/atmos_param/socrates/interface/socrates_interface.F90:278` |
| `socrates` | `soc_surf_flux_lw_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates Net LW surface flux (up) | watts/m2 | `surf_lw_net_clr`; `surf_lw_net_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:343` |
| `socrates` | `soc_surf_flux_lw_down` | `socrates_interface_mod` | soc_mod_name | socrates LW surface flux down | watts/m2 | `surf_lw_down`; `surf_lw_down` | `src/atmos_param/socrates/interface/socrates_interface.F90:283` |
| `socrates` | `soc_surf_flux_lw_down_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates LW surface flux down | watts/m2 | `surf_lw_down_clr`; `surf_lw_down_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:348` |
| `socrates` | `soc_surf_flux_sw` | `socrates_interface_mod` | soc_mod_name | socrates Net SW surface flux (down) | watts/m2 | `net_surf_sw_down`; `net_surf_sw_down` | `src/atmos_param/socrates/interface/socrates_interface.F90:288` |
| `socrates` | `soc_surf_flux_sw_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates Net SW surface flux (down) | watts/m2 | `net_surf_sw_down_clr`; `net_surf_sw_down_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:353` |
| `socrates` | `soc_surf_flux_sw_down` | `socrates_interface_mod` | soc_mod_name | socrates SW surface flux down | watts/m2 | `surf_sw_down`; `surf_sw_down` | `src/atmos_param/socrates/interface/socrates_interface.F90:293` |
| `socrates` | `soc_surf_flux_sw_down_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates SW surface flux down | watts/m2 | `surf_sw_down_clr`; `surf_sw_down_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:358` |
| `socrates` | `soc_tdt_lw` | `socrates_interface_mod` | soc_mod_name | socrates Temperature tendency due to LW radiation | K/s | `output_heating_rate_lw`; `output_heating_rate_lw` | `src/atmos_param/socrates/interface/socrates_interface.F90:263` |
| `socrates` | `soc_tdt_rad` | `socrates_interface_mod` | soc_mod_name | socrates Temperature tendency due to radiation | K/s | `output_heating_rate_total`; `output_heating_rate_total` | `src/atmos_param/socrates/interface/socrates_interface.F90:273` |
| `socrates` | `soc_tdt_sw` | `socrates_interface_mod` | soc_mod_name | socrates Temperature tendency due to SW radiation | K/s | `output_heating_rate_sw`; `output_heating_rate_sw` | `src/atmos_param/socrates/interface/socrates_interface.F90:268` |
| `socrates` | `soc_toa_sw` | `socrates_interface_mod` | soc_mod_name | socrates Net TOA SW flux (down) | watts/m2 | `toa_sw`; `toa_sw` | `src/atmos_param/socrates/interface/socrates_interface.F90:303` |
| `socrates` | `soc_toa_sw_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates Net TOA SW flux (down) | watts/m2 | `toa_sw_clr`; `toa_sw_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:323` |
| `socrates` | `soc_toa_sw_down` | `socrates_interface_mod` | soc_mod_name | socrates TOA SW flux down | watts/m2 | `toa_sw_down`; `toa_sw_down` | `src/atmos_param/socrates/interface/socrates_interface.F90:313` |
| `socrates` | `soc_toa_sw_up` | `socrates_interface_mod` | soc_mod_name | socrates upward TOA SW flux | watts/m2 | `toa_sw_up`; `toa_sw_up` | `src/atmos_param/socrates/interface/socrates_interface.F90:308` |
| `socrates` | `soc_toa_sw_up_clr` | `socrates_interface_mod` | soc_mod_name | clear-sky socrates upward TOA SW flux | watts/m2 | `toa_sw_up_clr`; `toa_sw_up_clr` | `src/atmos_param/socrates/interface/socrates_interface.F90:328` |
| `socrates` | `soc_tot_cloud_cover` | `socrates_interface_mod` | soc_mod_name | socrates Total cloud cover | % | `tot_cloud_cover*1e2` | `src/atmos_param/socrates/interface/socrates_interface.F90:405` |
| `socrates` | `time_since_ae` | `socrates_interface_mod` | soc_mod_name | none |  | `time_since_ae`; `time_since_ae` | `src/atmos_param/socrates/interface/socrates_interface.F90:397` |
| `socrates` | `true_anomaly` | `socrates_interface_mod` | soc_mod_name | deg |  | `true_anomaly`; `true_anomaly` | `src/atmos_param/socrates/interface/socrates_interface.F90:391` |
| `stable_bl_turb` | `f_sbl` | `stable_bl_turb_mod` | mod_name | Frequency of stable boundary layer |   | `f_sbl` | `src/atmos_param/stable_bl_turb/stable_bl_turb.F90:549` |
| `stable_bl_turb` | `z_sbl` | `stable_bl_turb_mod` | mod_name | Depth of stable boundary layer | m | `z_sbl` | `src/atmos_param/stable_bl_turb/stable_bl_turb.F90:545` |
| `stirring_mod` | `stirring` | `stirring_mod` | 'stirring_mod' | stirring | 1/sec^2 | `g_stir` | `src/atmos_spectral_barotropic/stirring.F90:174` |
| `stirring_mod` | `stirring_amp` | `stirring_mod` | 'stirring_mod' | amplitude of stirring | none | `amplitude*localize` | `src/atmos_spectral_barotropic/stirring.F90:173` |
| `stirring_mod` | `stirring_sqr` | `stirring_mod` | 'stirring_mod' | stirring sqrared | 1/sec^4 | `g_stir_sqr` | `src/atmos_spectral_barotropic/stirring.F90:172` |
| `strat_cloud` | `DS` | `marine_strat_cloud_mod` | mod_name | decoupling strength | K | `DS` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:119` |
| `strat_cloud` | `ELF` | `marine_strat_cloud_mod` | mod_name | estimated low cloud fraction |  | `ELF` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:87` |
| `strat_cloud` | `IS` | `marine_strat_cloud_mod` | mod_name | inversion strength | K | `IS` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:121` |
| `strat_cloud` | `alpha` | `marine_strat_cloud_mod` | mod_name | decoupling parameter |  | `alpha` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:123` |
| `strat_cloud` | `beta1` | `marine_strat_cloud_mod` | mod_name | first low-level cloud suppression parameter |  | `beta1` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:113` |
| `strat_cloud` | `beta2` | `marine_strat_cloud_mod` | mod_name | second low-level cloud suppression parameter |  | `beta2` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:115` |
| `strat_cloud` | `dthdp` | `marine_strat_cloud_mod` | mod_name | dtheta/dp | K/hPa | `dthdp` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:102` |
| `strat_cloud` | `ectei` | `marine_strat_cloud_mod` | mod_name | estimated cloud top entrainment index | K | `ectei` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:82` |
| `strat_cloud` | `eis` | `marine_strat_cloud_mod` | mod_name | estimated inversion strength | K | `eis`; `eis` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:77` |
| `strat_cloud` | `gamma700` | `marine_strat_cloud_mod` | mod_name | moist lapse rate at 700hPa | K/m | `Gamma700` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:129` |
| `strat_cloud` | `gamma850` | `marine_strat_cloud_mod` | mod_name | moist lapse rate at 850hPa | K/m | `Gamma850` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:108` |
| `strat_cloud` | `gamma_DL` | `marine_strat_cloud_mod` | mod_name | moist lapse rate at decoupling layer | K/m | `Gamma_DL` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:127` |
| `strat_cloud` | `low_cld_amt_park` | `marine_strat_cloud_mod` | mod_name | low cloud amount estimated from Park method | percent | `low_ca_park` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:125` |
| `strat_cloud` | `lts` | `marine_strat_cloud_mod` | mod_name | low-tropospheric stability | K | `LTS`; `LTS` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:98` |
| `strat_cloud` | `marine_strat` | `marine_strat_cloud_mod` | mod_name | marine low stratus cloud amount | 0-1 | `marine_strat` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:91` |
| `strat_cloud` | `theta` | `marine_strat_cloud_mod` | mod_name | potential temperature | K | `theta` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:96` |
| `strat_cloud` | `z700` | `marine_strat_cloud_mod` | mod_name | height of 700mb | meter | `z700`; `z700` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:104` |
| `strat_cloud` | `zinv` | `marine_strat_cloud_mod` | mod_name | height of invesion layer | meter | `zinv` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:117` |
| `strat_cloud` | `zlcl` | `marine_strat_cloud_mod` | mod_name | height of lcl | meter | `zlcl`; `zlcl` | `src/atmos_param/cloud_simple/marine_strat_cloud.F90:94` |
| `test_diag_manager_mod` | `bk` | `test` | 'test_diag_manager_mod' | half level sigma | none | `bk`; `phalf` | `src/shared/diag_manager/diag_manager.F90:3525` |
| `test_diag_manager_mod` | `dat1` | `test` | 'test_diag_manager_mod' | sample data | K | `dat1(isw:iew, jsw:jew,:)`; `dat1h` | `src/shared/diag_manager/diag_manager.F90:3463` |
| `test_diag_manager_mod` | `dat2` | `test` | 'test_diag_manager_mod' | sample data | K | `dat2h`; `dat2h` | `src/shared/diag_manager/diag_manager.F90:3464` |
| `test_diag_manager_mod` | `solar_constant` | `test` | 'test_diag_manager_mod' | watts/m2 |  | `solar_constant` | `src/shared/diag_manager/diag_manager.F90:3466` |
| `tracers` | `hook_no` | `moist_processes_mod` | 'tracers' | hook_no | 1/cm3/s |  | `src/atmos_param/ras/moist_processes.f90:2752` |
| `two_stream` | `ang` | `two_stream_gray_rad_mod` | mod_name | none |  | `ang_out` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:451` |
| `two_stream` | `co2` | `two_stream_gray_rad_mod` | mod_name | ppmv |  | `carbon_conc` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:414` |
| `two_stream` | `coszen` | `two_stream_gray_rad_mod` | mod_name | cosine of zenith angle | none | `coszen` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:405` |
| `two_stream` | `dec` | `two_stream_gray_rad_mod` | mod_name | none |  | `dec` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:448` |
| `two_stream` | `flux_lw` | `two_stream_gray_rad_mod` | mod_name | Net longwave radiative flux (positive up) | W/m^2 | `lw_flux` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:386` |
| `two_stream` | `flux_rad` | `two_stream_gray_rad_mod` | mod_name | Total radiative flux (positive up) | W/m^2 | `rad_flux` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:382` |
| `two_stream` | `flux_sw` | `two_stream_gray_rad_mod` | mod_name | Net shortwave radiative flux (positive up) | W/m^2 | `sw_flux` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:390` |
| `two_stream` | `fracsun` | `two_stream_gray_rad_mod` | mod_name | daylight fraction of time interval | none |  | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:409` |
| `two_stream` | `lw_dtrans` | `two_stream_gray_rad_mod` | mod_name | LW transmission (non window) | none | `lw_dtrans` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:431` |
| `two_stream` | `lw_dtrans_win` | `two_stream_gray_rad_mod` | mod_name | LW window transmission | none | `lw_dtrans_win` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:420` |
| `two_stream` | `lwdn_sfc` | `two_stream_gray_rad_mod` | mod_name | LW flux down at surface | W/m2 | `surf_lw_down` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:362` |
| `two_stream` | `lwup_sfc` | `two_stream_gray_rad_mod` | mod_name | LW flux up at surface | W/m2 | `b_surf` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:357` |
| `two_stream` | `mars_solar_long` | `two_stream_gray_rad_mod` | mod_name | deg |  | `modulo((180./pi)*(true_anomaly-1.905637),360.)` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:436` |
| `two_stream` | `net_lw_surf` | `two_stream_gray_rad_mod` | mod_name | Net upward LW flux at surface | W/m2 | `net_lw_surf` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:367` |
| `two_stream` | `olr` | `two_stream_gray_rad_mod` | mod_name | outgoing longwave radiation | W/m2 | `olr` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:345` |
| `two_stream` | `rrsun` | `two_stream_gray_rad_mod` | mod_name | none |  | `rrsun` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:442` |
| `two_stream` | `sw_dtrans` | `two_stream_gray_rad_mod` | mod_name | SW transmission | none | `sw_dtrans` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:426` |
| `two_stream` | `swdn_sfc` | `two_stream_gray_rad_mod` | mod_name | Absorbed SW at surface | W/m2 | `net_surf_sw_down` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:349` |
| `two_stream` | `swdn_toa` | `two_stream_gray_rad_mod` | mod_name | SW flux down at TOA | W/m2 | `toa_sw_in` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:353` |
| `two_stream` | `tau_lw` | `two_stream_gray_rad_mod` | mod_name | Long-wave optical depth | None | `lw_tau` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:395` |
| `two_stream` | `tau_sw` | `two_stream_gray_rad_mod` | mod_name | Short-wave optical depth | None | `sw_tau` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:400` |
| `two_stream` | `tdt_rad` | `two_stream_gray_rad_mod` | mod_name | Temperature tendency due to radiation | K/s | `tdt_rad` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:372` |
| `two_stream` | `tdt_solar` | `two_stream_gray_rad_mod` | mod_name | Temperature tendency due to solar radiation | K/s | `tdt_solar` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:377` |
| `two_stream` | `time_since_ae` | `two_stream_gray_rad_mod` | mod_name | none |  | `time_since_ae` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:445` |
| `two_stream` | `true_anomaly` | `two_stream_gray_rad_mod` | mod_name | deg |  | `true_anomaly` | `src/atmos_param/two_stream_gray_rad/two_stream_gray_rad.F90:439` |
| `vert_turb` | `diff_m` | `vert_turb_driver_mod` | mod_name | vert diff coeff for momentum | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:719` |
| `vert_turb` | `diff_m_entr` | `vert_turb_driver_mod` | mod_name | momentum vert diff coeff from entrainment module | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:746` |
| `vert_turb` | `diff_m_stab` | `vert_turb_driver_mod` | mod_name | vert diff coeff for momentum | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:738` |
| `vert_turb` | `diff_sc` | `vert_turb_driver_mod` | mod_name | vert diff coeff for shallow conv | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:726` |
| `vert_turb` | `diff_t` | `vert_turb_driver_mod` | mod_name | vert diff coeff for temp | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:714` |
| `vert_turb` | `diff_t_entr` | `vert_turb_driver_mod` | mod_name | heat vert diff coeff from entrainment module | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:751` |
| `vert_turb` | `diff_t_stab` | `vert_turb_driver_mod` | mod_name | vert diff coeff for temp | m2/s | `diag3` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:733` |
| `vert_turb` | `gust` | `vert_turb_driver_mod` | mod_name | wind gustiness in surface layer | m/s | `gust` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:710` |
| `vert_turb` | `lscale` | `vert_turb_driver_mod` | mod_name | turbulent length scale | m | `el` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:687` |
| `vert_turb` | `lscale_0` | `vert_turb_driver_mod` | mod_name | master length scale | m | `el0` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:692` |
| `vert_turb` | `tke` | `vert_turb_driver_mod` | mod_name | turbulent kinetic energy | m2/s2 | `tke`; `tke` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:682` |
| `vert_turb` | `uwnd` | `vert_turb_driver_mod` | mod_name | zonal wind on mass grid | meters/second | `uu` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:662` |
| `vert_turb` | `vwnd` | `vert_turb_driver_mod` | mod_name | meridional wind on mass grid | meters/second | `vv` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:666` |
| `vert_turb` | `z_full` | `vert_turb_driver_mod` | mod_name | geopotential height relative to surface at full levels | meters | `z_full` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:670` |
| `vert_turb` | `z_half` | `vert_turb_driver_mod` | mod_name | geopotential height relative to surface at half levels | meters | `z_half` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:675` |
| `vert_turb` | `z_pbl` | `vert_turb_driver_mod` | mod_name | depth of planetary boundary layer | m | `z_pbl` | `src/atmos_param/vert_turb_driver/vert_turb_driver.F90:706` |
| `?` | `field_name` | `diag_manager_mod` | module_name | long_name | units |  | `src/shared/diag_manager/diag_manager.F90:435` |
