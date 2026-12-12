"""Small command-line navigation for the course."""

from __future__ import annotations

import argparse
import re
import unicodedata
from collections.abc import Iterator, Sequence
from pathlib import Path

from learn_python_quick import __version__
from learn_python_quick.progress import PATHS, checklist, plan, progress, read_progress

ROADMAP: tuple[tuple[str, str], ...] = (
    ("01-04", "Modern Python: functions, collections, types, files, regex, and HTTP"),
    ("05-07", "Data Science: NumPy, pandas, metrics, pipelines, trees, and XGBoost"),
    ("08-12", "MLE: PyTorch, embeddings, recommenders, APIs, and performance"),
)


COURSE_ROW = re.compile(
    r"^\|[^|]*\|\s*\[([^]]+)\]\(((?:chapters|exercises)/[^)]+)/README\.md\)\s*\|([^|]+)\|",
    re.MULTILINE,
)


def course_entries() -> Iterator[tuple[str, str, str]]:
    """Use the README tables both in a checkout and in an installed wheel."""
    root = Path(__file__).resolve().parents[2]
    if (root / "chapters").is_dir() and (root / "README.md").is_file():
        readme = (root / "README.md").read_text(encoding="utf-8")
    else:
        from importlib.metadata import metadata

        readme = metadata("learn-python-quick")["Description"]
    for match in COURSE_ROW.finditer(readme):
        title, directory, skills = match.groups()
        yield title, directory, skills.strip().replace("`", "")


def _search_text(text: str) -> str:
    """Match accented titles and words from file names with ordinary spaces."""
    letters = unicodedata.normalize("NFD", text.casefold())
    plain = "".join(letter for letter in letters if not unicodedata.combining(letter))
    return plain.replace("_", " ").replace("-", " ")


def _matching_entries(
    terms: Sequence[str], level: str | None = None
) -> Iterator[tuple[str, str, str]]:
    words = _search_text(" ".join(terms)).split()
    if terms and not words:
        raise ValueError("Enter at least one topic word.")
    for title, directory, skills in course_entries():
        if level and not directory.startswith(f"exercises/{level}/"):
            continue
        if words:
            text = _search_text(f"{title} {directory} {skills}")
            if not all(word in text for word in words):
                continue
        yield title, directory, skills


def find(terms: Sequence[str], level: str | None, *, remaining: bool = False) -> int:
    """Print matching lessons and practice commands without importing the examples."""
    completed: set[str] = set()
    if remaining:
        _, text = read_progress()
        completed = {task.link for task in checklist(text) if task.done}
    found = 0
    for title, directory, skills in _matching_entries(terms, level):
        if f"{directory}/README.md" in completed:
            continue
        found += 1
        print(f"{title} — {skills}")
        print(f"  {directory}/README.md")
        if directory.startswith("exercises/"):
            print(f"  make exercise ID={directory.removeprefix('exercises/')}")
    return found


