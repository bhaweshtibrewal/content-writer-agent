"""Hard inputs that once gave a false "all good"."""
import contextlib
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "content-writer-agent" / "scripts"))
import quote_check as qc  # noqa: E402

SOURCE = "The survey found that most teams track time\nweekly, not daily. We don’t bill by the hour. Teams’ plans differ.\n"


def run(draft, *args, sources=None):
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "src").mkdir()
        for name, body in (sources if sources is not None else {"s.txt": SOURCE}).items():
            (t / "src" / name).write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
        (t / "d.md").write_bytes(draft if isinstance(draft, bytes) else draft.encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = qc.main([str(t / "d.md"), "--sources", str(t / "src"), *args])
        return code, out.getvalue()


def test_invented_quote_over_two_lines_is_missing():
    code, text = run('The report says "most teams never\ntrack any time" and more.')
    assert code == 1 and 'MISSING "most teams never track any time"' in text, text


def test_true_quote_over_two_lines_is_found():
    for draft in ('It says "most teams\ntrack time weekly, not daily".', "It says “track time weekly”.",
                  "> most teams track\n> time weekly, not daily", "> “most teams track time”\n> Jane Roe"):
        code, text = run(draft)
        assert code == 0 and "ok " in text, (draft, text)


def test_other_quote_marks_are_checked():
    for bad in ("‘an invented quote here’", "„an invented quote here“", "‚an invented quote here‘", "«an invented quote here»",
                "»an invented quote here«", "‹an invented quote here›", "'an invented quote here'", "”an invented quote here”",
                "“an invented quote here\""):
        code, text = run(f"She said {bad} today.")
        assert code == 1 and 'MISSING "an invented quote here"' in text, (bad, text)


def test_apostrophes_do_not_end_or_start_a_quote():
    assert run("They said ‘We don’t bill by the hour’ today.")[0] == 0
    code, text = run("They said ‘most teams’ time is invented’ today.")
    assert code == 1 and "time is invented" in text, text
    assert run("It's the teams' own plan and the owner's choice.")[0] == 0


def test_block_quote_is_one_quote():
    code, text = run("> most teams track time\n> hours daily")
    assert code == 1 and "hours daily" in text, text


def test_unclosed_mark_is_named():
    code, text = run("He said “most teams invented this.\n\nNext paragraph.")
    assert code == 1 and "UNCLOSED" in text, text


def test_a_lost_mark_does_not_hide_the_next_quote():
    code, text = run('A 5" screen. He said "most teams invented this" too.')
    assert code == 1 and 'MISSING "most teams invented this"' in text, text


def test_html_source_is_read_as_a_reader_sees_it():
    page = "<p>It&rsquo;s R&amp;D <b>time</b>, not a rule.</p>"
    code, text = run("He said \"It's R&D time, not a rule.\"", "--normalise", sources={"p.html": page})
    assert code == 0, text


def test_part_of_a_word_is_not_a_match():
    assert run('It says "eams track time".')[0] == 1


def test_utf16_source_and_marked_draft():
    code, text = run(b"\xef\xbb\xbf> most teams track time", sources={"s.txt": SOURCE.encode("utf-16")})
    assert code == 0 and "ok " in text, text


def test_nothing_checked_is_exit_2():
    for draft, sources in (("", {"s.txt": SOURCE}), ('"most teams track time"', {}), ("No quotes.", {"s.pdf": b"%PDF"}),
                           ("No quotes.", {"s.txt": ""})):
        code, text = run(draft, sources=sources)
        assert code == 2 and "nothing was checked" in text, (draft, sources, text)


def test_skipped_files_and_short_spans_are_named():
    code, text = run('We call it "time boxing".', sources={"s.txt": SOURCE, "report.pdf": b"%PDF"})
    assert code == 0 and "report.pdf" in text and "1 quoted span(s) under 3 words not checked" in text, text


# Found by an independent review on 2026-12-31.
def test_the_draft_is_never_its_own_source():
    import number_check as nc
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        body = 'He said "this is a made up quote" about 4,711 orders.\n'
        (t / "draft.md").write_text(body)
        (t / "copy.txt").write_text(body.replace("\n", "\r\n"))
        (t / "s.txt").write_text("nothing here")
        for main in (qc.main, nc.main):
            for draft in (t / "draft.md", t / "." / "draft.md"):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = main([str(draft), "--sources", str(t)])
                said = out.getvalue()
                assert code == 1 and said.count("left out, it is the draft itself") == 2 and ("MISSING" in said or "NOT FOUND" in said), said


def test_a_page_full_of_open_brackets_is_quick():
    import time
    import number_check as nc
    start = time.monotonic()
    for bad in ("<", "<a ", "<!--", "]("):
        run('He said "most teams track time".', sources={"p.html": bad * 50_000, "s.txt": SOURCE})
        nc.clean(bad * 50_000)
    assert time.monotonic() - start < 10
    assert run('He said "a b c d e".', sources={"p.html": '<p class="x">a b <b>c</b> d<br/>e</p>'})[0] == 0


def test_text_of_a_file_does_not_steer_the_screen():
    said = run('He said "one\x1b[2J two‮ three".')[1]
    assert "MISSING" in said and "\x1b" not in said and "‮" not in said, repr(said)
