# Shared FMS infrastructure (`src/shared`, `src/atmos_shared`): developer handbook

Read this alongside the auto-generated per-module references in `../generated/modules/<module>.md`, which hold signatures, public lists, namelist defaults and callers/callees. Do not look for those tables here. This page explains what the APIs mean, how Isca physics code actually calls them, and where they bite. Every `file:line` is relative to `src/` unless it starts with `src/` or `exp/`.

---

## 1. Purpose & scope

Isca inherits the GFDL **Flexible Modeling System (FMS)**, tag `siena_201211` (`shared/fms/fms.F90:306`), and has patched it for planetary work. This infrastructure provides:

- MPI parallelism and domain decomposition (`mpp*`).
- Namelist, netCDF and restart I/O (`fms`, `fms_io`, `mpp_io`).
- Physical constants (`constants`).
- Model time and calendars (`time_manager`).
- Diagnostics output (`diag_manager`).
- Tracer registration (`field_manager`, `tracer_manager`).
- Time- and space-interpolated input data (`interpolator`, `time_interp`, `horiz_interp`).
- Saturation vapour pressure (`sat_vapor_pres`).
- Topography, plus small numerical helpers.

The driver order for every build is set in `atmos_solo/atmos_model.F90`:

1. `constants_init` (:115).
2. `fms_init` (:116), which initialises mpp_domains and fms_io and reads `fms_nml`. mpp itself is already running by then, because `constants_init` → `open_file` → `fms_io_init` → `mpp_io_init` → `mpp_init` (`mpp_io_misc.inc:62`).
3. `register_tracers` (:170), which reads `field_table`.
4. Read `main_nml` (:175-184).
5. Read `INPUT/atmos_model.res` or take the calendar from `main_nml` (:198-227).
6. `diag_manager_init` (:247), which parses `diag_table`.
7. `atmosphere_init` and then the time loop (:121-137).
8. `atmos_model_end`, then `fms_io_exit` (:141), which actually writes the buffered restart files, then `fms_end`.

Mosaic: `shared/mosaic/*` (C plus `grid_mod`/`mosaic_mod`) supports cubed-sphere/exchange grids. Spectral Isca never uses it; only `grid_mod` and the mosaic test program reference it.

---

## 2. Modules

