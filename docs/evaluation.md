# Evaluation on the September 2026 export

The tool was run on the Portal's fault list of September 2026 (1,702 records).
The export, the outputs and the sheets used for judging hold real fault notes
and stay on the developer's computer; this file gives only counts.

| | Objective | Target | Measured | Met |
|---|---|---|---|---|
| O1 | Records linked to at least one concept | 95% or more | 97.2% in the first run, 98.6% after the review queue was answered | yes |
| O2 | Sampled links judged correct | 90 of 100 or more | 92 of 100 | yes |
| O3 | Chronic findings confirmed by reading their records | 80% or more | 86 of 95 (90.5%) | yes |
| O4 | Findings that name their records and their rule | 100% | 344 of 344 | yes |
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
follow-up, not a fault that keeps coming back; the unit's answer below removed
them. And "arka kabin" (rear cabin) is
read as the patient cabin even where it only says where an electrical fault is.

## After the unit's answers (7 December)

Four questions the evaluation raised were put to the unit's supervisor. Two
answers changed the tool, two confirmed it:

| Question | Answer | Change |
|---|---|---|
| Is accident damage with its follow-up a chronic fault? | No | Body and mirror carry `fleet:accidentDamage true` and rule R4 leaves them out; a window that keeps failing still counts |
| What is "MAYK"? | The micro switch of a mechanism: it loses contact, sticks or fails electrically | The label moved from the siren unit to the electrical wiring concept |
| What does the status "Açm Servis Yönlendirmedi" mean? | It is the vehicle's last status in the AÇM management screen: AÇM has not sent the vehicle to the workshop | The tool's reading (the fault is open) stands |
| Is the same system on three different days of a month the right bar for "chronic"? | Yes | None: the threshold stays at three |

The run after these changes gives 80 chronic findings on 67 vehicles (93 on 75
before) and 41 open safety-critical records (44 before, because MAYK had been
read as part of the siren).

## O4: every finding can be traced

A SPARQL count over `graph.ttl` of the last run: 80 chronic findings and 264 repeat
findings, 344 in all, each with at least one `fleet:basedOn` record and a
`fleet:inferredBy` rule.

## O6: personal data

- The plate pattern of `scripts/scan_personal_data.py` finds nothing in the
  tracked files (it runs on every push) and nothing in `graph.ttl`.
- None of the export's 833 driver names occurs in `graph.ttl` or in a tracked file.
- The code imports no database library and opens no network connection.

## The repeat rule read by hand (8 December)

Rule R6 had not been checked. Fifty of its 370 September findings were drawn at
random (seed 2026); for each, the note of the closed fault and the note that
followed within fourteen days were read side by side. The question was whether
the second note is the first fault coming back. Three doubtful rows were
decided by the developer.

| | Findings | Same fault came back |
|---|---|---|
| All fifty (rule at system level) | 50 | 32 (64%) |
| Both records name the same component | 37 | 30 (81%) |
| Only the system is the same | 13 | 2 |

The rule now asks for the same component in both records. On the sample this
keeps 30 of the 32 right findings and drops 11 of the 18 wrong ones. A test
holds the case that showed the fault (a blown bulb followed by a charging
warning). Seven wrong findings remain even with the same component, for
example two different tyre faults ten days apart.

| Repeat findings | System level | Component level |
|---|---|---|
| September 2026 | 370 | 264 |
| October 2026 | 432 | 292 |

## A second month: October 2026

On 7 December the released tool (1.0.1) was run unchanged on the Portal's fault
list of October 2026, a month it had not seen. The taxonomy and the learned
labels were those of the September work.

| | September | October |
|---|---|---|
| Records | 1,702 | 1,916 |
| Records linked to a concept | 98.6% | 95.6% |
| Wordings left in the review queue | 40 | 177 |
| Chronic findings (vehicles) | 80 (67) | 81 (70) |
| Repeat findings (component level) | 264 | 292 |
| Open safety-critical records | 41 | 36 |
| Records with mileage lower than an earlier record | 80 | 115 |
| Run time | about 40 s | about 45 s |

Coverage on the unseen month is still above the 95% target, three points below
the month the labels were tuned on. The October export has five columns more
than the September one; the tool finds its columns by name and was not
affected. The October links and findings were not judged by hand.

## Two months in one dataset (10 December)

`fleetcheck history` loaded the September and October exports as two named
graphs and ran the two rules that cross them.

| | |
|---|---|
| Records | 1,702 and 1,916; 15 rows of the October export were already in the September export (1 October) and are one record each |
| Persistent faults (R7: same vehicle, same system, chronic in both months) | 2, both on one vehicle |
| Vehicles with a chronic fault in both months, whatever the system | 12 |
| Repeats across the two exports (R8) | 64 findings on 61 October records |
| Largest change of a system's share | tyres and rims, 14.3% of records to 21.6% |
| Run time | about 65 s |

Of 80 and 81 chronic faults only two are the same vehicle and system in both
months: a system that fails on three days of one month rarely does so again
the next month, while twelve vehicles are chronic both months in different
systems. The 64 repeats across the month boundary are findings neither
single-month run can make.

The export's No column turned out to be a row number, not a fault number of
the Portal: both exports start at 1. Inside one export it still names a record;
across exports a record is named by its period and row.

## Other numbers

| | |
|---|---|
| Run time for 1,702 records | about 40 s on a laptop |
| Tests | 56, all on synthetic rows |
| Open safety-critical records | 41 (37 with the status "Açm Servis Yönlendirmedi", 4 "Araç Serviste") |
| Records with mileage lower than an earlier record | 80 |
| Records with unreadable mileage | 5 |

## What these numbers do not show

- Two months of data. Three days in a month is a low bar for "chronic", and a
  repeat within fourteen days can be a different fault of the same component.
- Precision was measured on links, not on whole notes: a note with a fault the
  tool did not see is not counted as an error here. The unlinked share (1.4% of
  records) is the only measure of what was missed.
- The repeat findings were read on a sample of fifty from one month; the
  component-level rule itself was not sampled again after the change.
- The findings that cross the two exports (rules R7 and R8) were counted and
  checked against an independent count in Python. They have not been sampled
  by hand yet, so the share of the 64 repeats that are the same fault is
  still to be measured; tyres are where a second look is most useful, since
  a second puncture is not a repair that failed.
