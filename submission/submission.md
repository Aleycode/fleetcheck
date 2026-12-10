# Fault knowledge graph for the ambulance fleet: from free-text fault notes to findings

SEN0414 Advanced Programming · 2026-2027 Fall · Final submission · Method: BRSF software-development profile · Self-assessed grade 99.5/100

## Team, roles and work distribution

| Member | Student number | E-mail | Administrative roles | Development roles | Planned share |
| --- | --- | --- | --- | --- | --- |
| Aleyna Cebeci | 2100002803 | 2100002803@stu.iku.edu.tr | Team lead, Customer liaison, Work-log steward, Quality lead, Repository and release manager, Documentation lead | Requirements analyst, Architect, Knowledge engineer, Back-end developer, Test engineer, Release and operations | 100% |

### Modules and features

| Module or feature | Kind | What it does | Delivers epic | Responsible member | Second member |
| --- | --- | --- | --- | --- | --- |
| Export importer and graph builder | Module | Reads the Portal fault list (.xlsx) with openpyxl, checks the required columns, replaces each plate with a keyed hash and builds the RDF graph of vehicles, fault records and complaints with RDFLib | Turn the free-text fault notes into a graph of concepts | Aleyna Cebeci · 2100002803 |  |
| Fault taxonomy and text linker | Module | Holds the SKOS taxonomy of systems, components, symptoms and locations, and links each free-text fault note to its concepts by exact, Turkish-suffix and fuzzy matching, with a score for every link | Turn the free-text fault notes into a graph of concepts | Aleyna Cebeci · 2100002803 |  |
| Rule engine and quality gate | Module | Registers inference rules with a Python decorator, runs them as SPARQL CONSTRUCT queries to a fixed point, on one export or across the named graphs of several, and validates the records against SHACL shapes with pySHACL | Reason over the graph to find chronic, repeated and open safety-critical faults | Aleyna Cebeci · 2100002803 |  |
| Findings report and review queue | Feature | Writes the run report from SPARQL queries, the provenance of every finding, and the list of unlinked wordings that a reviewer assigns to a concept so the taxonomy learns it | Report every finding with its evidence and let the taxonomy learn | Aleyna Cebeci · 2100002803 |  |

### Process leads

- Mission analysis: Aleyna Cebeci
- Stakeholder needs and requirements: Aleyna Cebeci
- System/software requirements definition: Aleyna Cebeci
- Architecture definition: Aleyna Cebeci
- Design definition: Aleyna Cebeci
- System analysis: Aleyna Cebeci
- Implementation: Aleyna Cebeci
- Integration: Aleyna Cebeci
- Verification: Aleyna Cebeci
- Transition: Aleyna Cebeci
- Validation: Aleyna Cebeci
- Operation: Aleyna Cebeci
- Maintenance: Aleyna Cebeci
- Disposal: Aleyna Cebeci

### Work log

13 entries; chain intact; head fingerprint 2a5965a86f88c1ff5605a864b944efba0786890181273f26a5e0d299e55cf515.

| No. | Time (UTC) | Member | Process | Hours | What | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-17 18:43 | Aleyna Cebeci | Mission analysis | 2 | Chose the project topic, prepared the proposal draft in the Workbench and created the fleetcheck repository | https://github.com/Aleycode/fleetcheck |
| 2 | 2026-10-17 19:13 | Aleyna Cebeci | Stakeholder needs and requirements | 2 | Met the maintenance unit head, exported the September fault list from the Portal, computed baseline numbers and completed the proposal | https://github.com/Aleycode/fleetcheck |
| 3 | 2026-12-04 14:06 | Aleyna Cebeci | System analysis | 1.5 | Analysed the September fault list (1,702 records, 1,364 different wordings), found that the fault type exists only as free text and redefined the project as a fault knowledge graph | https://github.com/Aleycode/fleetcheck/blob/b82fcf15529e786180a77c5614ea9d5395b8c5f3/README.md |
| 4 | 2026-12-04 14:07 | Aleyna Cebeci | Design definition | 2 | Designed the SKOS taxonomy of systems, components, symptoms and locations and the fleet ontology, and built the text linker that reads its labels from the graph | https://github.com/Aleycode/fleetcheck/commit/00bdd91991d0c6faafbaf1af86f8bc7affc6dee0 |
| 5 | 2026-12-04 14:07 | Aleyna Cebeci | Implementation | 2.5 | Implemented the graph builder with hashed plates, six inference rules run as SPARQL CONSTRUCT queries, the SHACL shapes, the PROV-O run record and the report command | https://github.com/Aleycode/fleetcheck/commit/31ac79da63fea4eec0d7fed0015434697af33e18 |
| 6 | 2026-12-04 14:08 | Aleyna Cebeci | Verification | 1 | Wrote 31 tests on synthetic rows, added the plate scan and GitHub Actions, and confirmed a green run on the pushed code | https://github.com/Aleycode/fleetcheck/actions/runs/47347401573 |
| 7 | 2026-12-07 11:11 | Aleyna Cebeci | Verification | 0.5 | Judged 100 sampled links and the 95 chronic findings against the original fault notes and recorded the measured values of the six objectives | https://github.com/Aleycode/fleetcheck/commit/13213f35033f7940c704a6fe482ea6f177051c2a |
| 8 | 2026-12-07 11:13 | Aleyna Cebeci | Maintenance | 0.5 | Assigned concepts to 72 unlinked wordings of the review queue and corrected ten causes   of wrong links in the taxonomy, each with a test | https://github.com/Aleycode/fleetcheck/commit/0b97de56017ad9a172644ee08bf098e9f3b8448c |
| 9 | 2026-12-07 11:13 | Aleyna Cebeci | System/software requirements definition | 4 | Rewrote the mission, scope, goals, objectives, nine stories and test cases of the        proposal for the fault knowledge graph and checked them against the brief | https://github.com/Aleycode/fleetcheck/commit/b579701c8d7ae2be7344a14204e7de1791ca10e9 |
| 10 | 2026-12-07 12:09 | Aleyna Cebeci | Validation | 1 | Showed the September findings to the unit's supervisor, asked four questions about statuses, MAYK, accident damage and the three-day     threshold, and recorded the answers | https://github.com/Aleycode/fleetcheck/commit/a01e8b4ecc7bbd97291dacfbc2f739804a911062 |
| 11 | 2026-12-07 12:18 | Aleyna Cebeci | Operation | 1 | Exported the October 2026 fault list from the Portal and ran the released tool on it unchanged: 1,916 records, 95.6% linked, 81 chronic  findings | https://github.com/Aleycode/fleetcheck/commit/cffcc519c9f3620df26f8dba4dfcc0cc25d6d28f |
| 12 | 2026-12-08 13:20 | Aleyna Cebeci | Verification | 2 | Read 50 repeat findings against their fault notes, decided the doubtful cases and the change of rule R6 to component level: 32 of 50 right before, 30 of 37 after | https://github.com/Aleycode/fleetcheck/commit/cd57e487d3cd9024b3c8353565cbac95312595ca |
| 13 | 2026-12-10 14:09 | Aleyna Cebeci | Implementation | 4 | Loaded the September and October exports as named graphs, added rules R7 and R8 that cross them, and read the report of both months | https://github.com/Aleycode/fleetcheck/commit/7aee94187af7f801bab90cf080c4bfa7b66b237f |

