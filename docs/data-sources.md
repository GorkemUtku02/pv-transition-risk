# Data sources

Where every data file behind the results comes from, and how to check that a copy is the same file. The data are not
in git (`data/` is ignored); a copy sits in `data/raw/` on the project machine. `python scripts/verify_data.py`
compares the files there with the SHA-256 values in `results/data_checksums.txt`; with `--record` it keeps the outcome
in `results/data_verification.csv`, with a provenance record of the machine it ran on.

## DKASC Alice Springs (main dataset)

| Item | Value |
| --- | --- |
| Provider | Desert Knowledge Australia Solar Centre (DKASC), Alice Springs, Australia |
| Download page | https://dkasolarcentre.com.au/download?location=alice-springs |
| Downloaded | Yearly CSV files for 2019 and 2020, file date 1 October 2026 |
| Array used | `78_DKA_M11_3_Phase` (active power); weather station `101_DKA_WeatherStation_` |
| Resolution | 5 min in the source; averaged to 15 min in `pvtr/data.py` |
| Terms of use | As stated on the DKASC website; DKASC is acknowledged as the data source in the paper |

Files:

| File | Bytes | SHA-256 | Role |
| --- | --- | --- | --- |
| `Alice_Springs_2019.csv` | 201,897,330 | `4ce482c35a47f62af2b0b6340a56d8e6572323e96c45e09542aaa6fea8575148` | Source, as downloaded (all arrays) |
| `Alice_Springs_2020.csv` | 207,646,940 | `04647e97164523429f363540a4d1332fcffeb695a5d04d4a3a9d2f36f0067658` | Source, as downloaded (all arrays) |
| `dkasc_kesit_2019.csv.gz` | 9,056,075 | `dbedcd4176352b247cb8f0e7be8d13f555628495101c4a75e9e86a55210de88e` | Input to the code |
| `dkasc_kesit_2020.csv.gz` | 9,341,121 | `bd479350c84cdccad6e723573c1a7f8a02dfc647f34eac2970cf83ee620802ff` | Input to the code |

The input files are a column cut of the source files: `python scripts/make_dkasc_cut.py Alice_Springs_2019.csv
data/raw/dkasc_kesit_2019.csv.gz` (same for 2020). The cut keeps the timestamp, every array's active power and the
weather columns; it changes no value. The gzip header holds the time of writing, so a new cut has the same content
but a different SHA-256.

## State Grid solar stations 1, 2 and 6 (second climate)

| Item | Value |
| --- | --- |
| Data descriptor | Chen, Y. & Xu, J. (2022). Solar and wind power data from the Chinese State Grid Renewable Energy Generation Forecasting Competition. *Scientific Data* 9, 577. https://doi.org/10.1038/s41597-022-01696-6 |
| Copy used | GitHub repository named in the descriptor: https://github.com/Bob05757/Renewable-energy-generation-input-feature-variables-analysis, commit `efe508dfe76b33fe437e2e6d3274534b50cc2f37` (3 August 2022), folder `data_original/solar_stations` |
| Same data on Figshare | https://doi.org/10.6084/m9.figshare.17304221.v4 (cited by the descriptor) |
| Which files | The **original** files (no preprocessing by the authors, humidity included), not `data_processed` |
| Resolution | 15 min |
| Capacity | Nominal capacity from the file name (50, 130 and 35 MW) |
| Terms of use | The descriptor is CC BY 4.0; the repository states no separate licence. The paper cites the descriptor. |

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `Solar station site 1 (Nominal capacity-50MW).xlsx` | 3,738,807 | `09714eb3f3a1cde6ddb69d459f7a02dde8d3c21f37455deb3546924b51b128ee` |
| `Solar station site 2 (Nominal capacity-130MW).xlsx` | 4,365,111 | `1bdf865eb23f3ee98e739f7cc86721cf3d91a580cf2b94f82f1cd2d62b200c22` |
| `Solar station site 6 (Nominal capacity-35MW).xlsx` | 4,284,319 | `54fb85b49b3ebc3855e564a39595758653ce78019e48ac87e548f506b6b4c552` |

Stations 1, 2 and 6 are used; station 3 was excluded for data quality after an early pilot, before the main
protocol was fixed (`docs/teklif.md`, Data and Risks). The `data_processed` files of the same repository differ
(other SHA-256, no humidity column) and are not used.

## How a number is traced back to these files

Each result file in `results/` has a `.meta.json` record next to it with the SHA-256 of every input file it was made
from (see `pvtr/provenance.py`). `python scripts/check_provenance.py` checks those records against the files on the
machine. The map from each table and figure of the paper to its result file is `docs/paper-trace.md`.
