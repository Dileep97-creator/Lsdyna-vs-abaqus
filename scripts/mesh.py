"""Quarter-symmetry hex mesh: uniform target block and butterfly-meshed sphere."""
import numpy as np
import config as c


def target(h):
    """Uniform quarter of the cube, as in the paper (h = 100 mm / cells)."""
    xs = np.linspace(0, c.BLOCK / 2, round(c.BLOCK / 2 / h) + 1)
    zs = np.linspace(-c.BLOCK, 0, round(c.BLOCK / h) + 1)      # top face at z = 0
    nx, nz = len(xs), len(zs)
    z, y, x = np.meshgrid(zs, xs, xs, indexing="ij")
    nodes = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
    k, j, i = np.meshgrid(np.arange(nz-1), np.arange(nx-1), np.arange(nx-1), indexing="ij")
    a = (i + j * nx + k * nx * nx).ravel()
    q = np.column_stack([a, a + 1, a + 1 + nx, a + nx])
    return nodes, np.hstack([q, q + nx * nx])


def det(p):
    """Smallest corner Jacobian of a hexahedron."""
    out = []
    corners = [(0,1,3,4), (1,2,0,5), (2,3,1,6), (3,0,2,7),
               (4,7,5,0), (5,4,6,1), (6,5,7,2), (7,6,4,3)]
    for o, a, b, d in corners:
        out.append(np.dot(np.cross(p[a]-p[o], p[b]-p[o]), p[d]-p[o]))
    return min(out)


def sphere(h):
    R = c.D / 2
    half = 0.5 * R                                  # half edge of the core cube
    n = 2 * max(2, round(half / h))                 # even, so symmetry planes exist
    nr = max(3, round((R - half) / h))
    g = np.linspace(-1, 1, n + 1)
    index, nodes, elems = {}, [], []

    def nid(p):
        key = tuple(np.round(p, 7))
        if key not in index:
            index[key] = len(nodes)
            nodes.append(p)
        return index[key]

    def add(corner_points):
        p = np.array(corner_points)
        if p.mean(0)[0] < 0 or p.mean(0)[1] < 0:    # keep the x>0, y>0 quarter
            return
        if det(p) < 0:
            p = p[[4, 5, 6, 7, 0, 1, 2, 3]]
        elems.append([nid(q) for q in p])

    for i in range(n):
        for j in range(n):
            for k in range(n):
                add([half * np.array([g[i+a], g[j+b], g[k+d]])
                     for d in (0, 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    for axis in range(3):
        for sign in (-1, 1):
            def point(u, v, t):
                q = np.empty(3)
                q[axis], q[(axis+1) % 3], q[(axis+2) % 3] = sign, u, v
                return (1 - t) * half * q + t * R * q / np.linalg.norm(q)
            for i in range(n):
                for j in range(n):
                    for m in range(nr):
                        add([point(g[i+a], g[j+b], (m+d) / nr)
                             for d in (0, 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    pts = np.array(nodes) + [0, 0, R + c.GAP]
    return pts, np.array(elems)
