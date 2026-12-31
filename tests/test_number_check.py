"""Plain-assert tests for number_check.py with invented sources."""
import contextlib
import io
import pathlib
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "content-writer-agent" / "scripts"))
import number_check as nc  # noqa: E402

SOURCE = """In 2024 the shop had 120 orders a week. In 2026 it had 150 orders a week.
Returns: 11,962 parcels, 7.5% of all orders.
Turnover was EUR 1.234.567,50 on 3 May 2026.
The office has 35 chairs.
"name","visits, total"
"Company A, Ltd","1,234.50"
"""


def run(draft, source=SOURCE, name="s.txt"):
    """(exit code, printed text) of one real run."""
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "sources").mkdir()
        if source is not None:
            (t / "sources" / name).write_text(source, encoding="utf-8")
        (t / "d.md").write_text(draft, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = nc.main([str(t / "d.md"), "--sources", str(t / "sources")])
        return code, out.getvalue()


def status(draft, figure, **kw):
    lines = [ln for ln in run(draft, **kw)[1].splitlines() if f"  {figure}  (line" in ln]
    assert lines, (figure, run(draft, **kw)[1])
    return lines[0][:10].strip()


def test_a_wrong_percentage_is_named_with_the_right_one():
    code, out = run("Orders went from 120 to 150 a week, a 20% rise.")
    assert code == 1 and "NOT FOUND   20%" in out and "change from 120 to 150 = +25.0%" in out, out


def test_a_right_percentage_is_worked_out():
    code, out = run("Orders went from 120 to 150 a week, a 25% rise.")
    assert code == 0 and "WORKED OUT  25%" in out, out


def test_what_is_left_is_not_the_drop():
    source = "Returns: 66 parcels in October, 38 parcels in November."
    code, out = run("Returns fell from 66 parcels to 38, a drop of 58%.", source=source)
    assert code == 1 and "NOT FOUND   58%" in out and "= -42.4%" in out, out
    code, out = run("Of the 66 parcels in returns 38 were bags, which is 58%.", source=source)
    assert code == 0 and "WORKED OUT  58%" in out and "= -42.4%" in out, out


def test_a_sum_on_a_figure_nobody_can_trace_is_not_worked_out():
    assert status("Orders went from 100 to 150 a week, a 50% rise.", "50%") == "NOT FOUND"


def test_a_figure_from_another_context_is_a_look_and_never_ok():
    code, out = run("Of the owners, 35% said yes.")
    assert "LOOK" in out and "The office has 35 chairs." in out, out


def test_rounding_shows_the_exact_figure():
    code, out = run("About 12,000 parcels came back.")
    assert code == 0 and "the source says 11,962" in out, out
    assert status("About 13,000 parcels came back.", "13,000") == "NOT FOUND"


def test_number_formats_and_dates():
    assert status("Turnover was 1,234,567.50 euros.", "1,234,567.50") == "OK"
    assert status("Turnover was 1.23 million euros.", "1.23 million") == "ROUNDED"
    assert status("Orders: 7,5 % came back.", "7,5 %") == "OK"
    assert status("Turnover on May 3, 2026 was high.", "May 3, 2026") == "OK"
    assert status("Turnover on 2026-05-04 was high.", "2026-05-04") == "NOT FOUND"
    assert status("Company visits: 1,234.50 a day.", "1,234.50") == "OK"


def test_units_and_times_are_read():
    assert status("The page got 10x faster and loads in 80ms.", "10x") == "NOT FOUND"
    assert status("It loads in 80ms.", "80ms") == "NOT FOUND"


def test_small_and_worded_numbers_are_listed_and_not_called_ok():
    out = run("Orders: 150 a week. It took 3 steps and two weeks.")[1]
    assert "count them yourself: 3 (line 1)" in out and "Amounts in words, not looked up: two weeks" in out, out


def test_code_links_and_list_numbers_are_not_figures():
    code, out = run("1. Orders: 150 a week, see [the page](https://example.com/99).\n\n```\nport 8080\n```\n")
    assert code == 0 and "99" not in out and "8080" not in out and "1 figure(s)" in out, out


def test_empty_one_row_and_no_source():
    assert run("")[0] == 2 and run("No figure here.")[0] == 2
    assert run("150 orders", source="orders\n150\n")[0] == 0
    code, out = run("Orders: 150 a week.", source="no figure at all")
    assert code == 1 and "holds a figure" in out, out
    code, out = run("Orders: 150 a week.", source="x", name="report.pdf")
    assert code == 1 and "report.pdf" in out, out


def test_a_book_length_draft_is_quick():
    start = time.time()
    run("Orders went from 120 to 150 a week, a 20% rise on 3 May 2026. " * 60 + "\n\n" + "Of 400 teams 35% said yes. " * 9000)
    assert time.time() - start < 20