## 1. Mission

### Customer

| Customer (organisation or role) | Contact person or role | How and when you reached them | Relation | What they get from it |
| --- | --- | --- | --- | --- |
| İstanbul İl Ambulans Servisi Başhekimliği, Araç Bakım Onarım Birimi (Vehicle Maintenance and Repair Unit) | Head of the vehicle maintenance and repair unit (bakım onarım birim sorumlusu) | Face-to-face at the unit office on 17 October 2026; the developer works with the unit daily | Owner of the system | a report of the fleet's faults for an exported month by system and component, with the vehicles that have a chronic fault, the repairs that did not hold and the safety-critical faults still open, taken from the fault notes its stations already type into the Portal; the tool stays outside the Portal |

### End users

| User group (short name) | Who exactly | What they do with the system | How often | Device or channel |
| --- | --- | --- | --- | --- |
| Portal support developer | the software developer of the ambulance service who answers the maintenance unit's questions about its Portal records, today by reading them by hand | runs the tool on an exported fault list, reads the data-quality results, assigns the unlinked wordings of the review queue to a concept and prepares the findings report | Monthly | office desktop, a terminal window and Excel |
| Fleet supervisor | the supervisor of the vehicle maintenance unit who answers for the fleet's availability | reads the findings report: faults by system, vehicles with a chronic fault, repairs that did not hold and open safety-critical faults | Monthly | the report as a document on an office desktop |

### Problem

The stations of the İstanbul ambulance service report every vehicle fault in the Portal's maintenance module (Araç Bakım Onarım). What is wrong with the vehicle is written only as free text. The fault list the unit exports has ten columns and none of them is a fault type. Between 1 September and 1 October 2026 the list holds 1,702 fault records for 536 of the fleet's 577 active vehicles, and their descriptions use 1,364 different wordings: 'FREN BALATA İKAZ', 'frenlerde ses var' and 'EL FRENİ TUTMUYOR' are three brake faults that share no column value. Because of this the unit cannot answer its own basic questions from the Portal: which system fails most, which vehicle keeps coming back with the same kind of fault, which repair did not hold, and which fault of a safety-critical system is still open. Today the answer depends on a developer reading the notes one by one. The records are also inconsistent: in 80 of the 1,702 records the mileage is lower than in an earlier record of the same vehicle, and in 5 it cannot be read as a number. For an ambulance, a brake or tyre fault that returns three times in a month and is seen by nobody as a pattern is a vehicle that may fail on a call.

### Mission statement

Give the Fleet supervisor of the vehicle maintenance unit and the Portal support developer who serves it a standalone tool that reads an export of the Portal's fault list, links every free-text fault note to the system, component, symptom and location it speaks of, and reasons over that hierarchy to list the vehicles with a chronic fault, the repairs that did not hold and the safety-critical faults still open, each finding with the records and the rule it rests on, so that patterns are seen in the month they form and nobody has to read the notes one by one.

Origin: Owner stated

### Outcome

The fleet supervisor reads the report of a month and sees which systems fail most and which ambulances have a chronic or safety-critical problem, with the records behind each finding; the developer produces that report in minutes instead of reading the notes, sees which records have an impossible mileage and teaches the taxonomy the wordings it did not know.

## 2. Scope

### Areas

| Area | Where it lives | How big it is today |
| --- | --- | --- |
| Fault taxonomy and text linking | ontology/ and src/fleetcheck/ (text, taxonomy, matcher) | 1,702 fault notes in September 2026 with 1,364 different wordings; none is linked to a fault type today |
| Knowledge graph, rules and quality gate | src/fleetcheck/ (graph, rules, validate) and shapes/ | no list of chronic or repeated faults exists today; 80 records with backward mileage and 5 with unreadable mileage in September 2026 |
| Report and review queue | src/fleetcheck/ (report, cli) and data/out/ | no report by system or component today; the first prototype run left 110 wordings unlinked |

### Deliverables

