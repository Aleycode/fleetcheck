# fleetcheck user guide

fleetcheck reads a month of the Portal's fault list and writes a report of
what the free-text fault notes say: faults by system, vehicles with a chronic
fault, repairs that did not hold, open safety-critical faults and records with
an impossible mileage. Given several months, it also reports what only they
together show. It is a standalone tool: it never connects to the Portal.

## 1. Install

Python 3.10 or newer is needed.

```
git clone https://github.com/Aleycode/fleetcheck
cd fleetcheck
python -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## 2. Get the export

In the Portal's maintenance module, export the fault list as Excel and save it
under `data/raw/`. The file must have these columns:

| Column | Used for |
|---|---|
| No | the record's number |
| Plaka | the vehicle, stored only as a keyed hash |
| KM | mileage |
| Marka | brand |
| Açıklama | the free-text fault note |
| Arıza Tarihi | date, as `dd.mm.yyyy hh:mm` |
| Son Durum | status; `Görev Tamamlandı` means closed |

`data/raw/` and `data/out/` are ignored by git. Never move an export or an
output file anywhere else in the repository.

## 3. Run

```
.venv/bin/fleetcheck run data/raw/ArizaListesi.xlsx
```

A month of about 1,700 records takes under a minute. The tool writes four
files into `data/out/`:

| File | What it is |
|---|---|
| `report.md` | the findings, in nine sections |
| `findings.md` | every finding with its vehicle code, its system, its record numbers and its rule |
| `graph.ttl` | the whole knowledge graph in Turtle, with every finding's records, rule and run |
| `review_queue.xlsx` | the wordings the tool could not link to a concept |

If a column is missing, the tool names it, writes nothing and exits with code 2.

## 4. Read the report

1. **From free text to concepts**: how many records were linked, and how.
2. **Faults by system** and 3. **Most frequent components**.
4. **Chronic faults**: a vehicle whose same system failed on three or more
   different days of the export. Body and mirror damage is left out: the unit
   does not count an accident and its follow-up as a chronic fault.
5. **Repairs that did not hold**: a closed fault whose same component failed
   again within fourteen days.
6. **Open safety-critical faults**: brake, tyre, running gear or siren faults
   whose status is not closed.
7. **Share of each brand's records by system**.
8. **Data-quality gate**: unreadable mileage, implausible mileage, and mileage
   lower than an earlier record of the same vehicle.
9. **Rules applied**.

Findings are candidates to look at, not verdicts. A chronic fault is counted
for a whole system; a repair that did not hold needs the same component twice.
Vehicles appear as codes such as `V0F71213D`; the same plate always gets the
same code on the same computer, because the key is kept in `data/raw/.salt`.

## 5. Teach the taxonomy a new wording

Open `data/out/review_queue.xlsx` in Excel. In the third column write the
concept a wording belongs to, either its name in the report (`Fren balatası`)
or its identifier in `ontology/faults.ttl` (`FrenBalatasi`). Leave the rest
empty, save, then:

```
.venv/bin/fleetcheck learn data/out/review_queue.xlsx
.venv/bin/fleetcheck run data/raw/ArizaListesi.xlsx
```

The answered wordings are added to `ontology/learned.ttl` as hidden labels and
the next run links them.

## 6. Check the linker by hand

```
.venv/bin/fleetcheck sample data/raw/ArizaListesi.xlsx
```

writes 100 random links to `data/out/judge_sample.xlsx` with the original note,
the linked component and an empty column for `y` or `n`. The share of `y` is
the linker's measured precision. This file holds raw fault text: keep it in
`data/out/`.

To see how one note is read:

```
.venv/bin/fleetcheck explain "SOL ARKA LASTİKTE ÇİVİ VAR"
```

## 7. Read several months together

```
.venv/bin/fleetcheck history data/raw/september.xlsx data/raw/october.xlsx
```

takes two or more exports, in any order, and writes two files into
`data/out/history/`. It takes about a minute for two months.

| File | What it is |
|---|---|
| `history.md` | what only the exports together show |
| `history.trig` | the dataset: one named graph for each export, one for the findings that cross them |

Each export becomes a named graph called after the month most of its records
fall in (`graph/2026-09`). The graph holds that export's records and exactly
the findings `fleetcheck run` draws from it alone. The No column of an export
is only a row number, so a record is written `2026-09 #17`: row 17 of the
September export. A row that an earlier export already holds (same vehicle,
same minute, same mileage) is the same record and keeps its first name.

The report has five sections:

1. **Exports loaded**, with the rows an earlier export already held.
2. **Faults by system, export by export**, with the change of each system's share.
3. **Persistent faults** (rule R7): the same system of the same vehicle is
   chronic in more than one export. Below it, the vehicles that are chronic in
   every export whatever the system.
4. **Repairs that did not hold across two exports** (rule R8): closed in one
   export, the same component failed again within fourteen days in the next.
   A run on one export cannot see these.
5. **Rules that cross exports**.

Two exports of the same month are refused: the tool says so, writes nothing
and exits with code 2.

## 8. Change a rule or add one

Rules live in `src/fleetcheck/rules.py`. Each is a function that returns a
SPARQL `CONSTRUCT` query and carries the `@rule` decorator. The thresholds
(three days, fourteen days) are constants at the top of that file. After a
change run `.venv/bin/pytest`. Rules R7 and R8 are registered in the same
file with `CROSS_RULES`; they read several named graphs with `GRAPH`.
