"""Recompute, from the archived outputs of the run of 25 December 2026, the path-selection numbers given in the text of
"Observer-Aware Relay Selection for Multipath Rekeying against Harvest-Now, Decrypt-Later Attacks" (Sections 4.4, 5.6,
5.7 and 6.1).

Usage:  python reported_numbers.py [results_folder]      (default: results_2026-12-25)
Needs:  Python 3.9 or later, NumPy, pandas. Nothing is downloaded.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "results_2026-12-25"
OA, AD = "Observer-aware", "AS-disjoint"
aged = lambda rule, d: f"{rule}, measured {d} d earlier"
same = lambda rule: f"{rule}, measured same hour"


def cluster_ci(values, clusters, n_boot=2000, seed=2026):
    """95% percentile interval of column means over resamples of whole clusters, as in relay_selection.ipynb, part 16."""
    values = np.asarray(values, float)
    labs, inv = np.unique(np.asarray(clusters), return_inverse=True)
    ok = ~np.isnan(values)
    S = np.zeros((len(labs), values.shape[1])); N = np.zeros_like(S)
    np.add.at(S, inv, np.where(ok, values, 0.0)); np.add.at(N, inv, ok)
    m = np.random.default_rng(seed).multinomial(len(labs), np.full(len(labs), 1 / len(labs)), size=n_boot)
    est = (m @ S) / (m @ N)
    return np.percentile(est, 2.5, axis=0), np.percentile(est, 97.5, axis=0)


man = json.loads((D / "data_manifest.json").read_text())
count = man["ripe_atlas_counts"]
print("Datasets and windows (Section 4.4)")
for k in ("as_relationships", "as_organizations", "prefix2as", "peeringdb", "routeviews_rib", "ripe_atlas"):
    print(f"  {k}: {man[k]}")
print("  anchors listed {anchors_listed}, connected {anchors_connected}, in home country {anchors_in_home_country}; "
      "sources {sources}, destinations {destinations}, relays {relays}".format(**count))
print("  evaluation window:", count["evaluation_window"])

rv = pd.read_csv(D / "oaps_validation.csv")
print(f"\nInferred against observed BGP paths (Section 5.6), n = {len(rv)}")
print(f"  exact {rv.exact.mean():.1%}, any ranking {rv.exact_any_seed.mean():.1%}, next hop {rv.next_hop.mean():.1%}, "
      f"transit countries {rv.country_set_equal.mean():.1%}; AS hops {rv.inf_len.mean():.2f} against {rv.obs_len.mean():.2f}")

I = pd.read_csv(D / "oaps_results.csv")
I = I[I.held_out].assign(captured=lambda x: 1.0 - x["none"])
NAMES = {(3, 3): "3-of-3", (2, 3): "2-of-3", (3, 5): "3-of-5"}
print(f"\nStrategies on the inferred topology (Section 5.6, Table 4), "
      f"{len(I.drop_duplicates(['src', 'dst']))} endpoint pairs, held-out realizations {I.seed.min() + 1} to {I.seed.max() + 1}")
for (k, n), g in I.groupby(["k", "n"]):
    for s, x in g.groupby("strategy"):
        r = x.groupby("seed").captured.mean()
        print(f"  {NAMES[k, n]} {s:16s} captured {x.captured.mean():6.1%} (realizations {r.min():.1%} to {r.max():.1%}), "
              f"jurisdictions {x.captured_jur.mean():.2f}, Five Eyes {x['Five Eyes'].mean():6.1%}, China {x.China.mean():.1%}, "
              f"Russia {x.Russia.mean():.1%}, hops {x.hops.mean():.2f}")
T = I[(I.k == 3) & (I.n == 3)]
cap = T.groupby("strategy").captured.mean()
print("  share of the pairs open on the direct path that each rule closed: "
      + ", ".join(f"{s} {1 - cap[s] / cap['Direct only']:.0%}" for s in ("Random", AD, OA)))
print(f"  Random minus {OA}: {100 * (cap['Random'] - cap[OA]):.1f} points")
x = T[(T.strategy == OA) & (T.captured > 0) & T["Five Eyes"].notna()]
print(f"  open pairs under the {OA.lower()} rule with no Five Eyes endpoint: {len(x)}, of which open to the Five Eyes: "
      f"{int((x['Five Eyes'] > 0).sum())}")

un = pd.read_csv(D / "oaps_unavoidable.csv").dropna(subset=["unavoidable_foreign"])
net = pd.read_csv(D / "oaps_networks.csv").set_index("asn").peeringdb_name
print(f"  pairs with an unavoidable foreign jurisdiction or alliance: {len(un)} of 120")
for r in un.itertuples():
    print(f"    {net[r.src]} to {net[r.dst]} ({r.dst_country}): {r.unavoidable_foreign}")

Q = pd.read_csv(D / "oaps_capture_prob.csv")
half = lambda q: np.log(2) / -np.log(q) if 0 < q < 1 else 0.0
print("\nStrongest foreign jurisdiction, 3-of-3 (Section 5.6, Figure 7)")
for (tau, s), x in Q.groupby(["tau", "strategy"]):
    q = x.q_worst.median()
    print(f"  tau {tau} {s:16s} median q {q:.3f}, half-life at the median {half(q):.1f} rekeys, "
          f"mean long-run exposure {x.exposure.mean():.4f}")

mv = pd.read_csv(D / "oaps_measured_validation.csv")
an = pd.read_csv(D / "oaps_measured_anchors.csv")
role = dict(zip(an.asn, an.role))
mv["leg"] = [f"{role[a]} -> {role[b]}" for a, b in zip(mv.from_asn, mv.to_asn)]
cols = {"exact": "exact AS path", "exact_any_seed": "any ranking", "next_hop": "next hop", "country_set_equal": "transit countries"}
lo, hi = cluster_ci(mv[list(cols)].astype(float).values, mv.to_asn.values)
print(f"\nInferred against measured paths (Section 5.7), n = {len(mv)}")
for (c, name), l, h in zip(cols.items(), lo, hi):
    print(f"  {name}: {mv[c].mean():.1%} ({l:.1%} to {h:.1%})")
print(f"  AS hops {mv.inf_len.mean():.2f} inferred against {mv.obs_len.mean():.2f} measured")
for leg, g in mv.groupby("leg"):
    print(f"  {leg}: {len(g)} paths, same transit countries {g.country_set_equal.mean():.1%}")

R = pd.read_csv(D / "oaps_measured_results.csv")
R["captured"] = 1.0 - R["none"]
key = ["src_asn", "dst_asn", "strategy"]
W = R.set_index(key)["captured"].unstack("strategy")
F = R.set_index(key)["Five Eyes"].unstack("strategy")
dst = W.index.get_level_values("dst_asn").values
hops = R.groupby("strategy").hops.mean()
print(f"\nStrategies on measured paths (Section 5.7, Table 5), {len(W)} endpoint pairs, "
      f"{int(F['Direct only'].notna().sum())} without a Five Eyes endpoint")
for s in dict.fromkeys(R.strategy):
    print(f"  {s:42s} captured {W[s].mean():6.1%} ({W[s].sum():6.1f} pairs)  Five Eyes {F[s].mean():6.1%}  "
          f"hops {hops[s]:.2f}  closed {1 - W[s].mean() / W['Direct only'].mean():.0%} of open pairs")

print("\nPaired differences in percentage points, with 95% intervals (Section 5.7)")
diffs = [("Random minus " + OA + " (inferred)", W["Random"] - W[OA]),
         (AD + " minus " + OA + " (inferred)", W[AD] - W[OA]),
         (AD + ": inferred minus day-old", W[AD] - W[aged(AD, 1)]),
         (OA + ": inferred minus day-old", W[OA] - W[aged(OA, 1)]),
         (OA + ": week-old minus day-old", W[aged(OA, 7)] - W[aged(OA, 1)]),
         (OA + ": inferred minus month-old", W[OA] - W[aged(OA, 30)])]
diffs += [(f"{AD} minus {OA} ({d}-day-old paths)", W[aged(AD, d)] - W[aged(OA, d)]) for d in (1, 7, 14, 30)]
diffs += [("growth of the rules' difference, inferred to day-old", (W[aged(AD, 1)] - W[aged(OA, 1)]) - (W[AD] - W[OA]))]
for name, x in diffs:
    l, h = cluster_ci(x.values[:, None], dst)
    print(f"  {name}: {100 * x.mean():+.1f} ({100 * l[0]:+.1f} to {100 * h[0]:+.1f})")

for label, s in (("day-old", aged(OA, 1)), ("week-old", aged(OA, 7)), ("same-hour", same(OA))):
    x = R[(R.strategy == s) & (R.captured > 0)]
    print(f"  pairs left open by the {OA.lower()} rule on {label} paths: {len(x)} "
          f"(destinations {', '.join(sorted(x.dst_country))}; Five Eyes {int((x['Five Eyes'] > 0).sum())})")
c = R.drop_duplicates(["src_asn", "dst_asn"]).candidates
print(f"\nUsable relays per pair: median {c.median():.0f}, range {c.min()} to {c.max()} of {int((an.role == 'relay').sum())}; "
      f"pairs left out: {sum(count['pairs_left_out'].values())}")

st = pd.read_csv(D / "oaps_measured_stability.csv")
print("\nAge of the paths (Figure 9a)")
for d in (1, 7, 14, 30):
    a, b = st[f"same_path_{d}d"], st[f"same_countries_{d}d"]
    print(f"  {d:2d} days: {int(a.notna().sum())} paths, same AS path {a.mean():.1%}, same transit countries {b.mean():.1%}")
