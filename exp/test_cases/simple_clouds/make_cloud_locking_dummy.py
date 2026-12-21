#!/usr/bin/env python3
"""Generate a dummy cloud-locking input file for the simcloud scheme.

Writes cloud_locking_t42.nc: a 3-D (lon, lat, pfull) cloud-fraction field on a
T42 grid (64 lon x 32 Gaussian lat), with a uniform zonal band of cloud
fraction CLOUD_AMOUNT between LAT_S and LAT_N, present only at low-cloud
levels (pfull > LOW_CLOUD_TOP_PA, matching the p > 7e4 Pa low-cloud bin used
by cloud_cover_diags). Elsewhere the field is zero.

Pure standard library; the netCDF file is produced via ncgen from CDL text.
Usage: python3 make_cloud_locking_dummy.py [output.nc]
"""
import math
import subprocess
import sys

NLON, NLAT = 64, 32                      # T42
NLEV = 25
# Pressure levels in hPa, surface to top (file pfull axis; interpolator
# converts hPa -> Pa and vertically interpolates to the model half levels).
P_FULL_HPA = [1000.0, 975.0, 950.0, 925.0, 900.0, 875.0, 850.0, 820.0, 790.0,
              760.0, 730.0, 700.0, 650.0, 600.0, 550.0, 500.0, 450.0, 400.0,
              350.0, 300.0, 250.0, 200.0, 150.0, 100.0, 50.0]
LOW_CLOUD_TOP_PA = 7.0e4                 # low cloud = p > 7e4 Pa (cloud_cover_diags)
LAT_S, LAT_N = -30.0, 30.0               # mid-tropical zonal band
CLOUD_AMOUNT = 0.8


def gaussian_latitudes(n):
    """Gaussian latitudes (degrees, ascending) for an n-point grid."""
    lats = []
    for i in range(1, n + 1):
        # Initial guess (Abramowitz & Stegun)
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1.0)
            x -= p1 / dp
            if abs(p1 / dp) < 1e-14:
                break
        lats.append(math.degrees(math.asin(x)))
    return sorted(lats)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'cloud_locking_t42.nc'
    lons = [360.0 * (i + 0.5) / NLON for i in range(NLON)]
    lats = gaussian_latitudes(NLAT)

    lines = [
        'netcdf cloud_locking_t42 {',
        'dimensions:',
        f'\tlon = {NLON} ;',
        f'\tlat = {NLAT} ;',
        f'\tpfull = {NLEV} ;',
        'variables:',
        '\tdouble lon(lon) ;',
        '\t\tlon:units = "degrees_east" ;',
        '\t\tlon:axis = "X" ;',
        '\tdouble lat(lat) ;',
        '\t\tlat:units = "degrees_north" ;',
        '\t\tlat:axis = "Y" ;',
        '\tdouble pfull(pfull) ;',
        '\t\tpfull:units = "hPa" ;',
        '\t\tpfull:axis = "Z" ;',
        '\t\tpfull:positive = "down" ;',
        '\tfloat cf(lon, lat, pfull) ;',
        '\t\tcf:units = "1" ;',
        '\t\tcf:long_name = "Prescribed cloud fraction for cloud-locking experiments" ;',
        'data:',
        ' lon = ' + ', '.join(f'{v:.6f}' for v in lons) + ' ;',
        ' lat = ' + ', '.join(f'{v:.6f}' for v in lats) + ' ;',
        ' pfull = ' + ', '.join(f'{v:.1f}' for v in P_FULL_HPA) + ' ;',
        ' cf =',
    ]
    # CDL data varies the LAST dimension (pfull) fastest and the FIRST
    # dimension (lon) slowest: loop lon outermost, pfull innermost.
    for i in range(NLON):
        for j, lat in enumerate(lats):
            in_band = LAT_S <= lat <= LAT_N
            vals = []
            for k, p in enumerate(P_FULL_HPA):
                cloudy_level = p * 100.0 > LOW_CLOUD_TOP_PA
                vals.append(f'{CLOUD_AMOUNT:.1f}' if (cloudy_level and in_band) else '0.0')
            sep = ' ;' if (i == NLON - 1 and j == NLAT - 1) else ','
            lines.append('  ' + ', '.join(vals) + sep)
    lines.append('}')
    cdl = '\n'.join(lines) + '\n'
    subprocess.run(['ncgen', '-o', out, '-'], input=cdl, text=True, check=True)
    print(f'wrote {out}')


if __name__ == '__main__':
    main()