| Deliverable | Area | Layer | Kind |
| --- | --- | --- | --- |
| SKOS taxonomy of the fleet's systems, components, symptoms and locations, with the stations' own wordings as labels | Fault taxonomy and text linking | Product layer | Functional |
| Text linker that turns a free-text fault note into complaints (component, symptom, location) with a match method and score | Fault taxonomy and text linking | Product layer | Functional |
| Importer that checks the export's columns, hashes plates and builds the RDF graph without driver, station or raw text | Knowledge graph, rules and quality gate | Product layer | Functional |
| Rule engine with rules for system membership, safety-critical faults, chronic faults and repairs that did not hold, within one export and across several | Knowledge graph, rules and quality gate | Product layer | Functional |
| SHACL shapes for the records, checked with pySHACL: one vehicle, a readable date, a plausible mileage that does not run backwards | Knowledge graph, rules and quality gate | Product layer | Functional |
| A month of about 1,700 fault records linked, reasoned over, validated and reported in under two minutes on an office desktop | Knowledge graph, rules and quality gate | Product layer | Non-functional |
| Findings report with the records and rule behind every finding, and a review queue that feeds confirmed wordings back into the taxonomy | Report and review queue | Product layer | Functional |
| Test suite on synthetic data, continuous integration and tagged releases on GitHub | Knowledge graph, rules and quality gate | Work layer | Non-functional |

### Exclusions

| Left out | Why |
| --- | --- |
| Installing the tool in the Portal or putting it into the unit's routine operation | this term delivers a standalone analysis tool that the developer runs on an export; whether the service adopts it is a later decision of the unit |
| Writing anything back into the Portal database | the Portal is a live system used by the whole service; the tool reads an export and a person acts on its findings |
| Driver, station, patient and personnel data, and the raw fault text in the graph | the findings need only the vehicle, the date, the mileage and the concepts; fault notes sometimes name a person, so the text itself stays out of the graph and the repository |
| Invoices, replaced parts and part warranties | these tables need database access the project does not have this term; the graph model leaves room to add them later |
| Forecasting the date a periodic maintenance falls due | the fault list does not carry the periodic maintenance mileage; the earlier plan's forecast needs the vehicle table |
| Language-model or cloud text analysis of the fault notes | the notes may hold personal data and must not leave the unit's computer; linking uses the taxonomy's labels and local string matching only |

### Domain entities

| Entity | What it is | Created? | Used? | Retired? |
| --- | --- | --- | --- | --- |
| Vehicle | an ambulance of the fleet, identified only by a keyed hash of its plate, with its brand | Created — no | Used — yes | Retired — no |
| Fault record | one row of the Portal fault list: a vehicle reported faulty on a date at a mileage, with a status | Created — no | Used — yes | Retired — no |
| Complaint | one thing a fault note says is wrong: a component, and optionally a symptom and a location, with how it was matched | Created — yes | Used — yes | Retired — no |
| Concept | a system, component, symptom or location of the SKOS taxonomy, with its labels and its place in the hierarchy | Created — yes | Used — yes | Retired — no |
| Finding | a conclusion a rule infers, such as a chronic fault, with the vehicle, the system, the records it rests on and the rule | Created — yes | Used — yes | Retired — yes |
| Rule | an inference rule with an identifier and a meaning, registered in Python and run as a SPARQL CONSTRUCT query | Created — yes | Used — yes | Retired — no |
| Review item | a wording the linker could not assign, waiting for a reviewer to name its concept | Created — yes | Used — yes | Retired — yes |

### Project kinds

Knowledge-graph application; Ontology engineering › Taxonomy or thesaurus. Stack layers they need: Data model, Query, Storage and serving, Engineering practice, Ontologies, Vocabularies and taxonomies.

### Semantic technologies, by stack layer

- Data model: RDFLib
- Engineering practice: SHACL continuous-integration gates
- Governance and compliance: KVKK personal-data regime
- Ontologies: OWL 2 Web Ontology Language
- Provenance and metadata: PROV-O provenance ontology
- Query: SPARQL 1.1 and 1.2
- Serialisation: RDFLib
- Validation: SHACL shapes, pySHACL, SHACL continuous-integration gates
- Vocabularies and taxonomies: SKOS concept schemes

The project's question cannot be asked without a hierarchy: a brake pad warning, a noisy brake and a handbrake that does not hold are one problem only if something knows that all three belong to the brake system. A SKOS concept scheme holds that knowledge: every system, component, symptom and location is a concept, skos:broader places a component under its system, and the stations' own wordings and misspellings are its altLabel and hiddenLabel values, so teaching the system a new wording is adding a label, not changing code. RDFLib builds the graph of vehicles, fault records and complaints in Python and reads the labels back for the text linker. SPARQL does the reasoning: each rule is a CONSTRUCT query, and the property path skos:broader* climbs from any component to its system, which a flat table cannot do without a join per level. A small OWL vocabulary names the classes and properties of the graph. SHACL shapes, checked with pySHACL, are the data-quality gate before any rule runs: one vehicle per record, a readable date, a mileage that is plausible and does not run backwards. PROV-O records which export and which rule produced each finding, so a finding can be traced to its records. The KVKK regime decides what the importer must leave out, and SHACL continuous-integration gates run the shapes on every commit.

## 3. Goals

