import json, math, os

# Undervisited Radar: logistic forecaster fitted on the 12 practice snapshots.
# Per-game breakout probability from growth slope, level, favorites/session
# quality, spike penalties and launch/flat interactions; list length chosen by
# expected DCG; viral weeks take a full 10, dead weeks output an empty list.
FEATS = ['log_fit', 's14', 's7', 'accel', 'spike_last', 'spike_max', 'fav', 'log_sess', 'log_dsr', 'nnz', 'log_visits', 'log_need_fit', 's14_young', 's14_x_fav', 's14_x_sess', 'young', 'fav_x_sess', 'lastfrac', 'log_last3', 'last_over_last3', 'flat', 'fav_flat', 'sess_flat', 'consist', 'last7_over_first7', 'launch', 'launch_level', 'launch_fav', 'launch_sess', 'launch_nnz', 'mean_nz']
W = [1.2394, 0.2591, -0.1972, 0.1372, 0.2930, -1.4615, 0.5445, 0.4829, 0.4506, 0.0445, 0.2074, -1.0689, 0.5514, -0.1107, 0.3778, 1.0611, -0.1091, 0.8353, 0.5334, 0.0054, 0.0390, -0.3881, 0.8889, 0.4770, -0.2288, -0.2706, 0.0086, 0.0958, -0.1059, 0.3914, -0.7894]
BIAS = -7.0334
MU = [4.7215, 0.0153, 0.0149, -0.0002, 1.5714, 3.3333, 0.0523, 2.4602, 3.5726, 11.9316, 8.0632, 3.3550, 0.0076, 0.0845, 0.0399, 0.6249, 0.1401, 0.1427, 4.7101, 1.0719, 0.4430, 0.0230, 1.0847, 0.3744, 43.5992, 0.1273, 0.6993, 0.0064, 0.3049, 0.3351, 4.7257]
SD = [1.5276, 0.0840, 0.1378, 0.1016, 2.4000, 6.0550, 0.0292, 0.6140, 1.5814, 4.0278, 1.3043, 1.6017, 0.0757, 0.4797, 0.2105, 0.4841, 0.0979, 0.1787, 1.5369, 0.4227, 0.4967, 0.0321, 1.2822, 0.2739, 140.7738, 0.3333, 1.8713, 0.0191, 0.8265, 0.9526, 1.5070]
LO = [1.4160, -0.1749, -0.4076, -0.4913, 0.4201, 1.0000, 0.0110, 0.9555, 0.0000, 1.0000, 4.6490, 0.5653, -0.1749, -1.1143, -0.4269, 0.0000, 0.0125, 0.0197, 1.4663, 0.4477, 0.0000, 0.0000, 0.0000, 0.0000, 0.4511, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 1.4236]
HI = [7.4152, 0.2553, 0.5246, 0.3390, 17.9612, 34.9192, 0.1488, 3.5856, 6.1816, 14.0000, 10.0872, 6.9699, 0.2529, 1.9420, 0.6892, 1.0000, 0.4779, 1.0000, 7.7018, 3.0000, 1.0000, 0.1299, 3.4951, 0.8571, 908.5943, 1.0000, 7.1019, 0.1013, 3.2120, 4.0000, 7.5478]
WT = [1.0 / math.log2(i + 2) for i in range(10)]

def slope(d, lo, hi):
    xs = []; ys = []
    for k in range(lo, hi):
        if d[k] > 0:
            xs.append(k); ys.append(math.log(d[k]))
    if len(xs) < 3:
        return 0.0
    mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den

def med(vals):
    if not vals:
        return 0.0
    v = sorted(vals); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0

