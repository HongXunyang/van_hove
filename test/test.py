import numpy as np
import matplotlib.pyplot as plt
import matplotlib.tri as mtri

H = np.array(...)    # your H points
K = np.array(...)    # your K points
E = np.array(...)    # fitted magnon energies

tri = mtri.Triangulation(H, K)

# Optional: mask skinny triangles (helps when points are nearly collinear in places)
triangles = tri.triangles
x = H[triangles]; y = K[triangles]
# triangle "flatness" proxy
area2 = np.abs((x[:,1]-x[:,0])*(y[:,2]-y[:,0]) - (x[:,2]-x[:,0])*(y[:,1]-y[:,0]))
mask = area2 < np.percentile(area2, 5)   # tweak
tri.set_mask(mask)

plt.figure(figsize=(5,4))
cf = plt.tricontourf(tri, E, levels=30)   # smooth-ish filled contours
plt.tricontour(tri, E, levels=10, linewidths=0.6, colors='k', alpha=0.35)
plt.scatter(H, K, c=E, s=40, edgecolor="white", linewidth=0.6)
plt.plot([0.25],[ -0.25], marker="x", markersize=9, mew=2, color="white")
plt.colorbar(cf, label="Magnon energy (meV)")
plt.xlabel("H (r.l.u.)"); plt.ylabel("K (r.l.u.)")
plt.tight_layout(); plt.show()