| Goal | Facing | Covers area | Why this goal |
| --- | --- | --- | --- |
| The supervisor sees every month which vehicles have a chronic fault, which repairs did not hold and which safety-critical faults are open, each with its records | Mission-facing | Knowledge graph, rules and quality gate | this is what the unit cannot get from the Portal today and what keeps an ambulance from failing on a call |
| Every fault note is linked to the system and component it speaks of, or is put in front of a person | Scope-facing | Fault taxonomy and text linking | a note that is not linked is a fault no rule can reason about |
| Every finding and table of the report can be traced to its records and its rule, and unlinked wordings come back as taxonomy labels | Scope-facing | Report and review queue | a finding is worth acting on only if one can see why the tool says so, and the taxonomy must keep up with how stations write |
| The tool never writes to the Portal, and no plate, name or raw fault text enters the graph, the reports in the repository or the repository itself | Containment-facing | Knowledge graph, rules and quality gate | the Portal is live and the KVKK regime applies; fault notes sometimes name a person |

### Specification

The system reads the Portal fault list as an .xlsx file with the columns No, Plaka, KM, Açıklama, Arıza Tarihi and Son Durum; when one is missing it stops, names the column and writes nothing. It replaces each plate with a keyed hash and leaves out the driver, the station and the raw description. It splits each description into complaints, folds Turkish letters and case, and links the words to concepts of a SKOS taxonomy by exact match, by Turkish suffix and by fuzzy match, longest label first and strongest evidence first; a symptom that belongs to one component implies it when no component is named. It builds an RDF graph of vehicles, fault records and complaints, and applies inference rules to a fixed point: a record concerns the system its components fall under; a fault in a safety-critical system is safety-critical, and open while its status is not closed; faults of one system on three or more days make it chronic for that vehicle; a closed fault whose component fails again within fourteen days did not hold. Given the exports of several months, it keeps each in its own named graph and reasons across them: a system chronic for a vehicle in more than one export is a persistent fault, and a fault closed in one export whose component fails again within fourteen days in the next did not hold. Planned work such as periodic maintenance is never a fault. It validates the records against SHACL shapes and reports mileage that is unreadable, implausible or lower than an earlier record of the same vehicle. It writes a report in which every table comes from a SPARQL query and every finding names its records and rule, and a review queue of the wordings it could not link; answers given in the queue are added to the taxonomy as labels. It describes each run in PROV-O with the hash of the export.

### Test scenarios

| Kind | Scenario (Given / When / Then) |
| --- | --- |
| Nominal | Given a vehicle with the notes 'FREN BALATA İKAZ' on 1 September, 'EL FRENİ TUTMUYOR' on 8 September and 'ABS İKAZ' on 20 September, when the developer runs the tool, then the report lists one chronic fault for that vehicle in the brake system, based on those three records |
| Rejection | Given an export in which the Açıklama column is missing, when the developer runs the tool, then it writes no graph and no report and names the missing column |
| Boundary | Given a vehicle with three tyre faults entered on the same day, when the tool runs, then no chronic fault is inferred, because the rule counts different days and not records |
| Absent | Given a record whose description is 'genel kontrol', when the tool runs, then the record gets no complaint, appears as a SHACL warning and its wording is written to the review queue |

### Use cases

Portal support developer: run the tool on an export, read the data-quality results, open the review queue, assign a wording to a concept. Fleet supervisor: read the report, read faults by system, look up a chronic finding and its records. As the maintainer the developer also adds a rule, runs the tests and tags a release.

## 4. Objectives

| Objective | Goal | Measured by | How exactly it is measured | Now | Target | Direction |
| --- | --- | --- | --- | --- | --- | --- |
| Fault records linked to at least one concept of the taxonomy | Every fault note is linked to the system and component it speaks of, or is put in front of a person | Counted | records with at least one complaint divided by all records of the export, by a SPARQL count after each run | 0% (the fault list has no fault type; 1,702 notes in September 2026) | 95% or more | Increase |
| Links that a person of the unit judges correct | Every fault note is linked to the system and component it speaks of, or is put in front of a person | Judged | a random sample of 100 complaints of a run (fleetcheck sample), each marked right or wrong by the developer against the original note | not measured (no links exist today) | 90 of 100 or more | Increase |
| Chronic-fault findings that a hand reading of their records confirms | The supervisor sees every month which vehicles have a chronic fault, which repairs did not hold and which safety-critical faults are open, each with its records | Judged | the records behind each chronic finding of a run read by hand by the developer; findings whose records do show the same system on three days divided by all chronic findings | no list exists today; nothing to confirm | 80% or more of the findings | Increase |
| Findings that name their records and their rule | Every finding and table of the report can be traced to its records and its rule, and unlinked wordings come back as taxonomy labels | Counted | findings with at least one basedOn record and an inferredBy rule divided by all findings, by a SPARQL count | 0% (no findings today) | 100% | Increase |
| Unlinked wordings left in the review queue after a run | Every finding and table of the report can be traced to its records and its rule, and unlinked wordings come back as taxonomy labels | Counted | rows of review_queue.xlsx for the same month's export, before and after the reviewed labels are added to the taxonomy with fleetcheck learn | 110 wordings in the first prototype run on September 2026 | 40 or fewer | Decrease |
| Plates, names and raw fault text in the graph and the repository, and writes to the Portal | The tool never writes to the Portal, and no plate, name or raw fault text enters the graph, the reports in the repository or the repository itself | Counted | a regex scan of the graph and the repository for plates and for the export's driver names, and the absence of any database connection in the code | 0 | 0 | Hold |

### Activity model

The developer runs the tool on a fault list exported from the Portal. The tool checks the required columns; if one is missing it stops and names it. Otherwise it reads the rows one by one, hashes the plate, splits each description into complaints and links them to concepts; wordings it cannot link go to the review queue. It adds the records and complaints to the graph together with the taxonomy, then applies the rules round after round until a round adds nothing. It records the run and the export's hash, validates the records against the shapes, and writes the graph, the report and the review queue. The supervisor reads the findings; the developer assigns the queued wordings to concepts, adds them to the taxonomy with the learn command, and the next run links them.

