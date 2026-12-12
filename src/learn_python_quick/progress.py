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


def read_progress() -> tuple[Path, str]:
    """Read the learner's copy or fall back to the course template without writing."""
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
        raise ValueError("Run this command from your Learn Python Quick checkout.")
    personal = docs / "my-progress.md"
    source = personal if personal.exists() else docs / "learning-paths.md"
    return personal, source.read_bytes().decode("utf-8")


def progress(
    path: str,
    show_all: bool,
    done: list[str] | None,
    undo: list[str] | None,
    next_count: int = 1,
) -> None:
    """Keep personal edits in a sibling file so relative links continue to work."""
    if next_count < 1:
        raise ValueError("--next must be at least 1.")
    personal, text = read_progress()
    tasks = checklist(text)
    stage = PATHS.index(path)
    changes = set(done or undo or [])
    unknown = changes.difference(task.key for task in tasks if task.stage <= stage)
    if unknown:
        raise ValueError(
            f"Unknown ID for {path}: {', '.join(sorted(unknown))}. "
            f"Run 'lpq progress --path {path} --list'."
        )
    if changes:
        characters = list(text)
        for task in tasks:
            if task.key in changes:
                characters[task.position] = "x" if done else " "
        text = "".join(characters)
        with TemporaryDirectory(dir=personal.parent) as folder:
            temporary = Path(folder) / personal.name
            temporary.write_bytes(text.encode("utf-8"))
            temporary.replace(personal)
        tasks = checklist(text)
        print("Saved docs/my-progress.md")

    selected = [task for task in tasks if task.stage <= stage]
    completed = sum(task.done for task in selected)
    print(f"{path.upper()} path · {completed}/{len(selected)} complete")
    if show_all:
        for task in selected:
            label = task.title.removeprefix(f"{task.key} · ")
            print(f"[{'x' if task.done else ' '}] {task.key} — {label}")
    upcoming = [task for task in selected if not task.done][:next_count]
    if not upcoming:
        print("Path complete! Revisit one exercise tomorrow.")
        return
    for index, task in enumerate(upcoming, 1):
        label = "Next" if index == 1 else f"Then {index}"
        print(f"{label}: {task.title}\n  {task.link}")
        if task.link.startswith("exercises/"):
            print(f"  make exercise ID={task.key}")
        print(f"  lpq progress --path {path} --done {task.key}")