def practice(terms: Sequence[str], level: str | None, minutes: int | None, ready: bool) -> None:
    """Suggest unfinished exercises using the time and reading in each exercise guide."""
    if minutes is not None and minutes < 1:
        raise ValueError("--minutes must be at least 1.")
    personal, text = read_progress()
    root = personal.parent.parent
    tasks = {task.link: task for task in checklist(text)}
    suggestions: list[tuple[list[str], str]] = []
    for title, directory, _ in _matching_entries(terms, level):
        if not directory.startswith("exercises/"):
            continue
        link = f"{directory}/README.md"
        task = tasks.get(link)
        if task is None or task.done:
            continue
        guide = (root / link).read_text(encoding="utf-8")
        intro = guide.partition("**Read first:**")
        duration = re.search(r"(\d+)[\u2013-](\d+) min", intro[0])
        reading = re.findall(r"\(\.\./\.\./\.\./(chapters/[^)]+)\)", intro[2].split("\n\n", 1)[0])
        if not duration or not reading or any(item not in tasks for item in reading):
            raise ValueError(f"Check the time and required reading in {link}.")
        if minutes is not None and int(duration[2]) > minutes:
            continue
        missing = [tasks[item].title for item in reading if not tasks[item].done]
        if ready and missing:
            continue
        details = f"{title} · {duration[0]}\n  {link}\n  make exercise ID={task.key}"
        suggestions.append((missing, details))
    if not suggestions:
        print("No unfinished exercises fit. Try a longer session or run 'lpq practice'.")
        return
    for missing, details in sorted(suggestions, key=lambda item: len(item[0])):
        print(details)
        print("  Read first: " + "; ".join(missing) if missing else "  Ready to practice")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lpq",
        description="Navigate the Learn Python Quick curriculum.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("roadmap", help="Show the three curriculum stages.")
    search = subparsers.add_parser("find", help="Search chapters and exercises by topic.")
    search.add_argument("terms", nargs="*", help="Match all words, e.g. pandas missing.")
    search.add_argument("--level", choices=("easy", "medium", "hard"), help="Only exercises.")
    search.add_argument("--remaining", action="store_true", help="Hide checked tasks (checkout).")
    drills = subparsers.add_parser(
        "practice", help="Choose an unfinished exercise by time and reading."
    )
    drills.add_argument("terms", nargs="*", help="Match all topic words in an exercise.")
    drills.add_argument("--level", choices=("easy", "medium", "hard"), help="Exercise level.")
    drills.add_argument(
        "--minutes", type=int, metavar="N", help="Fit the full time estimate in N minutes."
    )
    drills.add_argument(
        "--ready", action="store_true", help="Require all assigned reading to be checked."
    )
    schedule = subparsers.add_parser("plan", help="Split unfinished tasks into study sessions.")
    schedule.add_argument("--path", choices=PATHS, default="mle", help="Choose a learning goal.")
    schedule.add_argument("--sessions", type=int, default=5, help="Maximum sessions (default: 5).")
    schedule.add_argument("--exercises-only", action="store_true", help="Plan practice only.")
    schedule.add_argument("--topic", nargs="+", help="Match all topic words, just like lpq find.")
    track = subparsers.add_parser("progress", help="Show the next task in your checkout.")
    track.add_argument("--path", choices=PATHS, default="mle", help="Choose a learning goal.")
    track.add_argument("--list", action="store_true", help="Show all task IDs and checkboxes.")
    track.add_argument("--next", type=int, default=1, metavar="N", help="Plan N unfinished tasks.")
    track.add_argument("--dry-run", action="store_true", help="Preview edits without saving.")
    edits = track.add_mutually_exclusive_group()
    edits.add_argument("--done", nargs="+", metavar="ID", help="Mark tasks complete locally.")
    edits.add_argument("--undo", nargs="+", metavar="ID", help="Reopen completed tasks.")
    edits.add_argument(
        "--from-plan", type=Path, metavar="FILE", help="Mark checked tasks from a saved plan."
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    """Run the course navigation CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "practice":
        try:
            practice(args.terms, args.level, args.minutes, args.ready)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Cannot suggest practice: {exc}\n")
        return
    if args.command == "plan":
        try:
            links = None
            if args.topic:
                links = {f"{folder}/README.md" for _, folder, _ in _matching_entries(args.topic)}
            plan(args.path, args.sessions, exercises_only=args.exercises_only, links=links)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Cannot plan study sessions: {exc}\n")
        return
    if args.command == "progress":
        try:
            progress(
                args.path,
                args.list,
                args.done,
                args.undo,
                args.next,
                from_plan=args.from_plan,
                dry_run=args.dry_run,
            )
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Cannot read or update the checklist: {exc}\n")
        return
    if args.command == "find":
        try:
            matches = find(args.terms, args.level, remaining=args.remaining)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Cannot read the course: {exc}\n")
        if not matches:
            parser.exit(1, "No matches. Try a shorter topic or run 'lpq find' for all entries.\n")
        return
    if args.command != "roadmap":
        parser.print_help()
        return

    print("Learn Python Quick roadmap\n")
    print("  Start: Chapter 00 teaches the run-change-test learning loop.\n")
    for chapters, outcome in ROADMAP:
        print(f"  Chapters {chapters}: {outcome}")
    print("\nNext: open chapters/00_start_here/README.md")
    print("Track: lpq progress --list  |  docs/learning-paths.md#my-progress")
    print("Plan: lpq plan --path python --sessions 3")
    print("Search: lpq find pandas  |  lpq find --level easy")
    print("Practice: lpq practice --minutes 40")