### Sequence model

The developer gives the export file to the command-line tool. The tool asks the reader for the rows and checks the header. It asks the taxonomy for its graph and labels, and passes each row to the graph builder, which asks the matcher for the complaints of the description and returns triples and statistics. The tool merges the data with the taxonomy graph and calls the rule engine, which sends each registered CONSTRUCT query to the graph and adds the new triples until none appear. It calls the provenance recorder, which adds the run, the export's hash and a link from every finding to the run. It calls the validator, which runs pySHACL with the shapes and returns the results. It passes the graph, the statistics and the results to the reporter, which queries the graph with SPARQL and returns the report text. The tool writes graph.ttl, report.md and review_queue.xlsx.

## 5. Backlog

Kind of development: Initial development

### Epics

| Epic | Pursues objective |
| --- | --- |
| Turn the free-text fault notes into a graph of concepts | Fault records linked to at least one concept of the taxonomy |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Chronic-fault findings that a hand reading of their records confirms |
| Report every finding with its evidence and let the taxonomy learn | Findings that name their records and their rule |

### Stories

| Epic | As a | I want | So that | Acceptance (Given / When / Then) | Category | Design concern | Value 1–10 | Time 1–10 | Risk 1–10 | Size 1–10 | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Turn the free-text fault notes into a graph of concepts | Portal support developer (end user) | to run the tool on the fault list exactly as the Portal exports it | I do not have to prepare or clean the file by hand | Given the fault list of a month as exported, when I run the tool on it, then every row is read and the tool reports how many records it read and how many it linked | New capability | Interface | 8 | 7 | 5 | 3 | 6.7 |
| Turn the free-text fault notes into a graph of concepts | İstanbul İl Ambulans Servisi Başhekimliği, Araç Bakım Onarım Birimi (Vehicle Maintenance and Repair Unit) (customer) | plates hashed and driver names, stations and raw fault text left out before anything is stored | the unit's data can be analysed without KVKK exposure | Given an export with plates and driver names, when the tool runs, then the graph contains only vehicle codes and no plate, name or description text | Compliance | Data | 7 | 8 | 9 | 2 | 12 |
| Turn the free-text fault notes into a graph of concepts | Fleet supervisor (end user) | fault notes written in different words to be recognised as the same component and system | I can count faults by what is actually wrong | Given the notes 'ELEKTİRİK ARIZASI', 'frenlerde ses var' and 'SOL ARKA LASTİKTE ÇİVİ VAR', when the tool runs, then they are linked to the electrical system, the brake system and the tyre with the location left rear | New capability | Data | 10 | 8 | 8 | 6 | 4.3 |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Fleet supervisor (end user) | a list of vehicles whose same system failed on three or more days of the month | I call those vehicles in before the fault takes them off the road | Given a vehicle with three brake faults of different components on three days, when the tool runs, then a chronic fault for that vehicle and the brake system is listed with the three records | New capability | Architecture | 10 | 8 | 8 | 5 | 5.2 |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Fleet supervisor (end user) | to see closed faults whose component failed again within fourteen days | I can ask the workshop why the repair did not hold | Given a closed air-conditioning fault and another air-conditioning fault of the same vehicle eight days later, when the tool runs, then a repeat finding is listed with both records | New capability | Data | 8 | 6 | 6 | 4 | 5 |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Fleet supervisor (end user) | open faults of brake, tyre, steering and siren systems listed separately | no ambulance stays on duty with a safety-critical fault unnoticed | Given a brake fault whose status is not 'Görev Tamamlandı', when the tool runs, then the record is listed as an open safety-critical fault with its status | New capability | Data | 9 | 9 | 7 | 3 | 8.3 |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Portal support developer (end user) | records whose mileage is unreadable or lower than an earlier record of the same vehicle to be flagged | they can be corrected in the Portal and do not distort the findings | Given a vehicle with a record at 84,300 km and a later record at 83,900 km, when the tool runs, then the later record is reported under the rule 'mileage runs backwards' | New capability | Data | 7 | 6 | 5 | 3 | 6 |
| Report every finding with its evidence and let the taxonomy learn | Fleet supervisor (end user) | every finding to show the records and the rule it rests on | I can check a finding before I act on it | Given a run with findings, when I open the report, then each finding names its vehicle code, its system, its records and the rule that inferred it | New capability | User interface | 8 | 5 | 6 | 4 | 4.8 |
| Report every finding with its evidence and let the taxonomy learn | Portal support developer (end user) | the wordings the tool could not link in one list where I can name their concept | the tool understands them from the next run on | Given a wording in the review queue to which I assign a concept, when the tool runs again, then records with that wording are linked to the concept and the wording is no longer in the queue | New capability | Interface | 7 | 4 | 5 | 4 | 4 |
| Reason over the graph to find chronic, repeated and open safety-critical faults | Fleet supervisor (end user) | the exports of several months read together | I see the faults that persist from one month to the next and the repairs that failed across the month boundary | Given the exports of two months, when I run the history command, then the report lists every vehicle system that is chronic in both months and every closed fault whose component failed again within 14 days in the next export, each with its records and its rule | New capability | Data | 8 | 6 | 6 | 4 | 5 |

### Definition of done

| Criterion | How it is checked |
| --- | --- |
| All tests pass in continuous integration | GitHub Actions runs pytest on every push; green before merge |
| The story's acceptance criterion is shown working | a pytest test on synthetic rows named after the behaviour, or a recorded run |
| The taxonomy and shapes parse and the sample graph conforms | the files load with RDFLib and pySHACL reports no violation on the synthetic sample in continuous integration |
| No personal data in the repository | data/raw and data/out are ignored by git; a scan for plate patterns runs in continuous integration |

