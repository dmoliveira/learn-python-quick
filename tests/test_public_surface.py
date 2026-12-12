from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from learn_python_quick.cli import course_entries, main
from learn_python_quick.performance import fibonacci, zscore_with_numpy, zscore_with_python


def test_course_index_covers_all_lessons_and_exercises() -> None:
    root = Path(__file__).resolve().parents[1]
    directories = {path for _, path, _ in course_entries()}
    assert directories == {
        path.parent.relative_to(root).as_posix()
        for pattern in ("chapters/*/README.md", "exercises/*/*/README.md")
        for path in root.glob(pattern)
    }


def test_search_combines_skills_and_level(capsys: pytest.CaptureFixture[str]) -> None:
    main(["find", "cafe-sales"])
    assert "easy/01_sales_summary" in capsys.readouterr().out
    main(["find", "Pandas", "missing", "--level", "medium"])
    output = capsys.readouterr().out
    assert "make exercise ID=medium/09_missing_values" in output
    assert "03_customer_features" not in output
    assert "chapters/" not in output
    with pytest.raises(SystemExit) as error:
        main(["find", "no-such-topic"])
    assert error.value.code == 1
    assert "lpq find" in capsys.readouterr().err


def test_roadmap_starts_with_orientation_and_links_progress(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["roadmap"])
    output = capsys.readouterr().out
    assert "Start: Chapter 00" in output
    assert "docs/learning-paths.md#my-progress" in output


def test_zscore_implementations_match_and_handle_constant_values() -> None:
    values = [1.0, 2.0, 3.0, 4.0]
    assert zscore_with_python(values) == pytest.approx(zscore_with_numpy(values))
    assert zscore_with_python([2.0, 2.0]) == [0.0, 0.0]
    assert np.array_equal(zscore_with_numpy([2.0, 2.0]), np.zeros(2))
    assert zscore_with_python([]) == []
    assert zscore_with_numpy([]).size == 0
    matrix = np.arange(6.0).reshape(2, 3)
    matrix.flags.writeable = False
    np.testing.assert_allclose(zscore_with_numpy(matrix), (matrix - 2.5) / matrix.std())


def test_fibonacci_validates_and_uses_its_cache() -> None:
    fibonacci.cache_clear()
    assert fibonacci(20) == 6765
    first = fibonacci.cache_info()
    assert fibonacci(20) == 6765
    assert fibonacci.cache_info().hits > first.hits
    with pytest.raises(ValueError, match="non-negative"):
        fibonacci(-1)
