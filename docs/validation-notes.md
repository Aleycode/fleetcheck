# Validation with the unit

The findings of the September 2026 export were shown to the supervisor of the
Vehicle Maintenance and Repair Unit on 7 December 2026, in a meeting of about
one hour. No names are recorded here.

## What was shown

A Turkish print of the run's findings, made on the developer's computer for
this meeting and not kept in the repository because it shows plates and fault
notes: faults by system, the 80 chronic faults with their records, the 41 open
safety-critical records with their status, the repairs that did not hold, and
the records whose mileage runs backwards. The supervisor was told what the tool
is: a course project that reads an export, connects to nothing and writes
nothing to the Portal, and whose lists are candidates to look at.

## Questions and answers

| Question | Answer of the supervisor | Effect |
|---|---|---|
| What does the status "Açm Servis Yönlendirmedi" mean? | It is the vehicle's last status in the AÇM management screen: AÇM has not sent the vehicle to the workshop | The tool reads such a record as open; this is right |
| What is "MAYK" in the notes? | The micro switch of a mechanism: it loses contact, sticks or fails electrically | The label moved from the siren unit to the electrical wiring; open safety-critical records fell from 44 to 41 |
| Is accident damage with its follow-up controls a chronic fault? | No | Body and mirror damage no longer counts towards a chronic fault; findings fell from 93 to 80 |
| Is the same system on three different days of a month the right bar for "chronic"? | Yes | The threshold stays at three |
| Which lists are useful, which are not, what is missing? | All of them are useful; no change was asked for | None |

## What this validation covers and what it does not

- The supervisor saw the lists once, on one month of data. Nobody in the unit
  has worked with them over time, and the tool is not in the unit's use.
- The two changes the answers led to are in the code with tests
  (`tests/test_rules.py::test_accident_damage_is_never_chronic`,
  `tests/test_matcher.py::test_mayk_is_a_micro_switch`).
- The share of right links and right findings was measured by the developer's
  reading in `docs/evaluation.md`, not in this meeting.
