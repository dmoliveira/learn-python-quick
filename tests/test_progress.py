from pathlib import Path

import pytest

from learn_python_quick.cli import main


@pytest.fixture
def docs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    source = Path(__file__).resolve().parents[1] / "docs/learning-paths.md"
    folder = tmp_path / "docs"
    folder.mkdir()
    (folder / source.name).write_bytes(source.read_bytes())
    monkeypatch.chdir(folder)
    return folder


def test_follow_a_path_and_reopen_a_chapter(docs: Path, capsys: pytest.CaptureFixture[str]) -> None:
    template = docs / "learning-paths.md"
    before = template.read_bytes()
    personal = docs / "my-progress.md"
    main(["progress", "--list"])
    assert "0/26 complete" in capsys.readouterr().out
    assert not personal.exists()
    main(["progress", "--path", "python", "--done", "00", "01", "02", "03", "04"])
    output = capsys.readouterr().out
    assert "5/9 complete" in output
    assert "make exercise ID=easy/01_sales_summary" in output
    assert template.read_bytes() == before
    personal.write_text(personal.read_text() + "\nMy own notes.\n")
    main(["progress", "--path", "data", "--undo", "03"])
    output = capsys.readouterr().out
    assert "4/17 complete" in output
    assert "Next: 03" in output
    assert personal.read_text().endswith("My own notes.\n")


def test_invalid_batch_keeps_progress_intact(docs: Path) -> None:
    main(["progress", "--done", "metrics"])
    personal = docs / "my-progress.md"
    before = personal.read_bytes()
    with pytest.raises(SystemExit) as error:
        main(["progress", "--done", "00", "not-a-task"])
    assert error.value.code == 1
    assert personal.read_bytes() == before


def test_plan_skips_completed_tasks_and_respects_path(
    docs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["progress", "--path", "python", "--next", "2", "--done", "00", "02"])
    output = capsys.readouterr().out
    assert "chapters/01_" in output
    assert "chapters/03_" in output
    assert "chapters/02_" not in output
    assert "chapters/04_" not in output
    personal = docs / "my-progress.md"
    before = personal.read_bytes()
    with pytest.raises(SystemExit):
        main(["progress", "--path", "python", "--done", "01", "metrics"])
    assert personal.read_bytes() == before


def test_remaining_search_reads_manual_checks_without_writing(
    docs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["find", "--remaining", "--level", "easy"])
    assert "easy/01_sales_summary" in capsys.readouterr().out
    personal = docs / "my-progress.md"
    assert not personal.exists()
    template = (docs / "learning-paths.md").read_text()
    personal.write_text(template.replace("[ ] [Easy · Summarize", "[X] [Easy · Summarize"))
    main(["find", "--remaining", "--level", "easy"])
    output = capsys.readouterr().out
    assert "easy/01_sales_summary" not in output
    assert "easy/02_incident_log" in output


def test_study_sessions_are_balanced_and_can_be_completed_in_order(
    docs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["plan", "--path", "python", "--sessions", "4"])
    output = capsys.readouterr().out
    assert not (docs / "my-progress.md").exists()
    groups = output.split("## Session ")[1:]
    assert [group.count("- [ ]") for group in groups] == [3, 2, 2, 2]
    for group in groups:
        command = group.split("`uv run lpq ")[1].split("`")[0]
        main(command.split())
    assert "9/9 complete" in capsys.readouterr().out
    main(["plan", "--path", "data", "--exercises-only", "--sessions", "100"])
    output = capsys.readouterr().out
    assert output.count("## Session") == 4
    assert output.count("make exercise ID=medium/") == 4
    assert "chapters/" not in output
    main(["plan", "--path", "python"])
    assert "No unfinished tasks" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["plan", "--sessions", "0"])


def test_saved_plan_adds_checks_without_reopening_other_work(
    docs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["plan", "--path", "data", "--sessions", "3"])
    plan = docs.parent / "study.md"
    text = capsys.readouterr().out.replace("[ ] [00", "[X] [00").replace("[ ] [Read", "[x] [Read")
    plan.write_text(text, encoding="utf-8")
    main(["progress", "--done", "01"])
    args = ["progress", "--path", "data", "--from-plan", str(plan)]
    main(args)
    assert "3/17 complete" in capsys.readouterr().out
    main(args)
    assert "already up to date" in capsys.readouterr().out
    assert plan.read_text(encoding="utf-8") == text