| File | Module | Role | Typically used public API |
|---|---|---|---|
| `shared/mpp/mpp.F90` (+ `include/*.inc,*.h`) | `mpp_mod` | MPI wrapper: PE ids, reductions, broadcast, error/log units, clocks, and the `input_nml_file` buffer | `mpp_pe`, `mpp_root_pe`, `mpp_npes`, `mpp_sum`, `mpp_max`, `mpp_min`, `mpp_broadcast`, `mpp_error`, `stdlog`, `stdout`, `mpp_clock_id/begin/end`, `input_nml_file` |
| `shared/mpp/mpp_domains.F90` | `mpp_domains_mod` | 2-D domain decomposition (`domain2d`) and global gathers | `mpp_define_domains`, `mpp_get_compute_domain`, `mpp_get_global_domain`, `mpp_global_field` |
| `shared/mpp/mpp_io.F90` | `mpp_io_mod` | Low-level netCDF/ASCII I/O. Physics only touches `mpp_open/mpp_close` for ASCII files | `mpp_open`, `mpp_close`, `MPP_RDONLY`, ... |
| `shared/fms/fms.F90` | `fms_mod` | Umbrella module that re-exports mpp and fms_io; reads `fms_nml`; error and namelist helpers | `fms_init`, `error_mesg`, `check_nml_error`, `open_namelist_file`, `close_file`, `file_exist`, `write_version_number`, `read_data`, `write_data`, `field_size`, `nullify_domain`, `lowercase/uppercase`, `NOTE/WARNING/FATAL` |
| `shared/fms/fms_io.F90` | `fms_io_mod` | netCDF read/write of domain-decomposed fields, restart files, `fms_io_nml` | `read_data`, `write_data`, `field_size`, `field_exist`, `fms_io_exit`, (`register_restart_field`/`save_restart`: present but unused by Isca) |
| `shared/constants/constants.F90` | `constants_mod` | Physical and planetary constants. Isca made many of them namelist-settable (`constants_nml`) | `constants_init`, `GRAV`, `RDGAS`, `RVGAS`, `KAPPA`, `CP_AIR`, `RADIUS`, `OMEGA`, `HLV`, `TFREEZE`, `PSTD_MKS`, `SECONDS_PER_DAY`, `SECONDS_PER_SOL`, `orbital_period`, `PI`, `STEFAN` |
| `shared/time_manager/time_manager.F90` | `time_manager_mod` | `time_type` (days + seconds + ticks), calendars, operators | `time_type`, `set_time`, `get_time`, `set_date`, `get_date`, `+ - * / // < ==`, `length_of_year`, `length_of_day`, `get_calendar_type`, `NO_CALENDAR`, `THIRTY_DAY_MONTHS` |
| `shared/time_manager/get_cal_time.F90` | `get_cal_time_mod` | netCDF time units to `time_type`. Used only by `time_interp_external` | `get_cal_time` |
| `shared/diag_manager/*.F90` | `diag_manager_mod` (+ `diag_table_mod`, `diag_util_mod`, `diag_axis_mod`, `diag_data_mod`, `diag_output_mod`, `diag_grid_mod`) | Registers diagnostic fields and writes the time-averaged or instantaneous netCDF output that `diag_table` asks for | `register_diag_field`, `register_static_field`, `send_data`, `diag_axis_init`, `diag_manager_init/end`, `get_base_date` |
| `shared/field_manager/field_manager.F90` (+ `parse.inc`, `fm_util.F90`) | `field_manager_mod` | Parses `field_table` into a tree | `MODEL_ATMOS`, `parse` (extracts `key=value` from method control strings) |
| `shared/tracer_manager/tracer_manager.F90` | `tracer_manager_mod` | Tracer registry built on field_manager | `register_tracers`, `get_number_tracers`, `get_tracer_index`, `get_tracer_names`, `query_method`, `NO_TRACER` |
| `atmos_shared/interpolator/interpolator.F90` | `interpolator_mod` | Reads `INPUT/<file>.nc` climatologies, regrids them horizontally (conservative/bilinear), and interpolates in time and in pressure | `interpolate_type`, `interpolator_init`, `interpolator`, `interpolator_end`, `CONSTANT`, `ZERO` |
| `shared/time_interp/time_interp.F90` | `time_interp_mod` | Time weights between time slices (modulo year/month/day) | `time_interp` (called by interpolator) |
| `shared/time_interp/time_interp_external.F90` | `time_interp_external_mod` | FMS "external field" reader. **Compiled into several builds but called by no Isca physics** | `init_external_field`, `time_interp_external` |
| `shared/horiz_interp/*.F90` | `horiz_interp_mod` (+ `_conserve`, `_bilinear`, `_bicubic`, `_spherical`, `_type`) | Lat-lon regridding engine behind interpolator and topography | `horiz_interp_new`, `horiz_interp`, `horiz_interp_del` |
| `shared/sat_vapor_pres/sat_vapor_pres.F90`, `sat_vapor_pres_k.F90` | `sat_vapor_pres_mod`, `sat_vapor_pres_k_mod` | Lookup table for es(T) and des/dT; qs and mixing-ratio saturation | `sat_vapor_pres_init`, `lookup_es`, `lookup_des`, `lookup_es_des`, `escomp`, `descomp`, `compute_qs`, `compute_mrs` |
| `shared/astronomy/astronomy.f90` | `astronomy_mod` | Orbit and zenith angle (covered by another document) | `astronomy_init`, `diurnal_solar`, `diurnal_exoplanet` |
| `shared/topography/topography.F90`, `gaussian_topog.F90` | `topography_mod`, `gaussian_topog_mod` | High-resolution topography and land-fraction interpolation; analytic Gaussian mountains | `get_topog_mean`, `get_topog_stdev`, `get_ocean_mask`, `get_water_mask`, `gaussian_topog_init` |
| `shared/axis_utils/axis_utils.F90` | `axis_utils_mod` | Axis helpers (`get_axis_cart`, `interp_1d`, `nearest_index`). Used only by `time_interp_external` | |
| `shared/random_numbers/*.F90` | `random_numbers_mod`, `MersenneTwister_mod` | Mersenne Twister random streams. Compiled (isca/grey/socrates_column `path_names`) but **unused by Isca physics** | `initializeRandomNumberStream`, `getRandomNumbers`, `constructSeed` |
| `shared/tridiagonal/tridiagonal.F90` | `tridiagonal_mod` | Thomas solver with saved state. Used only by `my25_turb` | `tri_invert(x,d,a,b,c)`, `close_tridiagonal` |
| `shared/fft/fft.F90`, `fft99.F90` | `fft_mod` | Real FFTs used by the spectral transform (`atmos_spectral/tools/grid_fourier.F90`) | `fft_init`, `fft_grid_to_fourier`, `fft_fourier_to_grid` |
| `shared/memutils/memutils.F90` (+ `memuse.c`) | `memutils_mod` | Memory-use printing (`fms_nml:print_memory_usage`, `main_nml:print_memuse`) | `print_memuse_stats` |
| `shared/platform/platform.F90` | `platform_mod` | Kind parameters | `r8_kind`, `r4_kind`, `i8_kind` |

---

## 3. Developer recipes

### 3.0 Decomposition model (read first)
`spec_mpp_init` defines two `domain2d` decompositions.
- **`grid_domain`** covers the Gaussian grid with layout `(1, npes)` (`atmos_spectral/tools/spec_mpp.F90:62-64`). Each PE owns **all `num_lon` longitudes and one contiguous band of latitudes**, and there are no halo points.
- **`spectral_domain`** splits the spectral coefficients by zonal wavenumber, with layout `(npes, 1)` (:78-80). The transforms in `transforms_mod`/`spherical_fourier` move data between the two domains.

A PE's grid compute domain is `is:ie, js:je`, from `get_grid_domain` → `mpp_get_compute_domain(grid_domain, is, ie, js, je)` (:114-122). Here `is=1, ie=num_lon`, and `js:je` are global latitude indices. The driver allocates every grid field as `(is:ie, js:je, nlev[, ...])` (`atmos_spectral/driver/solo/atmosphere.F90:160-178`) and passes these whole compute-domain slabs to physics. Inside physics routines the dummies are assumed-shape, so they are indexed from 1. `send_data`, `interpolator` and `write_data/read_data(..., grid_domain)` all expect exactly such a slab, so their optional `is/js` window arguments are normally omitted. Anything that couples latitudes or needs a global value must use `mpp_*` reductions or `mpp_global_field` (§3.6).

### 3.1 Read a new namelist group in `<mod>_init`
The canonical pattern below supports both CPP paths. Isca always compiles with `-DINTERNAL_FILE_NML` (`src/extra/python/isca/templates/compile.sh:66`), so in practice only the first branch runs. It is taken from `atmos_spectral/driver/solo/idealized_moist_phys.F90:371-385`:

