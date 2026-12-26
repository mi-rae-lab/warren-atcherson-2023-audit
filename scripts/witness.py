"""Find synthetic compatibility examples. Never substitute these for observed scores."""
import csv
from decimal import Decimal as D, getcontext
from functools import lru_cache
from pathlib import Path
import sys

getcontext().prec = 50


def rows(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def witnesses(a, m, total, squares):
    """Two solutions at most, in integer hundredths. Values a must be sorted."""
    n = len(a)
    # v_i = a_i + m - r_i, with 0 <= r_i <= 2m.
    # t = remaining sum of deficits r, k = remaining reduction in sum of squares.
    @lru_cache(maxsize=None)
    def solve(j, t, k):
        if not t:
            return ((0,) * (n-j),) if not k else ()
        if j == n or t > (n-j)*2*m:
            return ()
        if not (t*(2*(a[j]+m)-min(2*m,t)) <= k <= t*(2*(a[-1]+m)-1)):
            return ()
        ans = []
        for r in range(min(t, 2*m), -1, -1):
            for rest in solve(j+1, t-r, k-r*(2*(a[j]+m)-r)):
                ans.append((r,) + rest)
                if len(ans) == 2:
                    return tuple(ans)
        return tuple(ans)

    return [[x+m-r for x,r in zip(a,sol)]
            for sol in solve(0, sum(a)+n*m-total, sum((x+m)**2 for x in a)-squares)]



def continuous(outcome, n, mu, sd, effect):
    """Test a common baseline against both plotted baseline readings."""
    pts = [r for r in rows("data/points.csv") if r["outcome"] == outcome]
    early = {r["id"]: D(r["baseline"]) for r in pts if r["visit"] == "early"}
    late = [r for r in pts if r["visit"] == "late"]
    a = [D(r["score"]) - D(r["baseline"]) for r in late]
    average = sum(a)/n
    for k in (n, n-1):
        scale = (sum((x-average)**2 for x in a)/k).sqrt()
        b = [mu+sd*(x-average)/scale for x in a]
        limit = D(0)
        for r,change in zip(late,b):
            targets = [D(r["baseline"]), D(r["score"])-change]
            if r["id"] in early:
                targets.append(early[r["id"]])
            base = (min(targets)+max(targets))/2
            assert 0 <= base <= 100 and 0 <= base+change <= 100
            limit = max(limit,max(abs(t-base) for t in targets))
        mean_b = sum(b)/n
        sd_b = (sum((y-mean_b)**2 for y in b)/k).sqrt()
        assert max(abs(mean_b-mu),abs(sd_b-sd),abs(mean_b/sd_b-effect)) < D("1e-12")
        assert limit <= D("0.5")
        print(f"{outcome}, continuous divisor {k}, largest axis move {limit:.9f} pp")


def construct(outcome):
    cells = {r["field"]: D(r["value"]) for r in rows("data/r_lien.csv")}
    n, mu, sd, effect = [cells[f"{outcome}_{k}"] for k in ("N","Diff","SD","ES")]
    continuous(outcome, n, mu, sd, effect)
    s = n * mu * 100
    q = n * (mu*mu + sd*sd) * 10000
    assert abs(s-round(s)) < D("1e-9") and abs(q-round(q)) < D("1e-6")
    s, q = round(s), round(q)
    entries = sorted(((D(r["score"])-D(r["baseline"]))*100, D(r["baseline"])*100)
                     for r in rows("data/points.csv")
                     if r["outcome"] == outcome and r["visit"] == "late")
    assert len(entries) == n and all(x == int(x) and b == int(b) for x,b in entries)
    a = [int(x) for x,_ in entries]
    lim = {"Noise":17,"Quiet":8}[outcome]
    # Rule out smaller radii. For every vector at radius m, nonnegative
    # deficits sum to t, so sum(r_i^2) cannot exceed t^2.
    m = lim-1
    t = sum(a)+len(a)*m-s
    assert t < 0 or sum((x+m)**2 for x in a) - 2*(min(a)+m)*t + t*t < q
    examples = witnesses(a,lim,s,q)
    assert len(examples) == 2 and examples[0] != examples[1]
    for index,v in enumerate(examples,1):
        assert sum(v) == s and sum(x*x for x in v) == q
        assert max(abs(y-x) for x,y in zip(a,v)) == lim
        assert all(0 <= b+y <= 10000 for (_,b),y in zip(entries,v))
        alt_mu = D(sum(v))/n/100
        alt_sd = (D(sum(y*y for y in v))/n/10000 - alt_mu**2).sqrt()
        assert max(abs(alt_mu-mu), abs(alt_sd-sd), abs(alt_mu/alt_sd-effect)) < D("1e-12")
        for i,(x,y) in enumerate(zip(a,v),1):
            yield (outcome, f"synthetic_{index}", i, x, y, y-x, lim, s, q)


if __name__ == "__main__":
    values = [row for o in ("Noise","Quiet") for row in construct(o)]
    with Path(sys.argv[1]).open("w",encoding="utf-8",newline="") as f:
        csvout = csv.writer(f,lineterminator="\n")
        csvout.writerow(("outcome","example","chart_rank","chart_hundredths_pp",
                         "synthetic_hundredths_pp","adjustment_hundredths_pp",
                         "minimum_radius_hundredths_pp","target_sum","target_sumsq"))
        csvout.writerows(values)
    print("Verified two synthetic minimum-radius examples per outcome")
