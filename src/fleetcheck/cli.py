"""Command line: fleetcheck run | history | sample | learn | explain."""
from __future__ import annotations

import argparse
import logging
import secrets
import time
from pathlib import Path

from .graph import build_graph
from .learn import learn as learn_labels
from .matcher import Matcher
from .provenance import record_run
from .history import build_dataset
from .report import build as build_report, findings as build_findings, history as build_history
from .rules import infer
from .taxonomy import Taxonomy
from .validate import check
from .xlsx_reader import read_rows, write_sheet

log = logging.getLogger("fleetcheck")
REQUIRED_COLUMNS = {"No", "Plaka", "KM", "Açıklama", "Arıza Tarihi", "Son Durum"}


def _salt(path: Path) -> bytes:
    """The secret that keys the vehicle codes; created once, never committed."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(secrets.token_bytes(32))
        log.info("created a new salt at %s", path)
    return path.read_bytes()


def run(args: argparse.Namespace) -> int:
    started = time.perf_counter()
    rows = list(read_rows(args.export))
    missing = sorted(REQUIRED_COLUMNS - set(rows[0])) if rows else sorted(REQUIRED_COLUMNS)
    if missing:
        # A partial export would give a partial graph and misleading findings.
        log.error("the export has no column %s; nothing was checked", ", ".join(missing))
        return 2
    taxonomy = Taxonomy.load()
    data, stats = build_graph(rows, Matcher(taxonomy), _salt(args.salt))
    log.info("read %d records, linked %.1f%%", stats.records, stats.coverage * 100)

    graph = taxonomy.graph + data  # rules need the hierarchy and the records together
    added = infer(graph)
    log.info("inference added %d triples", sum(added.values()))
    record_run(graph, args.export)
    violations = check(graph)
    log.info("SHACL reported %d results", len(violations))

    args.out.mkdir(parents=True, exist_ok=True)
    graph.serialize(args.out / "graph.ttl", format="turtle")
    (args.out / "report.md").write_text(build_report(graph, stats, violations, added), encoding="utf-8")
    (args.out / "findings.md").write_text(build_findings(graph), encoding="utf-8")
    write_sheet(args.out / "review_queue.xlsx",
                ["record", "wording", "concept (fill in to teach the taxonomy)"],
                ([number, wording, ""] for number, wording in stats.unlinked), title="Review queue")
    log.info("wrote %s in %.1f s", args.out, time.perf_counter() - started)
    return 0


def history(args: argparse.Namespace) -> int:
    """Load several exports as named graphs and report what only they together show."""
    started = time.perf_counter()
    exports = []
    for path in args.exports:
        rows = list(read_rows(path))
        missing = sorted(REQUIRED_COLUMNS - set(rows[0])) if rows else sorted(REQUIRED_COLUMNS)
        if missing:
            log.error("%s has no column %s; nothing was checked", path.name, ", ".join(missing))
            return 2
        exports.append((path, rows))
    try:
        dataset, periods, added = build_dataset(exports, Taxonomy.load(), _salt(args.salt))
    except ValueError as problem:
        log.error("%s; nothing was written", problem)
        return 2
    for period in periods:
        log.info("%s: %d records, %d already in an earlier export", period.name, period.stats.records,
                 period.stats.seen_before)
    log.info("rules across exports added %d triples", sum(added.values()))

    args.out.mkdir(parents=True, exist_ok=True)
    dataset.serialize(args.out / "history.trig", format="trig")
    (args.out / "history.md").write_text(build_history(dataset, periods, added), encoding="utf-8")
    log.info("wrote %s in %.1f s", args.out, time.perf_counter() - started)
    return 0


def sample(args: argparse.Namespace) -> int:
    """Draw complaints at random for a person to judge right or wrong."""
    import random

    taxonomy = Taxonomy.load()
    matcher = Matcher(taxonomy)
    drawn = []
    for row in read_rows(args.export):
        for complaint in matcher.complaints(row.get("Açıklama", ""))[0]:
            drawn.append([row.get("No", ""), row.get("Açıklama", "").replace("\n", " / "),
                          taxonomy.pref_label(complaint.component), complaint.method, ""])
    random.Random(args.seed).shuffle(drawn)
    write_sheet(args.out, ["record", "description", "linked component", "method", "correct? (y/n)"],
                drawn[: args.size], title="Judge sample")
    log.info("wrote %d complaints to %s (holds raw text: keep it out of git)", min(args.size, len(drawn)), args.out)
    return 0


def learn(args: argparse.Namespace) -> int:
    added, unknown = learn_labels(args.queue)
    log.info("added %d labels to the taxonomy", added)
    for name in unknown:
        log.warning("no concept is called %r", name)
    return 0


def explain(args: argparse.Namespace) -> int:
    taxonomy = Taxonomy.load()
    complaints, unlinked = Matcher(taxonomy).complaints(args.text)
    for complaint in complaints:
        symptoms = ", ".join(taxonomy.pref_label(s) for s in complaint.symptoms) or "-"
        locations = ", ".join(taxonomy.pref_label(l) for l in complaint.locations) or "-"
        print(f"{taxonomy.pref_label(complaint.component)}  | symptom: {symptoms} | location: {locations}"
              f" | {complaint.method} {complaint.score}")
    for wording in unlinked:
        print(f"UNLINKED: {wording}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fleetcheck", description=__doc__)
    commands = parser.add_subparsers(required=True)

    run_parser = commands.add_parser("run", help="build the graph, infer, validate and report")
    run_parser.add_argument("export", type=Path, help="the Portal fault list (.xlsx)")
    run_parser.add_argument("--out", type=Path, default=Path("data/out"))
    run_parser.add_argument("--salt", type=Path, default=Path("data/raw/.salt"))
    run_parser.set_defaults(handler=run)

    history_parser = commands.add_parser("history", help="load several exports as named graphs and reason across them")
    history_parser.add_argument("exports", type=Path, nargs="+", help="two or more Portal fault lists (.xlsx)")
    history_parser.add_argument("--out", type=Path, default=Path("data/out/history"))
    history_parser.add_argument("--salt", type=Path, default=Path("data/raw/.salt"))
    history_parser.set_defaults(handler=history)

    sample_parser = commands.add_parser("sample", help="draw complaints for judging the linker by hand")
    sample_parser.add_argument("export", type=Path)
    sample_parser.add_argument("--size", type=int, default=100)
    sample_parser.add_argument("--seed", type=int, default=2026)
    sample_parser.add_argument("--out", type=Path, default=Path("data/out/judge_sample.xlsx"))
    sample_parser.set_defaults(handler=sample)

    learn_parser = commands.add_parser("learn", help="add the review queue's answers to the taxonomy")
    learn_parser.add_argument("queue", type=Path, help="review_queue.xlsx with the concept column filled in")
    learn_parser.set_defaults(handler=learn)

    explain_parser = commands.add_parser("explain", help="show how one description is read")
    explain_parser.add_argument("text")
    explain_parser.set_defaults(handler=explain)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parser.parse_args(argv)
    return args.handler(args)
