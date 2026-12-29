"""Regression tests for character-set escape sequences in issue #269."""

import pytest

import tabulate as t


@pytest.mark.parametrize("charset", ["\x1b(B", "\x1b)B"])
def test_strip_ansi_character_set_sequence(charset):
    text = "\x1b[32mtesting" + charset + "\x1b[m"
    assert t._strip_ansi(text) == "testing"


@pytest.mark.parametrize("tablefmt", ["grid", "fancy_grid", "plain"])
def test_blessed_text_layout_without_wide_chars(monkeypatch, tablefmt):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)

    colored = "\x1b[32mtesting\x1b(B\x1b[m"
    table = [[colored, 1], ["short", 2]]
    plain_table = [["testing", 1], ["short", 2]]

    result = t.tabulate(table, tablefmt=tablefmt)
    expected = t.tabulate(plain_table, tablefmt=tablefmt)

    cleaned = result.replace("\x1b[32m", "").replace("\x1b(B", "").replace("\x1b[m", "")

    assert cleaned == expected


@pytest.mark.parametrize("charset", [b"\x1b(B", b"\x1b)B"])
def test_strip_ansi_character_set_sequence_bytes(charset):
    text = b"\x1b[32mtesting" + charset + b"\x1b[m"
    assert t._strip_ansi(text) == b"testing"


@pytest.mark.parametrize("text", ["testing", "123", "1.25"])
def test_character_set_bytes_layout(monkeypatch, text):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)

    value = b"\x1b(B" + text.encode("ascii")
    result = t.tabulate([[value]], tablefmt="grid", floatfmt=".1f")
    expected = t.tabulate([[text]], tablefmt="grid", floatfmt=".1f")

    assert result.replace("\x1b(B", "") == expected


@pytest.mark.parametrize("charset", ["\x1b(B", "\x1b)B"])
def test_character_set_sequences_preserve_hyperlink_text(charset):
    hyperlink = "\x1b]8;;https://example.com\x1b\\link\x1b]8;;\x1b\\"
    text = charset + hyperlink + charset

    assert t._strip_ansi(text) == "link"


@pytest.mark.parametrize(
    "sequence",
    [
        "\x1b(A",
        "\x1b(0",
        "\x1b)J",
        "\x1b*B",
        "\x1b+B",
        "\x1b-A",
        "\x1b.A",
        "\x1b/A",
        "\x1b(%5",
        "\x1b$(B",
        "\x1b$B",
        "\x1b%G",
        "\x1b#8",
        "\x1b F",
        "\x0e",
        "\x0f",
    ],
)
@pytest.mark.parametrize("as_bytes", [False, True])
def test_extended_control_sequences(sequence, as_bytes):
    for prefix, suffix in [("", "testing"), ("test", "ing"), ("testing", "")]:
        value = prefix + sequence + suffix
        expected = prefix + suffix
        if as_bytes:
            value = value.encode("ascii")
            expected = expected.encode("ascii")
        assert t._strip_ansi(value) == expected


@pytest.mark.parametrize("tablefmt", ["grid", "fancy_grid", "plain"])
@pytest.mark.parametrize("as_bytes", [False, True])
def test_blessed_shift_reset_layout(monkeypatch, tablefmt, as_bytes):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)
    colored = "\x1b[32mtesting\x1b[m\x0f"
    short = "short"
    if as_bytes:
        colored = colored.encode("ascii")
        short = short.encode("ascii")
    result = t.tabulate([[colored], [short]], tablefmt=tablefmt)
    expected = t.tabulate([["testing"], ["short"]], tablefmt=tablefmt)
    assert t._strip_ansi(result) == expected


@pytest.mark.parametrize("width, wrapped", [(3, "abc\ndef\nghi"), (5, "abcde\nfghi")])
def test_blessed_shift_reset_wrapping(monkeypatch, width, wrapped):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)
    value = "\x1b[32mabcdefghi\x1b[m\x0f"
    result = t.tabulate([[value]], tablefmt="grid", maxcolwidths=width)
    expected = t.tabulate([[wrapped]], tablefmt="grid")
    assert t._strip_ansi(result) == expected


@pytest.mark.parametrize("text", ["literal (B)", "literal $B", "a\tb\nc", "\x1b(", "\x1b$("])
def test_control_matching_preserves_other_text(text):
    assert t._strip_ansi(text) == text


@pytest.mark.parametrize("reset", ["\x1b(B\x1b[m", "\x1b[m\x0f"])
@pytest.mark.parametrize("number", ["123", "-1.25"])
@pytest.mark.parametrize("as_bytes", [False, True])
def test_blessed_numbers_keep_format_when_column_width_is_set(
    monkeypatch, reset, number, as_bytes
):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)
    colored = "\x1b[32m" + number + reset
    value = colored.encode("ascii") if as_bytes else colored
    options = {"tablefmt": "grid", "floatfmt": ".1f", "intfmt": "04d"}
    expected = t.tabulate([[value]], **options)

    assert t.tabulate([[value]], maxcolwidths=2, **options) == expected


@pytest.mark.parametrize("text, expected_text", [("123", "12\n3"), ("False", "Fa\nls\ne")])
def test_blessed_values_wrap_as_text_when_numparse_is_disabled(monkeypatch, text, expected_text):
    monkeypatch.setattr(t, "WIDE_CHARS_MODE", False)
    value = "\x1b[32m" + text + "\x1b[m\x0f"
    result = t.tabulate([[value]], tablefmt="grid", maxcolwidths=2, disable_numparse=True)
    expected = t.tabulate([[expected_text]], tablefmt="grid", disable_numparse=True)

    assert t._strip_ansi(result) == expected
