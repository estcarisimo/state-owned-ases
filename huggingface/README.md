---
license: cc-by-4.0
language:
- en
pretty_name: State-Owned ASes (archive, 2019–2020)
size_categories:
- 1K<n<10K
annotations_creators:
- expert-generated
source_datasets:
- original
tags:
- internet-measurement
- autonomous-systems
- bgp
- networking
- state-owned-enterprises
- internet-governance
configs:
- config_name: majority
  default: true
  data_files:
  - split: train
    path: state-owned-ases/state_owned_ases.parquet
- config_name: minority
  data_files:
  - split: train
    path: minority-state-owned-ases/minority_state_owned_ases.parquet
---

# State-Owned ASes (archive, 2019–2020)

Autonomous Systems (ASes) run by **state-owned Internet operators**, each with the quote
and source URL that confirmed the state's ownership. This is the dataset of the ACM IMC
2021 paper [*Identifying ASes of State-Owned Internet Operators*](https://doi.org/10.1145/3487552.3487822)
by Carisimo, Gamero-Garrido, Snoeren and Dainotti.

> **This is an archive. It does not describe today's Internet.** Ownership was verified
> between **June 2019 and November 2020** and has not been re-checked since. Operators
> have since been privatized, nationalized, merged and renamed, and AS numbers have
> changed hands. Use it as a baseline for that period.

This repository is a **mirror** of the Parquet files of release v2.0.0. The source of
truth, the other formats (CSV, TSV, JSON, JSON Lines, SQLite), the schema and the
tooling are on [GitHub](https://github.com/estcarisimo/state-owned-ases). The release is
archived on Zenodo: [10.5281/zenodo.24735044](https://doi.org/10.5281/zenodo.24735044).

## Read this before using the data

- **It is not a current list.** A record says that an operator was state-owned at some
  point between June 2019 and November 2020. It says nothing about who owns the operator
  or who holds the AS number now.
- **It is not exhaustive.** An AS that is missing is not thereby privately owned. The
  method targets large access and transit networks; small state-owned operators are
  less likely to be included.
- **"State-owned" has a narrow meaning here.** A **national** government holds more
  than 50% of the operator's equity, directly or through state-controlled companies and
  funds. This follows the IMF's definition of a state-owned enterprise in
  [*State-Owned Enterprises: The Other Government*](https://www.imf.org/-/media/files/publications/fiscal-monitor/2020/april/english/ch3.pdf)
  (Fiscal Monitor, April 2020, chapter 3). Operators owned by provinces or cities are
  excluded, and so are single-sector networks such as research and education networks.
- **Ownership is not behavior.** The data records equity. It makes no claim about
  censorship, surveillance, traffic handling or how much control a government exercises.
- **`ownership_cc` is the owner, not the location.** It is the state that owns the
  operator. A foreign subsidiary operates in `target_cc`, a different country. To count
  state-owned ASes *operating in* a country, use `target_cc` when it is set and
  `ownership_cc` otherwise.
- **`rir` is the registry of the owning country,** not the registry that assigned the
  AS number. A Chinese-owned AS registered in the Netherlands has `rir = APNIC`.
- **`ownership_percentage` is empty in the `majority` configuration on purpose.** Empty
  there means "above 50%", not "unknown". The share was recorded only for minority
  stakes.
- **The two configurations are separate lists, and one AS is in both.** AS6713 (Maroc
  Telecom) is in `majority` because the UAE's Etisalat controls it, and in `minority`
  because Morocco holds 30%. Concatenating the two gives 1,285 rows and 1,284 distinct
  ASes.
- **The `minority` list is partial.** Minority stakes were set aside when they turned
  up during the search for majority ownership. They were not searched for
  systematically, and the list's coverage is unknown.
- **The split is called `train` only because the Hub requires a name.** There are no
  train, validation or test splits. Each configuration is one table.

## Configurations

| Configuration | Rows (ASes) | Organizations | Conglomerates | Owning states | Foreign-subsidiary ASes |
|---|---|---|---|---|---|
| `majority` (default) | 984 | 467 | 176 | 125 | 193 |
| `minority` (partial) | 301 | 39 | 28 | 25 | 77 |

```python
from datasets import load_dataset

majority = load_dataset("estcatisimo/state-owned-ases", "majority", split="train")
minority = load_dataset("estcatisimo/state-owned-ases", "minority", split="train")
```

```python
import pandas as pd

majority = pd.read_parquet(
    "hf://datasets/estcatisimo/state-owned-ases/state-owned-ases/state_owned_ases.parquet"
)
```

## Fields

One row per AS. Both configurations have the same columns. An empty value means "not
recorded" or "does not apply", as noted below.

| Field | Type | Description |
|---|---|---|
| `asn` | int64 | Autonomous System Number. Unique within a configuration |
| `conglomerate` | string | State-owned group the operator belongs to, `<CC>-<NAME>` (for example `NO-TELENOR`) |
| `org_id` | string | Organization ID from CAIDA AS2Org: an RIR `ORG-…` handle, or CAIDA's own `@aut-…` / `@family-…` identifier |
| `org_name` | string, may be empty | Organization name in AS2Org. Empty when AS2Org had none |
| `ownership_percentage` | float64, may be empty | State equity in percent. Filled in `minority` only (6.89 to 50.0). Always empty in `majority` |
| `ownership_cc` | string | ISO 3166-1 alpha-2 code of the owning state. For foreign subsidiaries, the parent company's country |
| `ownership_country_name` | string | Name of the owning state |
| `rir` | string | Regional Internet Registry of the owning country: `AFRINIC`, `APNIC`, `ARIN`, `LACNIC` or `RIPE` |
| `source` | string | Kind of source that confirmed ownership (`Company's website`, `Freedom House`, `World Bank`, …) |
| `quote` | string | The exact text used to establish state ownership, in its original language |
| `quote_lang` | string | Language of the quote |
| `url` | string | Where the quote was found in 2019–2020 |
| `additional_info` | string, may be empty | Extra context, for example the shareholder structure of the parent company |
| `inputs` | list of strings | Which input sources put the organization on the candidate list (codes below) |
| `parent_org` | string, may be empty | Foreign subsidiaries only: AS2Org ID of the state-owned parent |
| `target_cc` | string, may be empty | Foreign subsidiaries only: country code where the subsidiary operates |
| `target_country_name` | string, may be empty | Foreign subsidiaries only: name of that country |

`parent_org`, `target_cc` and `target_country_name` are either all filled or all empty.

`inputs` codes: **G** country-level AS geolocation, **E** APNIC eyeball estimates,
**C** Country-level Transit Influence, **O** Orbis, **W** Wikipedia and Freedom House.
These say how a candidate was found. They are not the evidence; the evidence is `quote`
and `url`.

### Reading the evidence fields

- **A quote may show only one link of the ownership chain.** For AS1891 the quote is
  "Scarlet est une marque du groupe Proximus", and `additional_info` adds that the
  Belgian State holds 53.51% of Proximus. Read `quote` and `additional_info` together.
- **Evidence is per AS, not per organization.** For 27 organizations in `majority`, different ASes
  cite different quotes or URLs.
- **Quotes are not translated.** Most are in English; some are in Spanish, French,
  Portuguese, Russian, Swedish and other languages.
- **Many URLs no longer resolve,** and a page that still loads may say something
  different today. The quote is the record of what the page said then.
- **`ownership_percentage` is the value the authors recorded** and is not reconciled
  with figures inside the quote. For AS1299 the field is 37.3 and the quote mentions
  38.4 percent.

### Country codes

- **`NA` is Namibia.** The Parquet files here store it as a string. If you convert to
  CSV, pandas reads `NA` back as missing unless you pass
  `keep_default_na=False, na_values=[""]`.
- **`KV` is Kosovo,** as recorded. It is not an assigned ISO 3166-1 code; `XK` is the
  common user-assigned code.

## How it was built

The full method is in the [paper](https://doi.org/10.1145/3487552.3487822)
([PDF](https://cseweb.ucsd.edu/~snoeren/papers/state-imc21.pdf)).

1. **Candidates.** Five input sources produced a list of candidate companies: ASes that
   originate at least 5% of a country's addresses (G) or serve at least 5% of its users
   (E), the top two transit ASes in each of 75 countries (C), telecom firms more than
   50% owned by a sovereign state according to Orbis (O), and Freedom House reports and
   Wikipedia articles (W).
2. **Manual confirmation.** Each candidate was checked by hand against company websites
   and annual reports, regulators, and World Bank, IMF and ITU documents. The quote and
   URL behind each decision are in the data. Parent companies were followed to find
   subsidiaries, including foreign ones.
3. **Expansion.** Confirmed companies were mapped back to ASes, and sibling ASes were
   added from CAIDA AS2Org.

The work was done by hand, before large language models. Regional experts reviewed the
Latin American ASes and the French companies.

## Uses

Suitable:

- a baseline of state ownership of Internet operators for 2019–2020, joined with
  routing, topology or measurement data **from the same period**;
- a labeled set, with evidence, for evaluating methods that infer the ownership of
  network operators;
- a starting point for a new, re-verified study.

Not suitable:

- deciding whether a network is state-owned today;
- joining with current AS-level data without checking that the AS number still belongs
  to the same operator;
- inferring that an AS is private because it is not listed.

## Other limitations

- **The paper's counts differ slightly.** The paper reports 989 and 302 ASes. Six
  repeated AS rows were removed later: five in October 2021 and one exact duplicate in
  2026. The 193 foreign-subsidiary ASes match.
- **The 2026 restructuring changed formats, not ownership.** It fixed a few country
  codes and names and one typo. No AS, organization, quote or URL changed. The
  [changelog](https://github.com/estcarisimo/state-owned-ases/blob/main/CHANGELOG.md)
  lists every correction.

## Files and integrity

| File | SHA-256 |
|---|---|
| `state-owned-ases/state_owned_ases.parquet` | `f3a346c4f76d7d384da08cb30944414928d4d107e0f8f6fb075e252155069ac7` |
| `minority-state-owned-ases/minority_state_owned_ases.parquet` | `97135a4e277737290b01ffc8c9ee3d99ef4ac629f2815ca22b8514c445364303` |

These are the files in `data/exports/` on GitHub, unchanged, and the checksums match
`data/exports/MANIFEST.json` there. The Parquet schema metadata carries the dataset
name, the reference period (`2019-06/2020-11`) and the schema version (1.0.0).

## License

The data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Citation

If you use this dataset, please cite the paper:

```bibtex
@inproceedings{10.1145/3487552.3487822,
  author    = {Carisimo, Esteban and Gamero-Garrido, Alexander and Snoeren, Alex C. and Dainotti, Alberto},
  title     = {Identifying ASes of State-Owned Internet Operators},
  year      = {2021},
  isbn      = {9781450391290},
  publisher = {Association for Computing Machinery},
  address   = {New York, NY, USA},
  url       = {https://doi.org/10.1145/3487552.3487822},
  doi       = {10.1145/3487552.3487822},
  booktitle = {Proceedings of the 21st ACM Internet Measurement Conference},
  pages     = {687--702},
  numpages  = {16},
  location  = {Virtual Event},
  series    = {IMC '21}
}
```

To point to the exact files, add the Zenodo DOI of the release:
[10.5281/zenodo.24735045](https://doi.org/10.5281/zenodo.24735045) for v2.0.0.

## Contact

Questions and corrections: open an issue on
[GitHub](https://github.com/estcarisimo/state-owned-ases/issues). The dataset is not
maintained; clear transcription errors are still fixed there.
