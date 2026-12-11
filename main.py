"""Minimum spanning tree solver (Kruskal) for make.fun MST Blitz.

Reads the single graph file in /input/<id>.in, writes the exact total
weight of a minimum spanning tree (or -1 if disconnected) to
/output/<id>.out. Python 3.13, standard library only.

Speed notes (CPU time is the score):
- Parse with bytes.split() + map(int, ...) (C-level).
- Sort edge *indices* by weight with sorted(range(m), key=ws.__getitem__)
  instead of sorting (w, u, v) tuples: sorting plain ints with a C key is
  ~25% faster than Timsort on 3-tuples, and no tuples are built.
- Iterative union-find with path halving + union by size; no recursion
  (a long chain would blow Python's recursion limit).
- All weights are exact Python ints (up to 2**62 - 1, totals past 2**63);
  never floats, never truncated.
"""

import os


def main():
    # Under the process driver the /input and /output mounts are stand-ins
    # via env vars; in the server's Docker sandbox they are real mounts.
    # Prefer the env vars when set, fall back to the literal paths.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    # The harness mounts exactly one case file in /input. Pick the .in
    # file explicitly (sorted, so a stray file can never shadow the case).
    in_names = sorted(n for n in names if n.endswith(".in"))
    in_name = in_names[0] if in_names else sorted(names)[0]
    in_path = os.path.join(in_dir, in_name)
    with open(in_path, "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        total = 0
    else:
        # nums layout: n, m, u0, v0, w0, u1, v1, w1, ...
        ws = nums[4::3]
        us = nums[2::3]
        vs = nums[3::3]
        order = sorted(range(m), key=ws.__getitem__)

        parent = list(range(n))
        size = [1] * n
        par = parent
        sz = size
        total = 0
        taken = 0
        need = n - 1

        for i in order:
            u = us[i]
            v = vs[i]
            # find root of u, path halving
            while par[u] != u:
                par[u] = par[par[u]]
                u = par[u]
            ru = u
            # find root of v, path halving
            while par[v] != v:
                par[v] = par[par[v]]
                v = par[v]
            rv = v
            if ru != rv:
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += ws[i]
                taken += 1
                if taken == need:
                    break
        if taken != need:
            total = -1

    stem = in_name[:-3] if in_name.endswith(".in") else in_name
    out_path = os.path.join(out_dir, stem + ".out")
    with open(out_path, "w") as f:
        f.write(str(total) + "\n")


if __name__ == "__main__":
    main()
