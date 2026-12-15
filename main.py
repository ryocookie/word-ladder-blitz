import os
import sys

# Bit mask with the low bit of every letter byte set, per word length;
# used to count differing letters between two codes.
_STARTS = {L: int.from_bytes(b"\x01" * L, "big") for L in range(3, 9)}


def solve_case(L, N, s, t, codes):
    # s, t: int codes (one byte per letter); codes: list of dict word codes.
    # Level-synchronized bidirectional BFS: whole frontier levels are
    # expanded, always the smaller frontier first, and the search stops
    # once the two frontier depths prove the best meeting found optimal.
    # Neighbours are produced by generating the 25 one-letter variants
    # per position; for dense, elongated searches wildcard buckets (words
    # grouped by the code with one byte cleared) are built instead, and
    # each bucket is scanned at most once per side, because the first
    # scan reaches every word in it.
    codeset = set(codes)
    shifts = [8 * (L - 1 - p) for p in range(L)]
    masks = [~(0xFF << sh) for sh in shifts]
    vals = [[c << sh for c in range(97, 123)] for sh in shifts]
    gen = list(zip(masks, vals))
    dist_f = {s: 0}
    dist_b = {t: 0}
    front_f = [s]
    front_b = [t]
    df = 0
    dg = 0
    best = None
    # Build buckets only when the search is dense, elongated, and far
    # from done: the two sides have not met yet although half the
    # dictionary is already visited, the frontier is wide, and the mean
    # degree (dictionary hits per expansion) is high. Then many
    # expansions remain and bucket scans repay the N*L build cost by
    # replacing 25*L mostly-missing lookups per expansion with L bucket
    # reads. Everything else stays with generation, which needs no
    # build at all.
    buckets = None
    expansions = 0
    hits = 0
    used_f = None
    used_b = None
    while front_f and front_b:
        if best is not None and df + dg >= best - 1:
            break
        if len(front_f) <= len(front_b):
            d = df + 1
            nxt = []
            append = nxt.append
            if buckets is None:
                for u in front_f:
                    expansions += 1
                    for mask, vl in gen:
                        base = u & mask
                        ov = u ^ base
                        for val in vl:
                            if val == ov:
                                continue
                            nb = base | val
                            if nb in codeset:
                                hits += 1
                                if nb not in dist_f:
                                    dist_f[nb] = d
                                    append(nb)
                                    ob = dist_b.get(nb)
                                    if ob is not None:
                                        cand = d + ob
                                        if best is None or cand < best:
                                            best = cand
            else:
                for u in front_f:
                    for mask in masks:
                        pat = u & mask
                        if pat in used_f:
                            continue
                        used_f.add(pat)
                        b = buckets[pat]
                        if type(b) is int:
                            if b not in dist_f:
                                dist_f[b] = d
                                append(b)
                                ob = dist_b.get(b)
                                if ob is not None:
                                    cand = d + ob
                                    if best is None or cand < best:
                                        best = cand
                        else:
                            for nb in b:
                                if nb not in dist_f:
                                    dist_f[nb] = d
                                    append(nb)
                                    ob = dist_b.get(nb)
                                    if ob is not None:
                                        cand = d + ob
                                        if best is None or cand < best:
                                            best = cand
            front_f = nxt
            df = d
        else:
            d = dg + 1
            nxt = []
            append = nxt.append
            if buckets is None:
                for u in front_b:
                    expansions += 1
                    for mask, vl in gen:
                        base = u & mask
                        ov = u ^ base
                        for val in vl:
                            if val == ov:
                                continue
                            nb = base | val
                            if nb in codeset:
                                hits += 1
                                if nb not in dist_b:
                                    dist_b[nb] = d
                                    append(nb)
                                    of = dist_f.get(nb)
                                    if of is not None:
                                        cand = d + of
                                        if best is None or cand < best:
                                            best = cand
            else:
                for u in front_b:
                    for mask in masks:
                        pat = u & mask
                        if pat in used_b:
                            continue
                        used_b.add(pat)
                        b = buckets[pat]
                        if type(b) is int:
                            if b not in dist_b:
                                dist_b[b] = d
                                append(b)
                                of = dist_f.get(b)
                                if of is not None:
                                    cand = d + of
                                    if best is None or cand < best:
                                        best = cand
                        else:
                            for nb in b:
                                if nb not in dist_b:
                                    dist_b[nb] = d
                                    append(nb)
                                    of = dist_f.get(nb)
                                    if of is not None:
                                        cand = d + of
                                        if best is None or cand < best:
                                            best = cand
            front_b = nxt
            dg = d
        if (buckets is None and best is None and expansions >= 16
                and len(dist_f) + len(dist_b) >= max(384, N // 2)
                and len(front_f) + len(front_b) >= 96
                and hits >= 2 * L * expansions):
            # Singleton buckets stay bare ints; only collisions allocate
            # a list. In sparse dictionaries most buckets are singletons.
            buckets = {}
            get = buckets.get
            for code in codes:
                for mask in masks:
                    pat = code & mask
                    b = get(pat)
                    if b is None:
                        buckets[pat] = code
                    elif type(b) is int:
                        buckets[pat] = [b, code]
                    else:
                        b.append(code)
            used_f = set()
            used_b = set()
    return best if best is not None else -1


def solve(data):
    toks = data.split()
    if not toks:
        return b""
    T = int(toks[0])
    idx = 1
    out = []
    for _ in range(T):
        L = int(toks[idx])
        N = int(toks[idx + 1])
        idx += 2
        s = int.from_bytes(toks[idx], "big")
        t = int.from_bytes(toks[idx + 1], "big")
        idx += 2
        if s == t:
            out.append("0")
            idx += N
            continue
        x = s ^ t
        y = x | (x >> 4)
        y |= y >> 2
        y |= y >> 1
        if (y & _STARTS[L]).bit_count() == 1:
            out.append("1")
            idx += N
            continue
        codes = [int.from_bytes(w, "big") for w in toks[idx:idx + N]]
        idx += N
        out.append(str(solve_case(L, N, s, t, codes)))
    return ("\n".join(out) + "\n").encode()


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    files = []
    try:
        files = [f for f in os.listdir(indir) if f.endswith(".in")]
    except OSError:
        files = []
    if files:
        os.makedirs(outdir, exist_ok=True)
        for f in sorted(files):
            with open(os.path.join(indir, f), "rb") as fh:
                data = fh.read()
            res = solve(data)
            with open(os.path.join(outdir, f[:-3] + ".out"), "wb") as fh:
                fh.write(res)
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
