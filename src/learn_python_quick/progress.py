"""Read and update the course's Markdown checklist without running learner code."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

PATHS = ("python", "data", "mle")
TASK = re.compile(r"^- \[([ xX])\] \[([^]]+)\]\(([^)]+)\)", re.MULTILINE)


@dataclass(frozen=True)
class Task:
    key: str
    title: str
    link: str
    done: bool
    position: int
    stage: int


def checklist(text: str) -> list[Task]:
    """Derive the task order and short IDs from the existing learning paths."""
    start = text.index("## My progress")
    end = text.index("## Retention plan", start)
    tasks: list[Task] = []
    for match in TASK.finditer(text, start, end):
        mark, title, link = match.groups()
        link = link.removeprefix("../")
        if link.startswith("chapters/"):
            key = link.split("/")[1].split("_")[0]
            stage = 0 if key <= "04" else 1 if key <= "07" else 2
        elif link.startswith("exercises/"):
            key = link.removeprefix("exercises/").removesuffix("/README.md")
            stage = ("easy", "medium", "hard").index(key.split("/")[0])
        elif link == "metrics.md":
            key, link, stage = "metrics", "docs/metrics.md", 1
        else:
            continue
        tasks.append(Task(key, title, link, mark != " ", match.start(1), stage))
    if not tasks or len({item.key for item in tasks}) != len(tasks):
        raise ValueError("Missing or duplicate tasks in the learning checklist.")
    return tasks


def progress(path: str, show_all: bool, done: list[str] | None, undo: list[str] | None) -> None:
    """Keep personal edits in a sibling file so relative links continue to work."""
    cwd = Path.cwd()
    docs = next(
        (
            root / "docs"
            for root in (cwd, *cwd.parents)
            if (root / "docs/learning-paths.md").is_file()
        ),
        None,
    )
    if docs is None:
        raise ValueError("Run 'lpq progress' from your Learn Python Quick checkout.")
    personal = docs / "my-progress.md"
    source = personal if personal.exists() else docs / "learning-paths.md"
    text = source.read_bytes().decode("utf-8")
    tasks = checklist(text)
    changes = set(done or undo or [])
    unknown = changes.difference(task.key for task in tasks)
    if unknown:
        raise ValueError(f"Unknown ID: {', '.join(sorted(unknown))}. Run 'lpq progress --list'.")
    if changes:
        characters = list(text)
        for task in tasks:
            if task.key in changes:
                characters[task.position] = "x" if done else " "
        text = "".join(characters)
        with TemporaryDirectory(dir=docs) as folder:
            temporary = Path(folder) / personal.name
            temporary.write_bytes(text.encode("utf-8"))
            temporary.replace(personal)
        tasks = checklist(text)
        print("Saved docs/my-progress.md")

    selected = [task for task in tasks if task.stage <= PATHS.index(path)]
    completed = sum(task.done for task in selected)
    print(f"{path.upper()} path · {completed}/{len(selected)} complete")
    if show_all:
        for task in selected:
            label = task.title.removeprefix(f"{task.key} · ")
            print(f"[{'x' if task.done else ' '}] {task.key} — {label}")
    upcoming = next((task for task in selected if not task.done), None)
    if upcoming is None:
        print("Path complete! Revisit one exercise tomorrow.")
        return
    print(f"Next: {upcoming.title}\n  {upcoming.link}")
    if upcoming.link.startswith("exercises/"):
        print(f"  make exercise ID={upcoming.key}")
    print(f"  lpq progress --path {path} --done {upcoming.key}")
