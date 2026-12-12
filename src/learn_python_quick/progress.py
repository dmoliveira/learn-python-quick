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
    start = text.find("## My progress")
    end = text.find("## Retention plan", start)
    if start < 0 or end < 0:
        raise ValueError("The checklist needs the 'My progress' and 'Retention plan' headings.")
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


def plan(path: str, sessions: int, *, exercises_only: bool = False) -> None:
    """Print a Markdown plan in checklist order, with no empty sessions or edits."""
    if sessions < 1:
        raise ValueError("--sessions must be at least 1.")
    _, text = read_progress()
    stage = PATHS.index(path)
    remaining = [
        task
        for task in checklist(text)
        if not task.done
        and task.stage <= stage
        and (not exercises_only or task.link.startswith("exercises/"))
    ]
    print(f"# {path.upper()} study plan")
    if not remaining:
        what = "exercises" if exercises_only else "tasks"
        print(f"\nNo unfinished {what}. Try a solved exercise again next week.")
        return

    sessions = min(sessions, len(remaining))
    size, extra = divmod(len(remaining), sessions)
    start = 0
    for index in range(sessions):
        end = start + size + int(index < extra)
        group = remaining[start:end]
        print(f"\n## Session {index + 1} of {sessions}\n")
        for task in group:
            print(f"- [ ] [{task.title}]({task.link})")
            if task.link.startswith("exercises/"):
                print(f"  - Check: `make exercise ID={task.key}`")
        ids = " ".join(task.key for task in group)
        print(f"\nWhen finished: `uv run lpq progress --path {path} --done {ids}`")
        start = end


def _checked_tasks(plan_file: Path, selected: list[Task]) -> list[str]:
    """Match checked links to known tasks. Never run commands written in a plan."""
    by_link = {task.link: task.key for task in selected}
    checked = []
    for number, line in enumerate(plan_file.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.lstrip().startswith(("- [x]", "- [X]")):
            continue
        match = TASK.match(line.lstrip())
        if not match or match[3] not in by_link:
            raise ValueError(f"{plan_file}:{number}: unknown checked task for this path.")
        checked.append(by_link[match[3]])
    if not checked:
        raise ValueError("No checked tasks. Mark a task with [x] in the saved plan first.")
    return checked


def progress(
    path: str,
    show_all: bool,
    done: list[str] | None,
    undo: list[str] | None,
    next_count: int = 1,
    *,
    from_plan: Path | None = None,
) -> None:
    """Keep personal edits in a sibling file so relative links continue to work."""
    if next_count < 1:
        raise ValueError("--next must be at least 1.")
    personal, text = read_progress()
    tasks = checklist(text)
    stage = PATHS.index(path)
    selected = [task for task in tasks if task.stage <= stage]
    if from_plan is not None:
        done = _checked_tasks(from_plan, selected)
    changes = set(done or undo or [])
    unknown = changes.difference(task.key for task in selected)
    if unknown:
        raise ValueError(
            f"Unknown ID for {path}: {', '.join(sorted(unknown))}. "
            f"Run 'lpq progress --path {path} --list'."
        )
    edits = [task for task in selected if task.key in changes and task.done != bool(done)]
    if edits:
        characters = list(text)
        for task in edits:
            characters[task.position] = "x" if done else " "
        text = "".join(characters)
        with TemporaryDirectory(dir=personal.parent) as folder:
            temporary = Path(folder) / personal.name
            temporary.write_bytes(text.encode("utf-8"))
            temporary.replace(personal)
        selected = [task for task in checklist(text) if task.stage <= stage]
        print("Saved docs/my-progress.md")
    elif changes:
        print("Progress already up to date.")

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