def feats(g):
    d = g["daily_visits"]; n = len(d)
    nz = [v for v in d if v > 0]
    nnz = len(nz)
    last3 = sum(d[-3:]) / 3.0
    last7 = sum(d[-7:]) / 7.0
    first7 = sum(d[:7]) / 7.0
    s14 = slope(d, 0, n); s7 = slope(d, max(0, n - 7), n); s10 = slope(d, max(0, n - 10), n)
    mednz = sorted(nz)[nnz // 2] if nz else 0
    xs = []; ys = []
    for k, v in enumerate(d):
        if v > 0:
            xs.append(k); ys.append(math.log(v))
    if len(xs) >= 3:
        mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
        den = sum((x - mx) ** 2 for x in xs)
        sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
        fit = math.exp(my - sl * mx + sl * 13)
    else:
        fit = float(d[-1])
    fav = g["favorites"] / max(1, g["visits"])
    sess = g["avg_session_min"]
    lsess = math.log(max(0.5, sess))
    young = 1.0 if g["days_since_release"] < 60 else 0.0
    flat = 1.0 if abs(s14) < 0.03 else 0.0
    launch = 1.0 if nnz <= 4 else 0.0
    f = {}
    f["log_fit"] = math.log1p(fit)
    f["s14"] = s14; f["s7"] = s7; f["accel"] = s7 - s14
    f["spike_last"] = d[-1] / max(1, mednz)
    f["spike_max"] = max(d) / max(1, mednz) if d else 0.0
    f["fav"] = fav; f["log_sess"] = lsess
    f["log_dsr"] = math.log(g["days_since_release"])
    f["nnz"] = float(nnz)
    f["log_visits"] = math.log(max(1, g["visits"]))
    f["log_need_fit"] = math.log(max(1e-9, (100000 - g["visits"]) / max(1.0, 30.0 * fit)))
    f["s14_young"] = s14 * young
    f["s14_x_fav"] = s14 * fav * 100.0
    f["s14_x_sess"] = s14 * lsess
    f["young"] = young
    f["fav_x_sess"] = fav * lsess
    f["lastfrac"] = d[-1] / max(1, sum(d)) if d else 0.0
    f["log_last3"] = math.log1p(last3)
    f["last_over_last3"] = d[-1] / max(1.0, last3) if d else 0.0
    f["flat"] = flat
    f["fav_flat"] = fav * flat
    f["sess_flat"] = lsess * flat
    f["consist"] = sum(1 for v in d[-7:] if v > mednz) / 7.0
    f["last7_over_first7"] = last7 / max(1.0, first7)
    f["launch"] = launch
    f["launch_level"] = launch * f["log_last3"]
    f["launch_fav"] = launch * fav
    f["launch_sess"] = launch * lsess
    f["launch_nnz"] = launch * nnz
    f["mean_nz"] = math.log1p(sum(nz) / max(1, nnz))
    return f

def prob(f):
    z = BIAS
    for i, k in enumerate(FEATS):
        x = f[k]
        if x < LO[i]:
            x = LO[i]
        elif x > HI[i]:
            x = HI[i]
        z += W[i] * (x - MU[i]) / SD[i]
    return 1.0 / (1.0 + math.exp(-z)) if z > -30 else 0.0

def choose_k(probs):
    b = min(10.0, sum(probs))
    bestk = 0; best = -1.0
    for k in range(min(11, len(probs) + 1)):
        num = sum(probs[i] * WT[i] for i in range(k))
        mm = max(k, b)
        if mm <= 0:
            exp = 1.0 if k == 0 else 0.0
        else:
            fl = int(math.floor(mm)); fr = mm - fl
            den = sum(WT[:fl]) + (fr * WT[fl] if fl < 10 else 0.0)
            exp = num / den if den else 0.0
        if exp > best:
            best = exp; bestk = k
    return bestk

def main():
    try:
        indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        names = sorted(fn for fn in os.listdir(indir) if fn.endswith(".in"))
        if not names:
            return
        cid = names[0][:-3]
        with open(os.path.join(indir, names[0]), "r", encoding="utf-8") as fh:
            snap = json.load(fh)
        games = snap.get("games", [])
        elig = [g for g in games if g["visits"] < 25000]
        slopes = []
        for g in games:
            d = g["daily_visits"]
            xs = [k for k, v in enumerate(d) if v > 0]
            if len(xs) >= 3:
                slopes.append(slope(d, 0, len(d)))
        med_slope = med(slopes)
        ratios = []
        for g in elig:
            d = g["daily_visits"]
            f7 = sum(d[:7]) / 7.0
            if f7 > 0:
                ratios.append((sum(d[-3:]) / 3.0) / f7)
        med_ratio = med(ratios)
        frac_grow = (sum(1 for g in elig if slope(g["daily_visits"], 0, len(g["daily_visits"])) > 0.05)
                     / len(elig)) if elig else 0.0
        scored = []
        for g in elig:
            scored.append((prob(feats(g)), g["id"]))
        scored.sort(key=lambda t: (-t[0], t[1]))
        probs = [p for p, _ in scored]
        k = choose_k(probs)
        if med_slope > 0.02:
            k = 10
        votes = (med_ratio < 0.91) + (med_slope < -0.0145) + (frac_grow < 0.175)
        if votes >= 2 and len(games) >= 20 and len(slopes) >= 10 and len(ratios) >= 10:
            k = 0
        picks = [gid for _, gid in scored[:k]]
    except Exception:
        picks = []
        outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        try:
            indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
            names = sorted(fn for fn in os.listdir(indir) if fn.endswith(".in"))
            cid = names[0][:-3] if names else "out"
        except Exception:
            cid = "out"
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, cid + ".out"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": picks}))

if __name__ == "__main__":
    main()
