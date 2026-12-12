"""Read and update the course's Markdown checklist without running learner code."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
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


@dataclass(frozen=True)
class ExerciseGuide:
    duration: str
    max_minutes: int
    reading: list[Task]


def exercise_guide(root: Path, link: str, tasks: dict[str, Task]) -> ExerciseGuide:
    """Read the published time range and prerequisite links for one exercise."""
    if not re.fullmatch(r"exercises/(easy|medium|hard)/[\w-]+/README\.md", link):
        raise ValueError(f"Unknown exercise link: {link}")
    guide = (root / link).read_text(encoding="utf-8")
    intro, _, references = guide.partition("**Read first:**")
    duration = re.search(r"(\d+)[\u2013-](\d+) min", intro)
    reading = re.findall(r"\(\.\./\.\./\.\./(chapters/[^)]+)\)", references.split("\n\n", 1)[0])
    if not duration or not reading or any(item not in tasks for item in reading):
        raise ValueError(f"Check the time and required reading in {link}.")
    return ExerciseGuide(duration[0], int(duration[2]), [tasks[item] for item in reading])


def plan(
    path: str,
    sessions: int,
    *,
    exercises_only: bool = False,
    links: set[str] | None = None,
    with_reading: bool = False,
) -> None:
    """Print a Markdown plan in checklist order, with no empty sessions or edits."""
    if sessions < 1:
        raise ValueError("--sessions must be at least 1.")
    personal, text = read_progress()
    stage = PATHS.index(path)
    tasks = [task for task in checklist(text) if task.stage <= stage]
    eligible = [
        task
        for task in tasks
        if (not exercises_only or task.link.startswith("exercises/"))
        and (links is None or task.link in links)
    ]
    if links is not None and not eligible:
        raise ValueError("No matching tasks for these filters. Try 'lpq find' or a wider path.")
    remaining = [task for task in eligible if not task.done]
    guides: dict[str, ExerciseGuide] = {}
    if with_reading:
        by_link = {task.link: task for task in tasks}
        ordered: dict[str, Task] = {}
        for task in remaining:
            if task.link.startswith("exercises/"):
                guide = exercise_guide(personal.parent.parent, task.link, by_link)
                guides[task.link] = guide
                for chapter in guide.reading:
                    if not chapter.done:
                        ordered[chapter.link] = chapter
            ordered[task.link] = task
        remaining = list(ordered.values())
    print(f"# {path.upper()} study plan")
    if not remaining:
        what = "exercises" if exercises_only else "tasks"
        scope = " matching this topic" if links is not None else ""
        print(f"\nNo unfinished {what}{scope}. Try a solved exercise again next week.")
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
                if task.link in guides:
                    print(f"  - Practice time: {guides[task.link].duration}")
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
    dry_run: bool = False,
) -> None:
    """Keep personal edits in a sibling file so relative links continue to work."""
    if next_count < 1:
        raise ValueError("--next must be at least 1.")
    if dry_run and not (from_plan or done or undo):
        raise ValueError("--dry-run needs --done, --undo or --from-plan.")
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
        if dry_run:
            action = "complete" if done else "reopen"
            print(f"Preview only — would {action}: {', '.join(task.key for task in edits)}")
        else:
            characters = list(text)
            for task in edits:
                characters[task.position] = "x" if done else " "
            with TemporaryDirectory(dir=personal.parent) as folder:
                temporary = Path(folder) / personal.name
                temporary.write_bytes("".join(characters).encode("utf-8"))
                temporary.replace(personal)
            print("Saved docs/my-progress.md")
        selected = [
            replace(task, done=bool(done)) if task.key in changes else task for task in selected
        ]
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
