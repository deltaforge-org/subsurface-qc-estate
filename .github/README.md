# Subsurface QC estate: Nordhavet Energy

The quality control estate of a made-up operator, Nordhavet Energy: the rules
it holds deliveries to, the registers those rules check against, a delivery
from a licence round, and the service that checks deliveries as they land.
Every name and value is made up.

This repository is a fork of
[deltaforge-org/subsurface-qc](https://github.com/deltaforge-org/subsurface-qc),
the generic one: its rule library, reference and examples are as they are
there, and everything of Nordhavet's is in [`estate/`](../estate). That is the
way to keep an estate of your own: fork the generic repository, put what is
yours in `estate/`, change nothing outside it, and take each new version of the
generic repository with a merge that never meets a change of yours.

## Try it

With the `ssqc` program of a release, from the root of this repository:

```sh
ssqc rules check estate/rules
ssqc check estate/deliveries/2026-03-licence-round --rules estate/rules
ssqc check estate/deliveries/2026-03-licence-round --rules estate/rules --packs nordhavet --format json --output findings.json
```

The first command checks the rules and reads every register. The second checks
the delivery against the built-in library and Nordhavet's pack. The well master
is refreshed first by [`fetch_wells.py`](../estate/rules/nordhavet/scripts/fetch_wells.py)
when `WELLS_API_URL` is set; give `--no-fetch` where Python is not installed.

## What is here

| Path | What it is |
| --- | --- |
| [`estate/rules/nordhavet/pack.yaml`](../estate/rules/nordhavet/pack.yaml) | The pack: its parameters, its datasets, and the lookup that finds a file's well |
| [`estate/rules/nordhavet/wells.yaml`](../estate/rules/nordhavet/wells.yaml) | LAS logs and DLIS passes against the well master, the approved companies and the curve dictionary |
| [`estate/rules/nordhavet/seismic.yaml`](../estate/rules/nordhavet/seismic.yaml) | Seismic volumes against the survey register, by their names |
| [`estate/rules/nordhavet/licences.yaml`](../estate/rules/nordhavet/licences.yaml) | Licence outlines against the licence register and the company register |
| [`estate/rules/nordhavet/model.yaml`](../estate/rules/nordhavet/model.yaml) | Reservoir model properties against what Nordhavet's fields hold |
| [`estate/rules/nordhavet/masters/`](../estate/rules/nordhavet/masters) | The registers: wells (CSV), licences (NDJSON), surveys (CSV), companies (TSV), fields (JSON), curves (CSV) |
| [`estate/rules/nordhavet/scripts/fetch_wells.py`](../estate/rules/nordhavet/scripts/fetch_wells.py) | The well master's refresh from the well register's API, with an early exit when nothing changed |
| [`estate/deliveries/2026-03-licence-round/`](../estate/deliveries/2026-03-licence-round) | A delivery: four LAS logs, a DLIS pass, an SGZ seismic volume, a Shapefile of licence outlines, a GRDECL property model |
| [`estate/service/service.yaml`](../estate/service/service.yaml) | The service that checks deliveries as they land, with the rules pulled from this repository on a reload |
| [`estate/expected/`](../estate/expected) | What the delivery comes to with Nordhavet's pack |

## What the delivery comes to

With `--packs nordhavet`:

| File | Verdict | What the pack finds |
| --- | --- | --- |
| `logs/NH-21.las` | valid | Every rule holds: the well is found by its UWI and agrees with the master, the service company is approved, every curve is in the dictionary |
| `logs/NH-22.las` | warnings | The kelly bushing, 105 ft, is 1.5 m from the master's 30.5 m; the log is dated before the well was spudded; `ARCTIC LOGGING AS` is not an approved service company |
| `logs/late/NH-30.las` | errors | Its UWI `NO 7-13-NH-30` is found once separators are ignored; its company `NORDHAVET ENERGI` is not the operator `NORDHAVET`; it logs to 3005 m, below the well's total depth of 2980 m; `CALI` is not in the curve dictionary |
| `logs/NH-31.las` | errors | No well of the master has its UWI, or its name in its field: a well not registered yet |
| `passes/NH-21_run2.dlis` | warnings | Found by the well its ORIGIN set names, whose field it gives as `WILDCAT`, not the master's `ISBRE` |
| `cube/isbre_near.sgz` | valid | Named for the Isbre 3D survey of the register, and its near stack |
| `outlines/licences.shp` | errors | One of its three outlines is of `PL 1202`, a licence the register holds as relinquished |
| `properties/isbre_props.grdecl` | valid | Every porosity is within the range of Nordhavet's fields |

Each rule's outcome for each file is in
[`estate/expected/2026-03-licence-round.json`](../estate/expected/2026-03-licence-round.json).

## Running it as a service

```sh
QC_TOKENS=<a token of 16 characters or more> ssqc serve --config estate/service/service.yaml
curl -sS -X POST http://localhost:8080/v1/check \
  -H "Authorization: Bearer <the token>" -H "Content-Type: application/json" \
  -d '{"location": "estate/deliveries/2026-03-licence-round", "packs": "nordhavet"}'
```

On Azure, the roots are the storage the deliveries land in and the service runs
as a container app, as [`docs/service.md`](../docs/service.md) describes.

## Making it yours

Replace Nordhavet's registers with your own, or have `fetch` programs bring
them from your systems; write your rules in `estate/rules/`, one file a subject;
point `estate/service/service.yaml` at your storage. `ssqc rules check
estate/rules` in your CI refuses a change that is wrong before it reaches a
delivery. Everything a pack can say is in [`docs/`](../docs).