```fortran
use mpp_mod, only: input_nml_file
use fms_mod, only: open_namelist_file, close_file, file_exist, check_nml_error, stdlog, &
                   mpp_pe, mpp_root_pe, write_version_number
namelist /my_scheme_nml/ alpha, do_thing
#ifdef INTERNAL_FILE_NML
   read (input_nml_file, nml=my_scheme_nml, iostat=io)
   ierr = check_nml_error(io, 'my_scheme_nml')
#else
   if ( file_exist('input.nml') ) then
      unit = open_namelist_file()
      ierr = 1; do while (ierr /= 0)
        read(unit, my_scheme_nml, iostat=io, end=10); ierr = check_nml_error(io, 'my_scheme_nml')
      enddo
10    call close_file(unit)
   endif
#endif
if (mpp_pe() == mpp_root_pe()) write(stdlog(), nml=my_scheme_nml)
```

How it works:
- `input_nml_file` is a `character(len=512)` array (`shared/mpp/mpp.F90:1185-1187`). `read_input_nml` (`shared/mpp/include/mpp_util.inc:1289`) fills it inside `mpp_init`. It reads `input_<pelist>.nml` if that file exists, otherwise `input.nml`.
- `check_nml_error` (`shared/fms/fms.F90:651`) returns silently for `iostat<=0` (:662). That means a **missing group is not an error**: the defaults are used.
- A bad variable name or wrong type is FATAL with "Unknown namelist, or mistyped namelist variable" (:667).
- On the Python side, the `Namelist` dict key must equal the group name (here `'my_scheme_nml'`).
- The group name and its variables are picked up automatically by the next regeneration of `../generated/namelists.md`.

### 3.2 Register and send a diagnostic, and make it appear in output
Taken from `idealized_moist_phys.F90:646-648` and `:1062`. The axes come from the dynamical core (`atmos_spectral/model/spectral_dynamics.F90:1627-1630`: `axes = (/lon, lat, pfull, phalf/)`):

```fortran
use diag_manager_mod, only: register_diag_field, send_data
character(len=10), parameter :: mod_name = 'atmosphere'   ! <- the Python "module" string
integer :: id_precip;  logical :: used
! in _init (Time = initial model time; axes from get_axis_id() or passed in):
id_precip = register_diag_field(mod_name, 'precipitation', axes(1:2), Time, &
            'Precipitation from resolved, parameterised and snow', 'kg/m/m/s')
! half-level 3-D field: register with (/axes(1),axes(2),axes(4)/), as in two_stream_gray_rad.F90:198,387
! every time step:
if (id_precip > 0) used = send_data(id_precip, precip, Time)
```

What `diag_table` must contain. In Python (e.g. `exp/test_cases/frierson/frierson_test_case.py:27-34`):

```python
diag = DiagTable()
diag.add_file('atmos_monthly', 30, 'days', time_units='days')
diag.add_field('atmosphere', 'precipitation', time_avg=True)   # module string == mod_name exactly
```

Contract details:
- `register_diag_field` returns the result of `find_input_field` (`shared/diag_manager/diag_manager.F90:668`). That is **negative if the (module, field) pair is not in diag_table**.
- `send_data` returns `.false.` immediately for `id<=0` (`diag_manager.F90:1133`). Guard any expensive diagnostic-only computation with `if (id>0)`.
- Arrays are assumed-shape and are taken to cover the PE's compute domain. Omit `is_in/js_in` unless you send a sub-window. Halos must be symmetric (:1218-1232).
- Register in `_init`, before the first `send_data` anywhere. Registering later gives a "TOO LATE" WARNING (:507).
- The output-interval clock starts at the `init_time` passed to `register_diag_field`: `next_output = init_time + freq` (:549). Each run segment therefore restarts the output phase from its own start time.
- Time averaging is an unweighted mean over all `send_data` calls inside the output interval, unless you pass `weight=`. Send each field exactly once per step.
- Static fields (no time dimension): use `register_static_field` and call `send_data` without a time argument (e.g. `bk`, `pk` in spectral_dynamics).

Module strings in use: `'atmosphere'` (idealized_moist_phys), `'dynamics'` (spectral_dynamics.F90:113), `'mixed_layer'`, `'socrates'`, `'two_stream'`, `'hs_forcing'`, `'damping'`, and others. The full list is in `../generated/diagnostics.md`.

### 3.3 Add a tracer and find its index
1. Add a block to the build's `field_table`. Python copies `src/extra/model/<codebase>/field_table` into the run directory (`src/extra/python/isca/experiment.py:81,168`). `exp.field_table_file` is a plain attribute and can be repointed after the Experiment is constructed. Format, from `src/extra/model/isca/field_table`:

```
"TRACER", "atmos_mod", "co2tr"
          "longname", "my tracer"
          "units",    "kg/kg"
          "numerical_representation", "grid"
          "advect_vert", "finite_volume_parabolic"
          "robert_filter", "on"
          "profile_type", "fixed", "surface_value=0.0" /
```

   A block is `"TRACER", "<model>_mod", "<name>"`, then `"method_type", "method_name"[, "control string"]` lines, and ends with `/`.

2. In Fortran (cf. `spectral_dynamics.F90:375`, `atmos_param/hs_forcing/hs_forcing.F90:247-262`):

```fortran
use tracer_manager_mod, only: get_tracer_index, get_number_tracers, query_method, NO_TRACER
use field_manager_mod,  only: MODEL_ATMOS, parse
n_co2 = get_tracer_index(MODEL_ATMOS, 'co2tr')            ! case-insensitive; NO_TRACER (=1-huge(1)) if absent
if (n_co2 == NO_TRACER) call error_mesg('my_mod','co2tr not in field_table',FATAL)
call get_number_tracers(MODEL_ATMOS, num_prog=ntr)
if (query_method('tracer_sms', MODEL_ATMOS, n_co2, scheme, params)) then
   if (parse(params,'sink',value) == 1) sink = value     ! "tracer_sms","on","flux=1.e-5,sink=1.e-6"
endif
dt_tracers(:,:,:,n_co2) = dt_tracers(:,:,:,n_co2) + my_tendency   ! physics tendency array (is:ie,js:je,nlev,ntr)
```

