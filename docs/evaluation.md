# Evaluation on the September 2026 export

The tool was run on the Portal's fault list of September 2026 (1,702 records).
The export, the outputs and the sheets used for judging hold real fault notes
and stay on the developer's computer; this file gives only counts.

| | Objective | Target | Measured | Met |
|---|---|---|---|---|
| O1 | Records linked to at least one concept | 95% or more | 97.2% in the first run, 98.6% after the review queue was answered | yes |
| O2 | Sampled links judged correct | 90 of 100 or more | 92 of 100 | yes |
| O3 | Chronic findings confirmed by reading their records | 80% or more | 86 of 95 (90.5%) | yes |
| O4 | Findings that name their records and their rule | 100% | 461 of 461 | yes |
| O5 | Wordings left in the review queue | 40 or fewer | 110 before, 40 after | yes |
| O6 | Plates, names and raw text in the graph and the repository | 0 | 0 | yes |

## O1 and O5: coverage and the review queue

The first run (4 December) linked 1,654 of 1,702 records and left 110 wordings
in `review_queue.xlsx`. On 6 December a concept was written next to 72 of
them; `fleetcheck learn` added 65 new hidden labels to `ontology/learned.ttl`
(seven wordings occurred twice). The next run linked 1,679 records (98.6%) and
left 40 wordings.

The 40 that remain are of three kinds: notes that name no system ("a noise from
below"), notes that are not faults (a test vehicle, a repeated job, a wrong
file) and two notes that hold a person's name or a plate and were left out on
purpose. `learned.ttl` is ignored by git because its labels are wordings of
real notes; a fresh clone therefore starts from the 110.

## O2: precision of the linker

`fleetcheck sample` drew 100 complaints of the first run at random (seed 2026).
Each was marked right or wrong against the original note: right when the linked
component is one of the things the note complains about.

| Method | Links | Right |
|---|---|---|
| exact | 77 | 73 |
| stem | 17 | 15 |
| implied by a symptom | 4 | 2 |
| fuzzy | 2 | 2 |
| **all** | **100** | **92** |

The eight wrong links and what was done:

| Cause | Fixed |
|---|---|
| "tepe" alone read as the roof siren in a note about the roof aerial | yes: the bare label was removed |
| "pulls to the left" read as loss of traction, so the engine | yes: new symptom "pulls to one side", which implies the running gear |
| oil leak at a wheel read as engine oil | yes: label on the axle concept |
| the sliding glass of a door read as the door | yes: label on the glass concept |
| "biyomedikal" read as a medical device, where it names the unit a device was sent to | yes: moved from the components to the dispatch notes |
| "balata" after a clutch complaint read as brake pad | no |
| a cracked chassis read as body damage | no: the taxonomy has no chassis concept |
| no power to the medical devices read as a device fault | no |

Every fixed cause has a test in `tests/test_matcher.py`.

## O3: chronic findings

The run after learning gave 95 chronic findings (a vehicle whose same system
failed on three or more days). For each, every record behind it was read with
its note. A finding counts as confirmed when, after wrong links are set aside,
the notes still show that system on three different days.

86 of 95 were confirmed. The nine that were not:

| Cause | Findings |
|---|---|
| a wrong link, without which fewer than three days remain | 6 |
| the patient cabin named only as the place of an electrical or lighting fault | 2 |
| a beacon on the sliding door counted as a sliding-door fault | 1 |

Five of the wrong links were fixed in the taxonomy and have tests (beacon of
the sliding door, slippery-road warning, wiper rubber, "stalls" read as stop
lamp, seat-belt buckle read as wiring). After these fixes the run gives 93
chronic findings on 75 vehicles.

Two limits show in the confirmed findings as well. Thirteen of them are body
damage: an accident, then a control after the repair, then a repeated job. The
records do show the body on three days, but this is one accident and its
follow-up, not a fault that keeps coming back. And "arka kabin" (rear cabin) is
read as the patient cabin even where it only says where an electrical fault is.

## O4: every finding can be traced

A SPARQL count over `graph.ttl`: 93 chronic findings and 368 repeat findings,
461 in all, each with at least one `fleet:basedOn` record and a
`fleet:inferredBy` rule.

## O6: personal data

- The plate pattern of `scripts/scan_personal_data.py` finds nothing in the
  tracked files (it runs on every push) and nothing in `graph.ttl`.
- None of the export's 833 driver names occurs in `graph.ttl` or in a tracked file.
- The code imports no database library and opens no network connection.

## Other numbers

| | |
|---|---|
| Run time for 1,702 records | about 40 s on a laptop |
| Tests | 42, all on synthetic rows |
| Open safety-critical records | 44 (39 with the status "Açm Servis Yönlendirmedi", 5 "Araç Serviste") |
| Records with mileage lower than an earlier record | 80 |
| Records with unreadable mileage | 5 |

## What these numbers do not show

- One month of data. Three days in a month is a low bar for "chronic", and a
  repeat within fourteen days can be a different fault of the same system.
- Precision was measured on links, not on whole notes: a note with a fault the
  tool did not see is not counted as an error here. The unlinked share (1.4% of
  records) is the only measure of what was missed.
- The repeat findings (rule R6) were not read by hand.
