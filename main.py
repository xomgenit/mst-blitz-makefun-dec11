# Minimum Spanning Tree Blitz — packed-int Kruskal solver.
#
# Reads the single graph in /input/<id>.in, writes the exact MST total
# weight (or -1 when disconnected) to /output/<id>.out. Python 3.13,
# standard library only. Vertices are 0-based, weights are exact integers
# in [0, 2**62), and the answer may pass 2**63, so nothing is ever
# rounded through float and nothing is truncated to 64 bits.
#
# Speed plan (the whole game here is constant factors):
#   * parse once with C-level split + int conversion;
#   * pack each edge into ONE integer, key = (w << 34) | (u << 17) | v
#     (n <= 50000 < 2**16, so 17 bits hold each endpoint and the weight
#     keeps its full 62 bits). Sorting one list of ints beats sorting
#     one list of tuples, and the packed key sorts by weight first;
#   * Kruskal over the packed keys with an inline union-find (path
#     halving + union by size, no function calls in the hot loop);
#   * stop the moment n-1 tree edges are taken; cheap exits for the
#     one-vertex graph (answer 0) and for m < n-1 (disconnected, -1).
#
# Local timing (this VM, throttled, fresh process incl. interpreter
# start): practice case 17,600 vertices / 50,600 edges ~0.30s; a
# synthetic max case 50,000 vertices / 100,000 edges ~0.62s. The
# packed-int build beat a tuple-edge build by ~25% on both.

import os


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    head = data.split(None, 2)
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        answer = b"0"
    elif m < n - 1:
        answer = b"-1"
    else:
        nums = list(map(int, data.split()))
        keys = [
            nums[i + 2] << 34 | nums[i] << 17 | nums[i + 1]
            for i in range(2, len(nums), 3)
        ]
        keys.sort()
        parent = list(range(n))
        size = [1] * n
        par = parent
        sz = size
        total = 0
        taken = 0
        need = n - 1
        for key in keys:
            w = key >> 34
            u = (key >> 17) & 131071
            v = key & 131071
            ru = u
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            rv = v
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += w
                taken += 1
                if taken == need:
                    break
        answer = str(total).encode() if taken == need else b"-1"
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out"
    with open("/output/" + out_name, "wb") as f:
        f.write(answer + b"\n")


main()