What a prognostic tracer gets automatically from `spectral_dynamics_init` (:319-372):
- Horizontal advection: `grid` gives van Leer, `spectral` gives spectral transport.
- Vertical advection from `advect_vert`, and the Robert filter coefficient.
- A restart variable in `atmosphere.res` (`atmos_spectral/driver/solo/atmosphere.F90:372`).
- A `'dynamics'` diagnostic named after the tracer (`spectral_dynamics.F90:1733`).

`sphum` (or else `mix_rat`) is special: its index becomes `nhum`. If neither exists the model runs dry (`spectral_dynamics.F90:375-385`).

### 3.4 Read a time-varying input netCDF file (ozone, SST, CO2, ...)
From `atmos_param/socrates/interface/socrates_interface.F90:411` and `:1287`, and `atmos_spectral/driver/solo/mixed_layer.F90:323,347`:

```fortran
use interpolator_mod, only: interpolate_type, interpolator_init, interpolator, interpolator_end, ZERO, CONSTANT
type(interpolate_type), save :: o3_interp
! init: lonb/latb = 2-D cell-edge lon/lat in RADIANS, shape (ie-is+2, je-js+2)
call interpolator_init(o3_interp, trim(ozone_file_name)//'.nc', lonb, latb, data_out_of_bounds=(/ZERO/))
! each step: 3-D field interpolated in time, horizontally, and to model full levels using p_half (Pa)
call interpolator(o3_interp, Time, p_half, ozone_in, trim(ozone_field_name))
! 2-D field (e.g. SST): call interpolator(sst_interp, Time, t_surf, trim(sst_file))
! end: call interpolator_end(o3_interp)
```

Requirements on the file, all enforced in `interpolator_init` (`atmos_shared/interpolator/interpolator.F90:296-1067`):
- **Location and name.** The path is always `'INPUT/'//file_name` (:363), held in a `character(len=64)` (:325).
- **Horizontal axes.** They must be named exactly `lon`/`lat` (and optionally `lonb`/`latb`), with units that start with `degree` or `radian`.
- **Vertical axis.** Either `pfull`/`phalf` (Pa, or `hPa`/`mb`, which are scaled by 100) or `sigma_full`/`sigma_half`.
- **Time axis.** Units must be `days since YYYY-...` or `months since ...`.
  - Year `0000` means a climatological (periodic) year (:545).
  - Any other year is a timeseries, and its `calendar` attribute must match the model calendar (FATAL otherwise, :582).
- **No time axis** means the field is constant in time (`NOTIME`, :902).
- **Out-of-range levels.** `data_out_of_bounds=(/CONSTANT/)` extends the end values; `(/ZERO/)` fills with zero.
- **Horizontal method.** Set by `interpolator_nml:interp_method`: `conserve_latlon` (default), `conserve_great_circle` or `bilinear` (:798-829).

### 3.5 Write and read a restart
Isca uses the simple filename form of `write_data`/`read_data`, not `register_restart_field`/`save_restart`. From `mixed_layer.F90:328-334` and `:822-826`:

```fortran
use fms_mod, only: read_data, write_data, nullify_domain, file_exist
use spec_mpp_mod, only: grid_domain        ! mixed_layer.F90:49 (transforms_mod also re-exports it)
! init
if (file_exist('INPUT/mixed_layer.res.nc')) then
   call nullify_domain()
   call read_data('INPUT/mixed_layer.res', 't_surf', t_surf, grid_domain)   ! '.nc' optional; reads this PE's slab
endif
! end
call nullify_domain()
call write_data('RESTART/mixed_layer.res', 't_surf', t_surf, grid_domain)
```

How it behaves:
- `write_data` **only buffers**. The netCDF file is written in `fms_io_exit` (`shared/fms/fms_io.F90:533`), which `atmos_model.F90:141` calls after every `*_end`.
- Writing the same field name again appends a time level (`fms_io.F90:907-922`, maximum 20). That is how `atmosphere.F90:365-373` stores both leapfrog levels, and why they are read back with `read_data(..., timelevel=nt)` (`atmosphere.F90:214`).
- Integer scalars have no `read_data` interface; Isca stores them as a real array (`atmosphere.F90:208-212`).
- Data must be exactly compute-domain or data-domain sized (`fms_io.F90:968-975`).
- Python tars `RESTART/` into `restarts/resNNNN.tar.gz` (`experiment.py:337,356-358`) and unpacks it into the next run's `INPUT/` (`experiment.py:242-252`).

### 3.6 Parallel-safe global reductions
```fortran
use mpp_mod, only: mpp_max, mpp_sum, mpp_min
max_speed = maxval(speed);  call mpp_max(max_speed)        ! spectral_dynamics.F90:1919-1920 (scalar only)
call mpp_sum(cflerr)                                         ! scalar sum, vert_advection.F90:492
call mpp_sum(arr, size(arr))                                 ! array sum needs explicit length (mpp_sum.inc MPP_SUM_2D_)
gmean = area_weighted_global_mean(field2d)                   ! transforms_mod (spectral) / column_grid_mod (column)
```

