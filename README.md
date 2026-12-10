# fleetcheck

A fault knowledge graph for an ambulance fleet. It reads the free-text fault
notes of the Portal's fault list, links each note to a concept of a SKOS
taxonomy (component, symptom, location), and lets rules reason over the
hierarchy to find what no column of the Portal says: chronic faults, repairs
that did not hold and open safety-critical faults.

SEN0414 Advanced Programming, 2026-2027 Fall.

## How Python and the semantic layer work together

| Step | Python | Semantic technology |
|---|---|---|
| Vocabulary | asks the graph for every label | SKOS taxonomy in `ontology/faults.ttl` |
| Linking | folds Turkish text, matches exact, stem and fuzzy | concepts, `skos:broader` hierarchy |
| Import | reads the Excel export with openpyxl, hashes the plate | RDF with RDFLib, `ontology/fleet.ttl` |
| Reasoning | `@rule` decorator registers rules, fixed-point loop | SPARQL `CONSTRUCT`, `skos:broader*` |
| Quality gate | collects the results | SHACL shapes in `shapes/`, pySHACL |
| Several months | reads each export into its own named graph, names a record both exports hold once | RDF dataset (TriG), `GRAPH` patterns, PROV-O |
| Report | writes Markdown, and the review queue as Excel with openpyxl | every table is a SPARQL query |

## Use

```
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/fleetcheck run data/raw/<export>.xlsx     # writes data/out/
.venv/bin/fleetcheck history data/raw/<september>.xlsx data/raw/<october>.xlsx  # what only two months together show
.venv/bin/fleetcheck explain "SOL ARKA LASTİKTE ÇİVİ VAR"
.venv/bin/fleetcheck sample data/raw/<export>.xlsx  # 100 links to judge by hand
.venv/bin/fleetcheck learn data/out/review_queue.xlsx  # answered wordings become labels
.venv/bin/pytest
```

## Personal data

Raw exports hold plates and driver names. They live in `data/raw/`, which git
ignores, and so do the outputs in `data/out/`. The graph holds a keyed hash
instead of the plate and leaves out the driver, the station and the raw text.
The tests use synthetic rows only.

## Documents

- `docs/user-guide.md`: how to run the tool and read its report
- `docs/evaluation.md`: the six objectives measured on the September 2026 export
- `docs/validation-notes.md`: what the unit's supervisor said about the findings
- `proposal/`: the course proposal with its work log

## Scope

A standalone analysis tool for a course project. It reads an export and writes
files; it is not part of the Portal and never writes to it.
