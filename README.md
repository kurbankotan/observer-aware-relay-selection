# Observer-aware relay selection for multipath rekeying

Code, data and results for the manuscript:

> M. S. Kotan and K. Kotan, "Observer-Aware Relay Selection for Multipath Rekeying against Harvest-Now, Decrypt-Later Attacks" (2026).

An adversary can record encrypted traffic today and decrypt it once its key exchange is broken. Sending shares of fresh key material over several network paths counters this only if no observer sees enough of those paths. This repository holds an observer-aware rule for choosing the relays that carry the shares, a study of the rule on inferred and on measured AS-level paths, and a prototype of three-lock rekeying (TLR), the key schedule that the shares feed.

## Main results

Share of 401 pairs of RIPE Atlas anchors for which one foreign jurisdiction or alliance could see every path in use (3-of-3 sharing, paths measured on 25 December 2026; Table 5 of the paper):

| Relays chosen by | Path information | Pairs exposed |
|---|---|---|
| Direct path only, no relays | – | 66.3% |
| Random relays | – | 32.0% |
| AS-disjoint rule | Inferred paths | 28.4% |
| Observer-aware rule | Inferred paths | 24.2% |
| AS-disjoint rule | Traceroutes one day old | 11.5% |
| Observer-aware rule | Traceroutes one day old | 1.0% |

- Under the observer-aware rule, week-old traceroutes left 0.7% of the pairs exposed and month-old ones 11.7%.
- The measured paths connect RIPE Atlas anchors rather than end users and were evaluated in one half-hour window.

## Repository layout

| Item | What it is |
|---|---|
| `tlr_prototype.ipynb` | Prototype of three-lock rekeying, exposure model, Figures 1–5, Tables 2, 3, A1 and A2. Runs in under a minute; a network is needed only to install missing packages. Saved with its outputs. |
| `relay_selection.ipynb` | Relay-selection study on inferred and measured paths, Figures 6–9, Tables 4 and 5. Downloads its inputs; the reported run took about 25 minutes on Google Colab. Saved without outputs. |
| `results_2026-12-25/` | Outputs of the run reported in the paper (Google Colab, 25 December 2026). `data_manifest.json` lists the dataset versions and the RIPE Atlas time windows. |
| `reported_numbers.py` | Recomputes from `results_2026-12-25/` the relay-selection numbers given in the text, including the paired differences and their 95% intervals. |
| `requirements.txt` | Python packages of both notebooks. |
| `CITATION.cff`, `LICENSE` | Citation data and the license of the code. |

## Naming note

TLR stands for three-lock rekeying. Result files whose names begin with `oaps_` carry the working title of the study, observer-aware path selection.

## Reproducing the results

- **Check the numbers in the paper:** `python reported_numbers.py` (Python 3.9 or later, NumPy, pandas; no network).
- **Repeat the prototype and model analyses:** run all cells of `tlr_prototype.ipynb`.
- **Repeat the relay-selection study with current data:** run all cells of `relay_selection.ipynb`, for example on Google Colab ([open it there](https://colab.research.google.com/github/kurbankotan/observer-aware-relay-selection/blob/main/relay_selection.ipynb)). It downloads newer datasets and new measurement windows, so its measured-path results will differ from those in the paper.

The prototype ran on Python 3.13 with the package versions in `requirements.txt`. `relay_selection.ipynb` also needs a C compiler (gcc, present on Colab).

## Result files

Inferred topology (Section 5.6):

- `oaps_networks.csv`: the sources, destinations and candidate relays; `size` is the number of IPv4 addresses that the network announces.
- `oaps_results.csv`: one row per endpoint pair, k-of-n setting, strategy and routing realization. `seed` runs from 0 to 9 (realizations 1 to 10 in the paper); `held_out` marks the five that the strategies did not see when choosing. `captured_jur` and `captured_org` count the foreign jurisdictions and organizations able to capture the refresh; the other columns are explained under `oaps_measured_results.csv`.
- `oaps_capture_prob.csv`: one row per endpoint pair, strategy, realization, draw and recording probability `tau`; `q_worst` is the capture probability per refresh of the strongest foreign jurisdiction, and `half_life` and `exposure` follow from Eqs. (4) and (5).
- `oaps_unavoidable.csv`: the foreign jurisdictions or alliances that lie on every candidate path of a pair (empty if none).
- `oaps_validation.csv`: one row per AS path observed in the RouteViews table, compared with the inferred path.
- `table_path_selection.csv`: the values behind Table 4.

Measured paths (Section 5.7):

- `oaps_measured_anchors.csv`: the RIPE Atlas anchors and their roles.
- `oaps_measured_results.csv`: one row per endpoint pair and strategy. `none` is the share of draws in which no foreign jurisdiction or alliance sees all three paths (0 or 1 for rules without random draws); `Five Eyes`, `China` and `Russia` are the shares in which that adversary does (empty if an endpoint lies in it); `candidates` is the number of usable relays; `hops` is the mean AS hops per path.
- `oaps_measured_validation.csv`: one row per measured path, inferred against measured (`True` = agree), with both lengths in AS hops.
- `oaps_measured_stability.csv`: one row per measured path; whether its AS path and its set of transit countries were the same 1, 7, 14 and 30 days earlier (empty if not measured then).
- `table_measured_paths.csv` and `table_path_age.csv`: the values behind Table 5 and Figure 9a, with 95% bootstrap intervals (`_lo`, `_hi`).

## Data

The raw inputs are not redistributed. They come from CAIDA (AS Relationships, AS Organizations, RouteViews prefix-to-AS), PeeringDB, RouteViews and RIPE Atlas, each under its own terms of use. The study launched no network measurements of its own.

## Use of AI

The code was written with Claude (Opus 5.5 and Opus 5.6, Anthropic) under the authors' direction; see Section 4.5 of the paper. The notebooks were translated into English after the reported run; comments, messages and text were changed, not the computations.

## Citation

If you use this code or data, please cite the paper:

```bibtex
@unpublished{kotan2026observer,
  author = {Kotan, Muhammet Sena and Kotan, Kurban},
  title  = {Observer-Aware Relay Selection for Multipath Rekeying against Harvest-Now, Decrypt-Later Attacks},
  year   = {2026},
  note   = {Manuscript}
}
```

## License

The code (notebooks and `reported_numbers.py`) is released under the MIT License. The results in `results_2026-12-25/` are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party data keep their own terms.

ML-KEM and ML-DSA here are pure-Python implementations for research. Do not use this code to protect real data.

## Contact

- Muhammet Sena Kotan, HTW Berlin – University of Applied Sciences, Berlin, Germany, [ORCID 0009-0004-3782-9282](https://orcid.org/0009-0004-3782-9282)
- Kurban Kotan (corresponding author), Department of Artificial Intelligence and Machine Learning, Manisa Celal Bayar University, Manisa, Turkey, kurban.kotan@cbu.edu.tr, [ORCID 0000-0002-6660-0565](https://orcid.org/0000-0002-6660-0565)