- `mpp_max`/`mpp_min` act on scalars only: `MPI_ALLREDUCE` of length 1 (`shared/mpp/include/mpp_reduce_mpi.h:22-38`). The result is broadcast to every PE.
- `mpp_sum` is an `MPI_ALLREDUCE` (`mpp_sum_mpi.h:22-46`). Its result depends on summation order, so it is not bit-reproducible across PE counts.
- `area_weighted_global_mean` (`atmos_spectral/tools/transforms.F90:1059`) gathers the global field on every PE with `mpp_global_field` and then sums. It is decomposition-independent but costly.
- `global_integral_mod::mass_weighted_global_integral` (`atmos_spectral/model/global_integral.F90:78`) builds on it.

### 3.7 Print or log from the root PE only
```fortran
if (mpp_pe() == mpp_root_pe()) write(stdlog(), nml=my_nml)          ! dry_convection.f90:71
if (mpp_pe() == mpp_root_pe()) print *, 'diagnostic message'
call error_mesg('my_mod', 'something is wrong', FATAL)              ! WARNING / NOTE also valid
```

- `stdlog()` writes `logfile.000000.out` on the root PE. On other PEs it returns a unit open on `/dev/null`, unless the code is built with `-DNO_DEV_NULL` (`shared/mpp/mpp.F90:1136-1140`, `include/mpp_util.inc:102-128`).
- `stdout()` on non-root PEs returns `stdlog()` (`mpp_util.inc:64-69`).
- Consequences for `error_mesg`, which goes to `mpp_error_basic` (`shared/mpp/include/mpp_util_mpi.inc:31-79`):
  - A **NOTE from a non-root PE disappears**.
  - WARNING and FATAL go to stderr from every PE.
  - FATAL calls `MPI_ABORT`.
- `fms_error_handler(routine, msg, err_msg)` (`fms.F90:566`) copies the message into `err_msg` and returns `.true.` if the caller supplied `err_msg`. Otherwise it is FATAL.

Timing clocks follow the pattern of `atmos_param/ras/moist_processes.f90:1865-1869`: `id = mpp_clock_id('name', grain=CLOCK_MODULE)`, then `mpp_clock_begin(id)` / `mpp_clock_end(id)`. A clock only reports if `fms_nml:clock_grain` is at least as fine as its grain (`fms.F90:398-418`).

### 3.8 Time arithmetic
```fortran
use time_manager_mod, only: time_type, set_time, get_time, length_of_year, length_of_day, operator(+), operator(-)
Time_step = set_time(dt_atmos, 0)              ! (seconds, days[, ticks]); normalised so 0<=seconds<86400
call get_time(Time, seconds, days)             ! always pass days for model times (see Gotchas)
call get_time(length_of_year(), year_in_s)     ! two_stream_gray_rad.F90:488-490
day_in_s = length_of_day()                     ! real seconds; = SECONDS_PER_SOL only under NO_CALENDAR
Time_next = Time + Time_step;  nsteps = Run_length / Time_step   ! integer division of time_types
```

- `time_type` holds `days`, `seconds` and `ticks` (`time_manager.F90:166-172`). A "day" is always 86400 s: `seconds_per_day = SECONDS_PER_DAY` (:159), whatever the planet's rotation.
- Negative times are FATAL (:310-315).
- Calendar constants (:151-153): `NO_CALENDAR=0`, `THIRTY_DAY_MONTHS=1`, `JULIAN=2`, `GREGORIAN=3`, `NOLEAP=4`.

### 3.9 Saturation vapour pressure
```fortran
use sat_vapor_pres_mod, only: compute_qs, lookup_es, escomp
call compute_qs(tin, pfull, qsat, hc=hc, dqsdT=dqsat)    ! lscale_cond.F90:145; qs = eps*es/(p-(1-eps)es)
call lookup_es(t_surf, es)                              ! Pa, from table
```

The module initialises itself on first use. `EPSILO = RDGAS/RVGAS` and `ZVIR` are computed at that point (`shared/sat_vapor_pres/sat_vapor_pres.F90:2301-2302`), so they pick up `constants_nml` values.

---

## 4. Data/config flow

```
input.nml ──(mpp_init→read_input_nml, whole file broadcast as input_nml_file)──► every *_nml read
   └─ exception: constants_init opens input.nml directly via open_file (constants.F90:307)
diag_table ──read_ascii_file('diag_table') in parse_diag_table (diag_table.F90:399)──► files/fields lists
field_table ──field_manager_init ('field_table', field_manager.F90:644)──► tracer_manager (register_tracers)
INPUT/atmos_model.res (ASCII date + calendar) ──► atmos_model.F90:198-203
INPUT/*.res.nc ──read_data──► atmosphere, spectral_dynamics, mixed_layer, ... restarts
INPUT/<file>.nc ──interpolator_init/interpolator──► ozone, CO2, SST, local heating, ...
INPUT/<topog>.nc / INPUT/land.nc ──read_data──► spectral_init_cond (topography_option='input'), idealized_moist_phys (land_option='input')
RESTART/*.res(.nc), RESTART/atmos_model.res ◄── write_data buffered → fms_io_exit; atmos_model_end (atmos_model.F90:400-406)
<file>.nc diagnostics ◄── diag_manager (one per diag_table file line; per-PE pieces are joined with mppnccombine, which compile.sh:37-46 builds)
```

**diag_table format.** Parsed by `shared/diag_manager/diag_table.F90:355-529` and written by `src/extra/python/isca/diagtable.py:4-30`.

Header lines:
- Line 1 is the global title.
- Line 2 is the base date. Python writes `0001 1 1 0 0 0` when a calendar is set and `0 0 0 0 0 0` otherwise.
- With NO_CALENDAR, year and month must both be 0 (`atmos_model.F90:259-261`).
- With a calendar, year, month and day must be non-zero (`diag_table.F90:418-421`).

