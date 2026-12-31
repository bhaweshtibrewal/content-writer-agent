"""Plain-assert tests for quote_check.py with invented sources."""
import contextlib
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "content-writer-agent" / "scripts"))
import quote_check as qc  # noqa: E402

SOURCE = "The survey found that most teams track time weekly, not daily.\nIt’s a habit, not a rule."


def test_exact_quote_found_and_altered_quote_missing():
    draft = 'The report says "most teams track time weekly, not daily" and also "most teams track hours daily".'
    res = dict(qc.check(draft, {"s.txt": SOURCE}))
    assert res["most teams track time weekly, not daily"] == "s.txt"
    assert res["most teams track hours daily"] is None


def test_curly_vs_straight_needs_normalise():
    draft = "“It's a habit, not a rule.”"
    assert qc.check(draft, {"s.txt": SOURCE})[0][1] is None
    assert qc.check(draft, {"s.txt": SOURCE}, norm=True)[0][1] == "s.txt"


def test_short_terms_and_block_quotes():
    draft = 'We call this "time boxing".\n\n> most teams track time weekly'
    qs = qc.quotations(draft)
    assert qs == ["most teams track time weekly"], qs


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "sources").mkdir()
        (t / "sources" / "survey.txt").write_text(SOURCE, encoding="utf-8")
        (t / "good.md").write_text('"most teams track time weekly"', encoding="utf-8")
        (t / "bad.md").write_text('"most teams never track time"', encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            assert qc.main([str(t / "good.md"), "--sources", str(t / "sources")]) == 0
            assert qc.main([str(t / "bad.md"), "--sources", str(t / "sources")]) == 1


def test_a_book_length_draft_is_quick():
    import time
    para = 'He said "most teams track time weekly, not daily" and the teams\' plan isn\'t \'a quick fix today\' at all. '
    for draft in (para * 7000, "'tis the plan " * 40000):
        start = time.time()
        qc.check(draft, {"s.txt": SOURCE})
        assert time.time() - start < 10, len(draft)


def _in_empty_dir(body):
    import os
    import tempfile
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            assert not os.path.exists(".crew")
            body(tmp)
        finally:
            os.chdir(old)


def test_scripts_run_with_no_crew_folder():
    import os
    import subprocess
    import sys as _sys
    scripts = sorted((pathlib.Path(__file__).resolve().parents[1] / "skills").glob("*/scripts/*.py"))
    assert scripts
    def body(tmp):
        for s in scripts:
            r = subprocess.run([_sys.executable, "-I", str(s), "--help"], capture_output=True, text=True, cwd=tmp,
                               timeout=60)
            assert r.returncode == 0, (s.name, r.stderr)
        assert not os.path.exists(".crew")
    _in_empty_dir(body)
