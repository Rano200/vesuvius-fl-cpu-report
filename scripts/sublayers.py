# usage: sublayers.py SRC_ZARR DST_ZARR START COUNT   -> OME-ish zarr with layers [START, START+COUNT)
import sys, shutil, json, zarr, os
src, dst, a, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(dst, exist_ok=True)
for f in ('.zgroup', '.zattrs'):
    if os.path.exists(f'{src}/{f}'): shutil.copy(f'{src}/{f}', f'{dst}/{f}')
s = zarr.open(f'{src}/0', mode='r')
d = zarr.open(f'{dst}/0', mode='w', shape=(n,) + s.shape[1:], chunks=(n,) + s.chunks[1:], dtype=s.dtype, compressor=s.compressor, fill_value=0)
d[:] = s[a:a + n]
print(src, '->', dst, a, n, d.shape)