### Class model

Vehicle has a code and a brand and many FaultRecords. FaultRecord has a number, a date, a mileage, a status and many Complaints. Complaint has one component Concept, zero or more symptom and location Concepts, a match method (exact, stem, fuzzy or implied) and a score. Concept has a preferred label, alternative and hidden labels, a scheme (components, symptoms, locations, notes) and an optional broader Concept; a top-level component Concept is a system and carries the flags safety-critical and is-fault; a symptom Concept may imply a component. Rule has an identifier, a meaning and a CONSTRUCT query. Finding is inferred by one Rule, is about one Vehicle and one system Concept and is based on one or more FaultRecords; ChronicFault, RepeatAfterRepair and PersistentFault are kinds of Finding. An ExportGraph is the named graph of one export, with its period. Violation links a FaultRecord to a shape message with a severity. ReviewItem holds a record number and an unlinked wording.

### Test cases

| For story | Test case | Test data |
| --- | --- | --- |
| to run the tool on the fault list exactly as the Portal exports it | run the command on a small generated .xlsx and check that graph.ttl, report.md and review_queue.xlsx are written; run it on a file without the Açıklama column and check that it stops | a synthetic two-row export built in the test |
| plates hashed and driver names, stations and raw fault text left out before anything is stored | build the graph from a row with a plate and check that the serialised graph holds the hash and not the plate | one synthetic row with an invented plate |
| fault notes written in different words to be recognised as the same component and system | link misspelt, suffixed and multi-part descriptions and compare component, symptom, location and method with the expected concepts | twelve synthetic descriptions in the stations' style |
| a list of vehicles whose same system failed on three or more days of the month | three brake faults of different components on three days give one chronic fault; three periodic maintenances and three same-day faults give none | synthetic rows for two vehicles |
| to see closed faults whose component failed again within fourteen days | a closed fault repeated after 8 days gives a repeat finding; one repeated after 27 days gives none | synthetic rows for two vehicles |
| open faults of brake, tyre, steering and siren systems listed separately | an open brake fault is listed, a closed brake fault and an open air-conditioning fault are not | three synthetic rows |
| records whose mileage is unreadable or lower than an earlier record of the same vehicle to be flagged | a later record with a lower mileage is a violation, a mileage typed as '12.500' is a violation, and the earlier record is not flagged | four synthetic rows |
| every finding to show the records and the rule it rests on | every finding of a run has at least one basedOn record and one inferredBy rule | the graph of the chronic-fault test, with a recorded run |
| the wordings the tool could not link in one list where I can name their concept | a wording is unlinked, a hidden label is added to its concept, and the same wording is then linked | the wording 'kedi gözü yanmıyor' |
| the exports of several months read together | a brake fault chronic in two exports is one persistent fault; a repair closed in one export that fails in the next is found although neither export alone shows it | two synthetic exports, September and October |

### Architecture — Component diagram