A line is a **file line** if its second comma-separated token reads as an integer (`is_a_file`, :878). The six tokens are (:643):

| Token | Meaning |
|---|---|
| `"name"` | Output file name |
| `output_freq` | Interval; `0` = every send (EVERY_TIME), `-1` = end of run (`diag_data.F90:102-103`) |
| `"output_freq_units"` | `seconds`/`minutes`/`hours`/`days`/`months`/`years` (:972-991) |
| `format` | 1 or 2 accepted (:695); Python writes 1 |
| `"time_units"` | Units of the time axis |
| `"long_name"` | Description |

Optional new-file-frequency fields may follow.

Every other line is a **field line** with eight tokens (:798):

| Token | Meaning |
|---|---|
| `"module"` | Must equal the Fortran `mod_name` |
| `"field"` | Name given to `register_diag_field` |
| `"output_name"` | Name in the output file |
| `"file"` | Which file line it belongs to |
| `"all"` | Time sampling |
| `time_method` | `.true.`/`mean`/`average`/`avg` average; `.false.`/`none`/`point` instantaneous; `max`/`min` (output name gets a `_max`/`_min` suffix); `diurnalNN` (`diag_util.F90:1420-1470`). Files with frequency `0` force `point` (:1422) |
| `"none"` (or a region spec) | Spatial operation |
| `pack` | 1 = 64-bit, 2 = 32-bit (Python's choice), 4/8 = packed (`diag_output.F90:345-350`) |

`#` begins a comment.

---

## 5. Infrastructure namelists users actually change

The full lists and defaults are in `../generated/namelists.md`. Groups set in `exp/test_cases`:

- **`main_nml`** (`atmos_model.F90:111-112`). Sets `dt_atmos` (required, FATAL if 0), the run length (`days/hours/minutes/seconds`), `calendar` and `current_date`/`current_time`.
  - `calendar` accepts only `julian|noleap|thirty_day|no_calendar` (:205-215). `gregorian` is rejected even though time_manager supports it.
  - The run length must be a whole multiple of `dt_atmos` (:327).
- **`fms_nml`** (`fms.F90:291`): `domains_stack_size` (e.g. 600000), `clock_grain`, `print_memory_usage`, `warning_level`.
- **`fms_io_nml`** (`fms_io.F90:385`): test cases set `threading_write='single'`, `fileset_write='single'`, which gives one restart file instead of per-PE pieces.
- **`diag_manager_nml`** (`diag_manager.F90:2794`): `mix_snapshot_average_fields`, `max_output_fields`/`max_input_fields` (default 300), `max_files` (31), `max_axes` (60), `do_diag_field_log`.
- **`constants_nml`** (`constants.F90:283-284`), for planetary setups such as `exp/test_cases/socrates_mars/socrates_mars_test_case.py:207-217`.
  - Settable: `radius, grav, omega, rotation_period, orbital_period, pstd, pstd_mks, rdgas, kappa, solar_const, earthday_multiple, es0, rvgas, hlv, hlf, tfreeze, triple_point_pres, dens_vapor`.
  - Derived in `constants_init` (:300-346):
    - `rotation_period>0` overrides `omega = 2π/rotation_period` (:318).
    - `CP_AIR = RDGAS/KAPPA` (:339), `CP_VAPOR = 4·RVGAS`, `HLS = HLV+HLF`.
    - `orbital_rate = 2π/orbital_period`.
    - `SECONDS_PER_SOL = |2π/(orbital_rate−omega)|`, or `86400·EARTH_OMEGA/omega` if `earthday_multiple` (:330-337).
  - Everything else, including `SECONDS_PER_DAY`, `STEFAN`, `WTM*`, `RADCON*`, `RHOAIR` and `DENS_H2O`, is a `parameter`.
  - The Mars/Titan-related history: commits `79d3e42` (rdgas/kappa/cp_air made variables) and `34e923c` (vapour constants made namelist-settable).
- **`sat_vapor_pres_nml`** (`sat_vapor_pres.F90:551-556`).
  - `do_simple=.true.` replaces the Smithsonian/Goff-Gratch table (`sat_vapor_pres_k.F90:331-381`, ice below `TFREEZE`, blended −20…0 °C) with Clausius-Clapeyron: `es = ES0·triple_point_pres·exp(−HLV/RVGAS·(1/T−1/TFREEZE))` (`sat_vapor_pres_k.F90:233-252`). This form is usable for any condensable once `constants_nml` sets `hlv/rvgas/tfreeze/triple_point_pres`.
  - Table range: `tcmin/tcmax` (°C, INTEGER), or `tcmin_simple/tcmax_simple` (default −173/350) when `do_simple`.
  - `construct_table_wrt_liq[_and_ice]` builds the extra tables needed by `compute_qs(..., es_over_liq=...)`.
  - `use_exact_qs` uses `qs = (1+zvir·q)·eps·es/p` when `q` is passed.
  - `do_not_calculate` makes every routine return immediately (:576 etc.).
- **`interpolator_nml`** (`interpolator.F90:232`): `interp_method`, `read_all_on_init`.
- **`spectral_init_cond_nml`** (`topography_option = flat|input|interpolated|gaussian`, `atmos_spectral/init/spectral_init_cond.F90:181-305`) and **`gaussian_topog_nml`** (`height, olon, olat, wlon, wlat, rlon, rlat` arrays, `shared/topography/gaussian_topog.F90:83-91`) are how topography is supplied.
  - `topography_nml:topog_file/water_file` (default `DATA/navy_*.data`) is used only by `topography_option='interpolated'` and by `mg_drag`'s `get_topog_stdev`.

---

## 6. CPP-conditional behaviour

The base flags for every build are `-Duse_libMPI -Duse_netCDF -Duse_LARGEFILE -DINTERNAL_FILE_NML -DOVERLOAD_C8` (`src/extra/python/isca/templates/compile.sh:66,72`). Per-build extras are in `../generated/builds.md`.

| Macro | Effect |
|---|---|
| `INTERNAL_FILE_NML` | Namelists are read from the broadcast `input_nml_file` buffer, not by every PE opening `input.nml`. Each module's `#ifdef INTERNAL_FILE_NML` branch is live and the `#else` branch is dead. `open_namelist_file` can warn if called (`fms_io.F90:4243`, only when `show_open_namelist_file_warning`). Also selects the `read_input_nml` call inside `mpp_init` (`mpp_comm_mpi.inc:91-95`). |
| `use_libMPI` | `mpp_comm.inc` includes `mpp_comm_mpi.inc` rather than `_sma.inc` or `_nocomm.inc`. So the real `mpp_init`, `mpp_sum`, `mpp_max` and `mpp_error_basic` live in `mpp_comm_mpi.inc`, `mpp_sum_mpi.h`, `mpp_reduce_mpi.h` and `mpp_util_mpi.inc` (`shared/mpp/include/mpp_comm.inc:1-7`). |
| `use_netCDF` | Enables the netCDF paths in `mpp_io` (read/write of `.nc`). Without it, fms_io cannot read restarts or interpolator files. |
| `OVERLOAD_C8` | Adds complex(8) specifics to `read_data`/`write_data` (`fms_io.F90:239,257`) and to mpp transmit/sum. The spectral core needs these for complex spectral arrays. |
| `use_LARGEFILE` | 64-bit-offset netCDF files. |
| `NO_DEV_NULL` | Sends non-root-PE log output to `._mpp.nonrootpe.msgs` instead of `/dev/null` (`mpp.F90:1136-1140`). Not set by default. |
| `NO_QUAD_PRECISION` | Switches the interpolator's internal real kind (`interpolator.F90:220-225`). |
| `MAXFIELDS_`, `MAXFIELDMETHODS_` | field_manager limits, default 150 (`field_manager.F90:23-28`). |
| `MARS_GCM` | Blocks in `atmos_model.F90:266,298,386` that drop minutes from dates. **No build or Python template defines it**, so these blocks are dead code in Isca. |
| `test_*` (`test_interp`, `test_mpp`, `test_diag_manager`, ...) | Unit-test `program`s embedded at the bottom of many shared files. Never compiled by Isca. |

---

## 7. Gotchas

1. **Some namelist typos are silently ignored.** Under `INTERNAL_FILE_NML`, `fms_nml` (`fms.F90:366-367`), `fms_io_nml` (`fms_io.F90:445-446`), `mpp_nml` (`mpp_comm_mpi.inc:94-95`) and `mpp_io_nml` (`mpp_io_misc.inc:77-79`) are read **without `check_nml_error`**. A misspelt variable aborts the read with no message, and the remaining variables keep their defaults.
   - Groups that do call `check_nml_error` (almost all physics, `sat_vapor_pres_nml`, `constants_nml`, `diag_manager_nml`) FATAL on a bad variable or type.
   - A **misspelt group name** gives EOF and is silently ignored everywhere (`fms.F90:662`).
2. **Integer namelist variables reject Python floats.** f90nml writes `350.` as `350.0`, and gfortran then FATALs with "Unknown namelist, or mistyped namelist variable". Example: `sat_vapor_pres_nml:tcmax` (commit `c0a248f`, `exp/test_cases/socrates_mars/socrates_mars_test_case.py:151`).
3. **`tcmin/tcmax` do nothing when `do_simple=.true.`.** They are overwritten by `tcmin_simple/tcmax_simple` (`sat_vapor_pres.F90:2307-2310`). The socrates_mars test case sets `tcmin=-223` together with `do_simple=True` (`socrates_mars_test_case.py:149-150`), so the effective lower limit is still −173 °C.
   - Out-of-table temperatures are FATAL by default.
   - When `err_msg` is passed, `compute_qs` instead returns `qs=-999` (`sat_vapor_pres_k.F90:529-536`).
   - With `do_not_calculate`, outputs are left **undefined**: they are `intent(out)` and never assigned.
4. **NO_CALENDAR vs interpolator.** Under `NO_CALENDAR`, `get_date` is FATAL (`time_manager.F90:1689`) and so is `days_in_year` (:3014).
   - A climatology file with more than one time slice calls `time_interp(..., modtime=YEAR)` (`interpolator.F90:1285,1603`), which calls `get_date` (`time_interp.F90:709`). It therefore crashes.
   - A dated timeseries file hits the calendar-mismatch FATAL (:582).
   - So under NO_CALENDAR only files with **no time axis or a single slice** work.
   - But only NO_CALENDAR gives planetary years and days: `length_of_year()` = `orbital_period` (`time_manager.F90:2909,2919-2927`) and `length_of_day()` = `SECONDS_PER_SOL` (:2865-2875).
   - With any real calendar these stay Earth values (360 days for `thirty_day`), whatever `constants_nml` says. Seasonal forcing files and non-Earth orbits therefore conflict.
   - Supporting evidence: every test case that reads ozone, SST, CO2 or heating files uses `calendar='thirty_day'`. Among the NO_CALENDAR cases, giant_planet sets `do_read_ozone` with RRTM switched off, and socrates_mars sets it to False. A no-time `input/rrtm_input_files/ozone_1990_notime.nc` ships alongside `ozone_1990.nc`.
5. **`constants_init` is special.**
   - It runs before `fms_init` (`atmos_model.F90:115-116`).
   - It always opens `input.nml` itself (`constants.F90:307`), never `input_nml_file` or `input_<pelist>.nml`.
   - The default `RADIUS` is **6376.0e3** (:258), although the doc comment (:52) says 6371e3.
   - `RADCON`, `RADCON_MKS` (:203-204) and `WTMH2O` (:171) are frozen at Earth `GRAV/CP_AIR/RDGAS`.
6. **`get_time(Time, seconds)` without `days`** returns total seconds. It FATALs on 32-bit overflow, i.e. beyond about 24855 days (`time_manager.F90:515-522`). Always pass `days` for model times.
7. **Diag files cannot mix averaged and instantaneous non-static fields** unless `mix_snapshot_average_fields=.true.`; mixing them is FATAL at file open (`diag_util.F90:1728-1738`). Python's `add_field` defaults to `time_avg=False`.
   - diag_table lines are cut to 256 characters (`diag_table.F90:374`).
   - A duplicate (module, field, file) entry is FATAL (`check_duplicate_output_fields`, `diag_table.F90:523-527`).
8. **Restart calendar wins.** If `INPUT/atmos_model.res` exists, its date and calendar override `main_nml:calendar/current_date` (`atmos_model.F90:198-203`). Changing the calendar on a restart therefore has no effect.
9. **`input.nml` line length.** `INPUT_STR_LENGTH=512` (`mpp.F90:1185`; the comment in `mpp_util.inc:1273` says 256). Any line of 512 characters or more is FATAL in `read_ascii_file` (`mpp_util.inc:1406`). This can be hit by long list-valued namelist entries.
10. **Interpolator file names.** The full `'INPUT/'//name` must fit in 64 characters (`interpolator.F90:325`). If it does not, the truncated name produces a misleading "Data file ... does not exist" FATAL (:370).
11. **Decomposition.** `lat_max` must be divisible by `npes`, otherwise it is FATAL (`atmos_spectral/tools/spec_mpp.F90:69-75`). Zonal operations are PE-local; meridional or global ones need `mpp_*` or `mpp_global_field`. See §3.0.
12. **`write_data` and `read_data` with a domain.** If you omit the `domain` argument, any domain previously set with `set_domain` (`Current_domain`) is used implicitly (`fms_io.F90:831-835`, `3136-3140`). If no domain is set either, the call is treated as non-decomposed. Isca's convention is to call `nullify_domain()` and pass `grid_domain` explicitly.
    - A file name can take at most 400 fields (`fms_io.F90:145`).
    - At most 40 files can be open for writing (`max_files_w`, `fms_io.F90:377`).
13. **NOTE-level messages from non-root PEs are invisible** (§3.7). Use WARNING when debugging a single PE.
14. **Two different `area_weighted_global_mean`s** exist: `transforms_mod` and `column_grid_mod` (`atmos_column/column_grid.F90:413`). Builds choose between them with `#ifdef COLUMN_MODEL` (e.g. `rrtm_radiation.F90:566-568`).
15. **Topography file shape check** in `spectral_init_cond.F90:186` uses `.or.` where `.and.` is meant, so a file that matches in only one dimension gets through to `read_data`. This lives in the dynamical core, not in shared/, but it bites when supplying `INPUT/` topography.

---

## 8. Graph discrepancies

> **Status (extractor updated after this section was written):** Both items are **fixed**. Where a procedure has duplicate definitions in mutually exclusive CPP branches, the extractor now keeps the one consistent with Isca's default flags (`use_libMPI`, `use_netCDF`, ...), so for example `mpp_sum_real8` points at `mpp_sum_mpi.h`. Separate `program test` units are now separate nodes, each with its own file. They are guarded by `#ifdef test_*` and never compiled by Isca. The items below record what the doc author originally observed.

- **mpp procedures point at variants Isca never compiles.** `graph.json` resolves:
  - `mpp_mod::mpp_init` → `shared/mpp/include/mpp_comm_sma.inc:33`
  - `mpp_sum_real8` (and siblings) → `mpp_sum_sma.h:22`
  - `mpp_max_real8` → `mpp_reduce_sma.h:22`
  - the `mpp_error_basic` specific of `mpp_error` → `mpp_util_sma.inc:31`
  - `mpp_set_stack_size` → `mpp_comm_sma.inc:308`

  These are the SHMEM/SMA or no-comm variants. Isca builds with `-Duse_libMPI` and without `use_libSMA` (`mpp_comm.inc:1-7`). The compiled definitions are `mpp_comm_mpi.inc:33` (`mpp_init`), `mpp_sum_mpi.h:22`, `mpp_reduce_mpi.h:22` and `mpp_util_mpi.inc:31`. The graph seems to merge the three same-named variants into one node and keep the first location it found. Call edges *out of* `mpp_init` do carry `[cpp: else-if(defined(use_libMPI))]` tags, so they are usable once you filter on the tag.
- **Separate `program test` units are merged into one node.** The test programs embedded in `interpolator.F90:3359+`, `diag_manager.F90` and `time_manager.F90` (and others guarded by `#ifdef test_*`) all appear as a single `test` node anchored at `atmos_param/monin_obukhov/monin_obukhov_kernel.F90:868`. `callers constants_init` and `usedby axis_utils_mod/fft_mod/time_interp_mod` therefore list a spurious `test` program in `monin_obukhov_kernel.F90`. None of these is compiled by Isca.
- No disagreement was found for the physics-facing edges checked with `query.py`. Those were: callers of `interpolator_init` (hs_forcing, rrtm, socrates, two_stream, mixed_layer, shallow_dynamics), callees of `fms_init`, callers of `constants_init`, and users of `sat_vapor_pres_mod`, `topography_mod`, `tridiagonal_mod` and `fft_mod`.
