#!/usr/bin/env python3
"""Write a dummy cloud-locking input file for the simcloud scheme.

Creates a 3-D cf(pfull, lat, lon) field on a spectral grid (default T42:
128 lon x 64 Gaussian lat), with uniform zonal bands of cloud fraction
CLOUD_AMOUNT (default 15-45 deg in each hemisphere) present only at low-cloud
levels (pfull > LOW_CLOUD_TOP_PA, matching the p > 7e4 Pa low-cloud bin used
by cloud_cover_diags). Elsewhere cf is zero.

Grid latitudes and cell bounds come from Isca's own tools
(src/extra/python/scripts/gauss_grid.py and resolutions.py), so the file
matches the model grid exactly. Requirements learned from debugging:
latb/lonb must span the full globe (the interpolator's conserve scheme needs
bounds to the poles), cf must be declared (pfull, lat, lon), and pfull must
be ascending in pressure with positive="down" (cf. input/rrtm_input_files/
ozone_1990.nc).

Usage:
    pixi run python make_cloud_locking_dummy.py [--out OUT.nc] [--bands S1,N1,S2,N2,...]
"""
import argparse
import os
import sys

import numpy as np
from netCDF4 import Dataset

# Isca's own grid tools live here:
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)),
                                '..', '..', '..', 'src', 'extra', 'python', 'scripts'))
import gauss_grid as gg

# Grid and field configuration (T42)(
NLAT, NLON = 64, 128
NUM_LEVELS = 25

P_FULL_HPA = [50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0,
              500.0, 550.0, 600.0, 650.0, 700.0, 730.0, 760.0, 790.0, 820.0,
              850.0, 875.0, 900.0, 925.0, 950.0, 975.0, 1000.0]
LOW_CLOUD_TOP_PA = 7.0e4              # low cloud = p > 7e4 Pa (cloud_cover_diags)
CLOUD_AMOUNT = 1.0
DEFAULT_BANDS = [(-45.0, -15.0), (15.0, 45.0)]   # one band in EACH hemisphere


def parse_bands(text):
    """Parse 'S1,N1,S2,N2,...' into a list of (south, north) band tuples."""
    vals = [float(v) for v in text.split(',')]
    if len(vals) % 2 != 0:
        raise ValueError('bands must be given as S1,N1,S2,N2,... pairs')
    return [(vals[i], vals[i + 1]) for i in range(0, len(vals), 2)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out', default='cloud_locking_t42.nc',
                        help='output netCDF file name')
    parser.add_argument('--bands', default=None,
                        help='latitude bands as S1,N1,S2,N2,... in degrees, '
                             'e.g. "-45,-15,15,45" (default: 15-45 deg in each hemisphere)')
    args = parser.parse_args()
    bands = parse_bands(args.bands) if args.bands else DEFAULT_BANDS

    nlat, nlon = NLAT, NLON
    latitudes, lat_bounds = gg.gaussian_latitudes(nlat // 2)
    longitudes = np.arange(0.5 * 360.0 / nlon, 360.0, 360.0 / nlon)
    lonb = np.arange(0.0, 360.0 + 0.5 * 360.0 / nlon, 360.0 / nlon)
    latb = np.append(lat_bounds[:, 0], 90.0)

    # cf(pfull, lat, lon): 1.0 inside a band at low-cloud levels, else 0
    pfull = np.asarray(P_FULL_HPA)
    in_band = np.zeros(nlat, dtype=bool)
    for south, north in bands:
        in_band |= (latitudes >= south) & (latitudes <= north)
    cloudy_level = pfull * 100.0 > LOW_CLOUD_TOP_PA
    cf = np.where(cloudy_level[:, None, None] & in_band[None, :, None],
                  CLOUD_AMOUNT, 0.0).astype('f4')

    with Dataset(args.out, 'w', format='NETCDF3_CLASSIC') as nc:
        nc.createDimension('lon', nlon)
        nc.createDimension('lat', nlat)
        nc.createDimension('lonb', nlon + 1)
        nc.createDimension('latb', nlat + 1)
        nc.createDimension('pfull', NUM_LEVELS)

        lon = nc.createVariable('lon', 'f8', ('lon',))
        lon.units = 'degrees_east'
        lon.axis = 'X'
        lon[:] = longitudes
        lat = nc.createVariable('lat', 'f8', ('lat',))
        lat.units = 'degrees_north'
        lat.axis = 'Y'
        lat[:] = latitudes
        lonb_var = nc.createVariable('lonb', 'f8', ('lonb',))
        lonb_var.units = 'degrees_east'
        lonb_var[:] = lonb
        latb_var = nc.createVariable('latb', 'f8', ('latb',))
        latb_var.units = 'degrees_north'
        latb_var[:] = latb
        pfull_var = nc.createVariable('pfull', 'f8', ('pfull',))
        pfull_var.units = 'hPa'
        pfull_var.axis = 'Z'
        pfull_var.positive = 'down'
        pfull_var[:] = pfull

        cf_var = nc.createVariable('cf', 'f4', ('pfull', 'lat', 'lon'))
        cf_var.units = '1'
        cf_var.long_name = 'Prescribed cloud fraction for cloud-locking experiments'
        cf_var[:] = cf

    print(f'wrote {args.out}: {nlon}x{nlat} grid, bands {bands}, '
          f'cf={CLOUD_AMOUNT} at {int(cloudy_level.sum())} low levels')


if __name__ == '__main__':
    main()