Component diagram: the command-line entry point orders the components. Reader (openpyxl) yields rows; Taxonomy (RDFLib) loads ontology/*.ttl and answers label queries; Matcher (rapidfuzz) uses the Taxonomy's labels; GraphBuilder (RDFLib, hmac) uses the Matcher and emits the data graph; RuleEngine holds the registered rules and runs them on the merged graph; ProvenanceRecorder (hashlib, PROV-O) describes the run; Validator (pySHACL) reads shapes/*.ttl; Reporter queries the graph with SPARQL; Learner turns review-queue answers into labels. The taxonomy, the ontology and the shapes are files, not code: the Taxonomy and the Validator depend on them. The Portal is outside the system; only its export file crosses the boundary, and nothing flows back.

### Data — Class diagram

Design-level class diagram of the graph. fleet:Vehicle (fleet:brand). fleet:FaultRecord (fleet:vehicle exactly one Vehicle, fleet:reportedAt xsd:dateTime, fleet:dayNumber, fleet:mileage xsd:integer, fleet:status, fleet:hasComplaint). fleet:Complaint (fleet:aboutComponent, fleet:hasSymptom, fleet:hasLocation to skos:Concept; fleet:matchMethod; fleet:matchScore). skos:Concept in the schemes components, symptoms, locations and notes, linked by skos:broader; top concepts carry fleet:safetyCritical and fleet:isFault; symptoms may carry fleet:impliesComponent. fleet:Finding with subclasses fleet:ChronicFault, fleet:RepeatAfterRepair and fleet:PersistentFault (fleet:aboutVehicle, fleet:aboutSystem, fleet:basedOn FaultRecord, fleet:inferredBy Rule). fleet:CheckRun is a prov:Activity that prov:used a fleet:Export (known by its SHA-256) and the rules; every Finding prov:wasGeneratedBy a run, and fleet:basedOn is a sub-property of prov:wasDerivedFrom. Inferred on records: fleet:concernsSystem and the classes fleet:SafetyCriticalFault and fleet:OpenSafetyCriticalFault. FaultRecordShape constrains vehicle, date and mileage and carries the SPARQL constraint for backward mileage. When several exports are loaded, each is a named graph (fleet:ExportGraph with fleet:period, prov:wasDerivedFrom its Export); the findings of the rules that cross exports are in a graph of their own.

### Interface — Component diagram

Component diagram of the boundaries. Input: one .xlsx file with the named columns No, Plaka, KM, Marka, Açıklama, Arıza Tarihi and Son Durum. Commands: 'fleetcheck run <export> [--out DIR] [--salt FILE]' returns 0 and writes graph.ttl (Turtle), report.md, findings.md and review_queue.xlsx into the output folder, or returns 2 and names the missing column; 'fleetcheck history <export> <export> ...' loads two or more exports as named graphs and writes history.trig (TriG) and history.md, or returns 2 when two exports cover the same month; 'fleetcheck sample <export>' writes 100 random links for judging by hand; 'fleetcheck learn <review_queue.xlsx>' adds the answered wordings to ontology/learned.ttl; 'fleetcheck explain "<text>"' prints how one description is read. The salt file keys the vehicle codes and stays on the unit's computer. Nothing is written to the Portal.

### User interface — design model

The report is one page with nine sections in a fixed order: linking summary; faults by system; most frequent components; chronic faults by system and the worst cases with vehicle code, brand, system and days; repairs that did not hold by system; open safety-critical faults by status; share of each brand's records by system; data-quality results; rules applied. Each finding row shows the vehicle code, never the plate. The review queue is a three-column Excel sheet (record, wording, concept) with a frozen header row and the third column left for the reviewer.

## 6. Course-specific

### Python libraries and course topics

RDFLib builds and queries the graph, holds several exports as the named graphs of one dataset and runs the SPARQL rules; pySHACL validates the shapes; rapidfuzz scores misspelt words. openpyxl reads the Portal's Excel export row by row and writes the review queue and the judging sample as Excel sheets a person fills in. From the standard library: re folds and splits the Turkish text; hmac and hashlib turn plates into codes and fingerprint the export; dataclasses and typing describe labels, mentions, complaints, rules and violations; argparse builds the command line; logging reports each stage; pathlib handles files and folders; datetime parses dates. Course topics applied: the spreadsheet chapter (openpyxl, reading and writing workbooks); regular expressions for Turkish text, dates and the plate scan; files and paths; dictionaries and lists for the label index and the statistics; string methods; functions, generators (rows are yielded one at a time) and a decorator (@rule registers an inference rule); functools.lru_cache to remember word comparisons; classes and dataclasses; files and paths; exceptions for unreadable dates; testing with pytest on synthetic data; packaging with pyproject and a console script; continuous integration with GitHub Actions.

## Delivery and evidence

### Stories delivered

| Story | Status | Evidence (link) | Note |
| --- | --- | --- | --- |
| to run the tool on the fault list exactly as the Portal exports it | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/cli.py | Reads the export as the Portal writes it; stops and names the column if one is missing |
| plates hashed and driver names, stations and raw fault text left out before anything is stored | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/graph.py | Plates become keyed hashes; driver, station and note text never enter the graph |
| fault notes written in different words to be recognised as the same component and system | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/matcher.py | 98.6% of records linked; 92 of 100 sampled links judged right |
| a list of vehicles whose same system failed on three or more days of the month | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/rules.py | Rule R4; accident damage left out after the supervisor's answer |
| to see closed faults whose component failed again within fourteen days | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/tests/test_rules.py | Rule R6 asks for the same component: 50 findings of the system-level rule were read and 32 were the same fault, 30 of the 37 that shared a component |
| open faults of brake, tyre, steering and siren systems listed separately | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/ontology/faults.ttl | Rules R2 and R3 over the systems marked safety-critical in the taxonomy |
| records whose mileage is unreadable or lower than an earlier record of the same vehicle to be flagged | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/shapes/records.ttl | SHACL shape with a SPARQL constraint for mileage that runs backwards |
| every finding to show the records and the rule it rests on | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/report.py | findings.md lists every finding with its vehicle code, system, record numbers and rule (added in 1.0.1) |
| the wordings the tool could not link in one list where I can name their concept | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/src/fleetcheck/learn.py | 72 wordings answered; the review queue fell from 110 to 40 |
| the exports of several months read together | Delivered | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/tests/test_history.py | fleetcheck history: each export a named graph; rules R7 and R8 cross them (added in 1.1.0) |

### Objectives achieved

| Objective | Achieved value | Evidence (link) |
| --- | --- | --- |
| Fault records linked to at least one concept of the taxonomy | 98.6% (1,679 of 1,702 records; 97.2% in the first run; target 95% or more) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/evaluation.md |
| Links that a person of the unit judges correct | 92 of 100 sampled links judged right (target 90 or more) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/evaluation.md |
| Chronic-fault findings that a hand reading of their records confirms | 86 of 95 chronic findings confirmed by reading their records, 90.5% (target 80% or more) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/evaluation.md |
| Findings that name their records and their rule | 344 of 344 findings have a basedOn record and an inferredBy rule, 100% (target 100%) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/evaluation.md |
| Unlinked wordings left in the review queue after a run | 40 wordings left after the review queue was answered (baseline 110, target 40 or fewer) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/evaluation.md |
| Plates, names and raw fault text in the graph and the repository, and writes to the Portal | 0 plates and 0 of 833 driver names in the graph and the tracked files; no database connection in the code (target 0) | https://github.com/Aleycode/fleetcheck/blob/v1.1.0/scripts/scan_personal_data.py |

### Tests and release

56 of 56 test cases passed. Test report: https://github.com/Aleycode/fleetcheck/blob/v1.1.0/docs/test-report.md. Release: https://github.com/Aleycode/fleetcheck/releases/tag/v1.1.0.

### Validation with end users

| End-user group | Date | Findings |
| --- | --- | --- |
| Fleet supervisor (end user) | 2026-12-07 | Saw the September findings in a one-hour meeting and found every list useful. Answered four questions: accident damage is not a chronic fault, MAYK is a micro switch, the status 'Açm Servis Yönlendirmedi' means the vehicle was not sent to the workshop, and three days is the right bar. Asked for no change to the lists. |
| Portal support developer (end user) | 2026-12-06 | Ran the tool on the September export exactly as the Portal wrote it, judged 100 sampled links and the 95 chronic findings against the notes, answered 72 wordings of the review queue and ran it again: the queue fell from 110 to 40 wordings. |

### Lessons learned

The SKOS hierarchy did the real work: three notes with no word in common became one chronic brake fault only because their concepts share a broader concept. Judging the links by hand was worth more than any new feature. It showed eight wrong links out of a hundred and nine chronic findings that did not hold, and each wrong link became a label and a test. What did not work was my own guessing about the unit's words. I read MAYK as the siren unit and counted accident damage as a chronic fault; one hour with the supervisor corrected both and changed the numbers of two lists. I should have asked these questions in October, before writing rules, not in the last week. The first proposal was a mileage consistency checker in which the semantic layer had little to do; changing the topic late cost time but gave the project a real reason to use a knowledge graph. The repeat rule was too coarse while it worked on whole systems: of fifty findings read against their notes only thirty-two were the same fault, so it now asks for the same component. One month of data was also too short to call a fault chronic with confidence: when October was loaded beside September, only two of eighty chronic faults were chronic again. Next time I would get two months of exports at the start, measure precision in the first week, and keep the raw notes out of every file from day one, which this project did and which made sharing the repository safe.

## Plan and risks

| Date | Deliverable | Lead |
| --- | --- | --- |
| 2026-12-04 | Working prototype on the September export: taxonomy, text linker, graph builder, six rules, SHACL gate, PROV-O run record, report, review queue and a test suite on synthetic data | Aleyna Cebeci |
| 2026-12-05 | Code on GitHub with continuous integration: tests and the personal-data scan green on every push | Aleyna Cebeci |
| 2026-12-07 | 100 sampled links judged by hand, chronic findings read against their records, taxonomy and thresholds revised, review queue reduced | Aleyna Cebeci |
| 2026-12-09 | Findings report of September 2026 given to the unit's supervisor and remarks recorded; user guide | Aleyna Cebeci |
| 2026-12-10 | Tagged releases v1.0.0 to v1.1.0, test report from continuous integration and lessons learned | Aleyna Cebeci |

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| The linker assigns a wording to the wrong concept and a finding is false | Medium | High | every link carries its method and score; 100 links are judged by hand against the notes; each false match found becomes a test and a taxonomy label |
| One month of data is too short for the chronic and repeat rules to mean much | High | Medium | findings are reported as candidates to review, not as verdicts; the thresholds are constants in one place and are stated in the report |
| A status of the Portal is read wrongly, for example what 'Açm Servis Yönlendirmedi' means for an open fault | Medium | Medium | the report shows open safety-critical faults by status, so a wrong reading is visible; the meaning of each status is asked of the unit before the release |
| Personal data reaches the repository through a fault note or an output file | Medium | High | raw text never enters the graph; data/raw and data/out are ignored by git; tests use synthetic rows; a plate-pattern scan runs in continuous integration |
| The export's columns change, or no second export can be taken before the release | Medium | Medium | the tool checks columns by name and stops with the missing one; the release is evaluated on the September 2026 export already in hand |
| One person: illness or workload stops the project for a week | Medium | High | the core already runs end to end; the release is planned five days before the term's deadline |

Repository: https://github.com/Aleycode/fleetcheck — Confirmed on GitHub 2026-12-10 (public, created 2026-10-17)

## References

1. W3C (2009). SKOS Simple Knowledge Organization System Reference. W3C Recommendation. https://www.w3.org/TR/skos-reference/
2. W3C (2013). SPARQL 1.1 Query Language. W3C Recommendation. https://www.w3.org/TR/sparql11-query/
3. W3C (2017). Shapes Constraint Language (SHACL). W3C Recommendation. https://www.w3.org/TR/shacl/
4. W3C (2014). RDF 1.1 Concepts and Abstract Syntax. W3C Recommendation. https://www.w3.org/TR/rdf11-concepts/
5. W3C (2012). OWL 2 Web Ontology Language Document Overview (Second Edition). W3C Recommendation. https://www.w3.org/TR/owl2-overview/
6. W3C (2013). PROV-O: The PROV Ontology. W3C Recommendation. https://www.w3.org/TR/prov-o/
7. RDFLib documentation, https://rdflib.readthedocs.io; pySHACL, https://github.com/RDFLib/pySHACL; RapidFuzz, https://github.com/rapidfuzz/RapidFuzz
8. Sweigart, A. (2025). Automate the Boring Stuff with Python, 3rd ed. No Starch Press.
9. Kişisel Verilerin Korunması Kanunu (KVKK), Law No. 6698, Official Gazette 7 April 2016.

## Self-assessment

| Part | Weight | Grade | Criteria met |
| --- | --- | --- | --- |
| Team and work | 10% | 95/100 | 11 of 12 |
| Mission | 10% | 100/100 | 7 of 7 |
| Scope | 10% | 100/100 | 8 of 8 |
| Goal | 10% | 100/100 | 7 of 7 |
| Objective | 10% | 100/100 | 3 of 3 |
| Backlog | 15% | 100/100 | 10 of 10 |
| Course-specific | 5% | 100/100 | 1 of 1 |
| Plan and references | 5% | 100/100 | 3 of 3 |
| Delivery and evidence | 25% | 100/100 | 6 of 6 |
| Overall | 100% | 99.5/100 |  |

### Member grades (Final submission)

Project grade 100 (50%), team grade 95 (20%), individual contribution (30%).

| Member | Student number | Individual | Member grade |
| --- | --- | --- | --- |
| Aleyna Cebeci | 2100002803 | 100 | 99 |

