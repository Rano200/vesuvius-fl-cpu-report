# usage: blind.py SRC_ZARR DST_ZARR   (layers in order default_rng(358).permutation(17))
import sys, shutil, numpy as np, zarr
src, dst = sys.argv[1:3]
shutil.copytree(src, dst)
a = zarr.open(f'{src}/0', mode='r'); n = a.shape[0]
perm = np.random.default_rng(358).permutation(n)
b = zarr.open(f'{dst}/0', mode='r+')
b[:] = a[:][perm]
print('perm', perm.tolist())