def test_invalid_checked_link_rejects_the_whole_plan(docs: Path) -> None:
    main(["progress", "--done", "01"])
    personal = docs / "my-progress.md"
    before = personal.read_bytes()
    plan = docs.parent / "study.md"
    plan.write_text(
        "- [x] [Start](chapters/00_start_here/README.md)\n- [x] [Guide](docs/metrics.md)"
    )
    with pytest.raises(SystemExit):
        main(["progress", "--path", "python", "--from-plan", str(plan)])
    assert personal.read_bytes() == before


def test_topic_sessions_preview_import_and_undo_without_writing(
    docs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["plan", "--path", "data", "--topic", "pandas", "missing"]
    main(args)
    text = capsys.readouterr().out
    assert text.count("## Session") == 2
    assert text.index("05_numpy_and_pandas") < text.index("09_missing_values")
    plan = docs.parent / "study.md"
    plan.write_text(text.replace("[ ]", "[x]"))
    progress = ["progress", "--path", "data", "--from-plan", str(plan)]
    main([*progress, "--dry-run"])
    preview = capsys.readouterr().out
    assert "would complete: 05, medium/09_missing_values" in preview
    assert "2/17 complete" in preview
    personal = docs / "my-progress.md"
    assert not personal.exists()
    main(progress)
    before = personal.read_bytes()
    main([*args, "--exercises-only"])
    assert "No unfinished exercises matching this topic" in capsys.readouterr().out
    main(["progress", "--path", "data", "--undo", "05", "--dry-run"])
    assert "1/17 complete" in capsys.readouterr().out
    assert personal.read_bytes() == before
    with pytest.raises(SystemExit):
        main(["plan", "--path", "python", "--topic", "pandas"])
    assert "No matching tasks" in capsys.readouterr().err


@pytest.fixture
def guides(docs: Path) -> Path:
    root = Path(__file__).resolve().parents[1]
    for guide in root.glob("exercises/*/*/README.md"):
        target = docs.parent / guide.relative_to(root)
        target.parent.mkdir(parents=True)
        target.write_bytes(guide.read_bytes())
    return docs


def test_reading_plan_includes_only_needed_chapters_once(
    guides: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["plan", "--path", "data", "--exercises-only", "--with-reading", "--topic", "pandas"]
    main(args)
    output = capsys.readouterr().out
    assert output.count("05_numpy_and_pandas") == 1
    assert output.index("05_numpy_and_pandas") < output.index("09_missing_values")
    assert "Practice time: 40\u201355 min" in output
    assert "00_start_here" not in output
    assert not (guides / "my-progress.md").exists()
    main(["progress", "--done", "05"])
    capsys.readouterr()
    main(args)
    output = capsys.readouterr().out
    assert "05_numpy_and_pandas" not in output
    saved = guides.parent / "plan.md"
    saved.write_text(output.replace("[ ]", "[x]"), encoding="utf-8")
    main(["progress", "--path", "data", "--from-plan", str(saved)])
    capsys.readouterr()
    main(args)
    assert "No unfinished exercises" in capsys.readouterr().out


def test_practice_uses_reading_and_time_from_all_guides(
    guides: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = guides
    main(["practice"])
    output = capsys.readouterr().out
    assert output.count("Read first:") == 12
    assert "Read first: 01 · Python fundamentals; 02 · Data structures" in output
    assert not (docs / "my-progress.md").exists()
    main(["progress", "--done", "04", "05", "easy/01_sales_summary"])
    capsys.readouterr()
    personal = docs / "my-progress.md"
    before = personal.read_bytes()
    main(["practice", "--minutes", "35"])
    output = capsys.readouterr().out
    assert output.index("02_incident_log") < output.index("07_job_batches")
    assert "01_sales_summary" not in output
    assert "08_training_config" not in output
    main(["practice", "pandas", "--ready", "--level", "medium", "--minutes", "55"])
    output = capsys.readouterr().out
    assert "make exercise ID=medium/09_missing_values" in output
    assert "03_customer_features" not in output
    main(["practice", "--ready", "--level", "hard"])
    assert "No unfinished exercises fit" in capsys.readouterr().out
    assert personal.read_bytes() == before
