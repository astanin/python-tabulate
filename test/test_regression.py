"""Regression tests."""

import pytest

from tabulate import SEPARATING_LINE, DataRow, Line, TableFormat, tabulate

from common import assert_equal, skip


def test_ansi_color_in_table_cells():
    "Regression: ANSI color in table cells (issue #5)."
    colortable = [("test", "\x1b[31mtest\x1b[0m", "\x1b[32mtest\x1b[0m")]
    colorlessheaders = ("test", "test", "test")
    formatted = tabulate(colortable, colorlessheaders, "pipe")
    expected = "\n".join(
        [
            "| test   | test   | test   |",
            "|:-------|:-------|:-------|",
            "| test   | \x1b[31mtest\x1b[0m   | \x1b[32mtest\x1b[0m   |",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_alignment_of_colored_cells():
    "Regression: Align ANSI-colored values as if they were colorless."
    colortable = [
        ("test", 42, "\x1b[31m42\x1b[0m"),
        ("test", 101, "\x1b[32m101\x1b[0m"),
    ]
    colorheaders = ("test", "\x1b[34mtest\x1b[0m", "test")
    formatted = tabulate(colortable, colorheaders, "grid")
    expected = "\n".join(
        [
            "+--------+--------+--------+",
            "| test   |   \x1b[34mtest\x1b[0m |   test |",
            "+========+========+========+",
            "| test   |     42 |     \x1b[31m42\x1b[0m |",
            "+--------+--------+--------+",
            "| test   |    101 |    \x1b[32m101\x1b[0m |",
            "+--------+--------+--------+",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_alignment_of_link_cells():
    "Regression: Align links as if they were colorless."
    linktable = [
        ("test", 42, "\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\"),
        ("test", 101, "\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\"),
    ]
    linkheaders = ("test", "\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\", "test")
    formatted = tabulate(linktable, linkheaders, "grid")
    expected = "\n".join(
        [
            "+--------+--------+--------+",
            "| test   |   \x1b]8;;target\x1b\\test\x1b]8;;\x1b\\ | test   |",
            "+========+========+========+",
            "| test   |     42 | \x1b]8;;target\x1b\\test\x1b]8;;\x1b\\   |",
            "+--------+--------+--------+",
            "| test   |    101 | \x1b]8;;target\x1b\\test\x1b]8;;\x1b\\   |",
            "+--------+--------+--------+",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_alignment_of_link_text_cells():
    "Regression: Align links as if they were colorless."
    linktable = [
        ("test", 42, "1\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\2"),
        ("test", 101, "3\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\4"),
    ]
    linkheaders = ("test", "5\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\6", "test")
    formatted = tabulate(linktable, linkheaders, "grid")
    expected = "\n".join(
        [
            "+--------+----------+--------+",
            "| test   |   5\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\6 | test   |",
            "+========+==========+========+",
            "| test   |       42 | 1\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\2 |",
            "+--------+----------+--------+",
            "| test   |      101 | 3\x1b]8;;target\x1b\\test\x1b]8;;\x1b\\4 |",
            "+--------+----------+--------+",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_iter_of_iters_with_headers():
    "Regression: Generator of generators with a gen. of headers (issue #9)."

    def mk_iter_of_iters():
        def mk_iter():
            yield from range(3)

        for _ in range(3):
            yield mk_iter()

    def mk_headers():
        yield from ["a", "b", "c"]

    formatted = tabulate(mk_iter_of_iters(), headers=mk_headers())
    expected = "\n".join(
        [
            "  a    b    c",
            "---  ---  ---",
            "  0    1    2",
            "  0    1    2",
            "  0    1    2",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_datetime_values():
    "Regression: datetime, date, and time values in cells (issue #10)."
    import datetime

    dt = datetime.datetime(1991, 2, 19, 17, 35, 26)
    d = datetime.date(1991, 2, 19)
    t = datetime.time(17, 35, 26)
    formatted = tabulate([[dt, d, t]])
    expected = "\n".join(
        [
            "-------------------  ----------  --------",
            "1991-02-19 17:35:26  1991-02-19  17:35:26",
            "-------------------  ----------  --------",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_simple_separated_format():
    "Regression: simple_separated_format() accepts any separator (issue #12)"
    from tabulate import simple_separated_format

    fmt = simple_separated_format("!")
    expected = "spam!eggs"
    formatted = tabulate([["spam", "eggs"]], tablefmt=fmt)
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_simple_separated_format_with_headers():
    "Regression: simple_separated_format() on tables with headers (issue #15)"
    from tabulate import simple_separated_format

    expected = "  a|  b\n  1|  2"
    formatted = tabulate([[1, 2]], headers=["a", "b"], tablefmt=simple_separated_format("|"))
    assert_equal(expected, formatted)


def test_column_type_of_bytestring_columns():
    "Regression: column type for columns of bytestrings (issue #16)"
    from tabulate import _column_type

    result = _column_type([b"foo", b"bar"])
    expected = bytes
    assert_equal(expected, result)


def test_numeric_column_headers():
    "Regression: numbers as column headers (issue #22)"
    result = tabulate([[1], [2]], [42])
    expected = "  42\n----\n   1\n   2"
    assert_equal(expected, result)

    lod = [dict.fromkeys(range(5), i) for i in range(5)]
    result = tabulate(lod, "keys")
    expected = "\n".join(
        [
            "  0    1    2    3    4",
            "---  ---  ---  ---  ---",
            "  0    0    0    0    0",
            "  1    1    1    1    1",
            "  2    2    2    2    2",
            "  3    3    3    3    3",
            "  4    4    4    4    4",
        ]
    )
    assert_equal(expected, result)


def test_88_256_ANSI_color_codes():
    "Regression: color codes for terminals with 88/256 colors (issue #26)"
    colortable = [("\x1b[48;5;196mred\x1b[49m", "\x1b[38;5;196mred\x1b[39m")]
    colorlessheaders = ("background", "foreground")
    formatted = tabulate(colortable, colorlessheaders, "pipe")
    expected = "\n".join(
        [
            "| background   | foreground   |",
            "|:-------------|:-------------|",
            "| \x1b[48;5;196mred\x1b[49m          | \x1b[38;5;196mred\x1b[39m          |",
        ]
    )
    print(f"expected: {expected!r}\n\ngot:      {formatted!r}\n")
    assert_equal(expected, formatted)


def test_column_with_mixed_value_types():
    "Regression: mixed value types in the same column (issue #31)"
    expected = "\n".join(["-----", "", "a", "я", "0", "False", "-----"])
    data = [[None], ["a"], ["\u044f"], [0], [False]]
    table = tabulate(data)
    assert_equal(table, expected)


def test_latex_escape_special_chars():
    "Regression: escape special characters in LaTeX output (issue #32)"
    expected = "\n".join(
        [
            r"\begin{tabular}{l}",
            r"\hline",
            r" foo\^{}bar                                                      \\",
            r"\hline",
            r" \&\%\^{}\_\$\#\{\}\ensuremath{<}\ensuremath{>}\textasciitilde{} \\",
            r"\hline",
            r"\end{tabular}",
        ]
    )
    result = tabulate([["&%^_$#{}<>~"]], ["foo^bar"], tablefmt="latex")
    assert_equal(expected, result)


def test_isconvertible_on_set_values():
    "Regression: don't fail with TypeError on set values (issue #35)"
    expected = "\n".join(["a    b", "---  -----", "Foo  set()"])
    result = tabulate([["Foo", set()]], headers=["a", "b"])
    assert_equal(expected, result)


def test_ansi_color_for_decimal_numbers():
    "Regression: ANSI colors for decimal numbers (issue #36)"
    table = [["Magenta", "\033[95m" + "1.1" + "\033[0m"]]
    expected = "\n".join(["-------  ---", "Magenta  \x1b[95m1.1\x1b[0m", "-------  ---"])
    result = tabulate(table)
    assert_equal(expected, result)


def test_alignment_of_decimal_numbers_with_ansi_color():
    "Regression: alignment for decimal numbers with ANSI color (issue #42)"
    v1 = "\033[95m" + "12.34" + "\033[0m"
    v2 = "\033[95m" + "1.23456" + "\033[0m"
    table = [[v1], [v2]]
    expected = "\n".join(["\x1b[95m12.34\x1b[0m", " \x1b[95m1.23456\x1b[0m"])
    result = tabulate(table, tablefmt="plain")
    assert_equal(expected, result)


def test_alignment_of_decimal_numbers_with_commas():
    "Regression: alignment for decimal numbers with comma separators"
    table = [["c1r1", "14502.05"], ["c1r2", 105]]
    result = tabulate(table, tablefmt="grid", floatfmt=",.2f")
    expected = "\n".join(
        [
            "+------+-----------+",
            "| c1r1 | 14,502.05 |",
            "+------+-----------+",
            "| c1r2 |    105.00 |",
            "+------+-----------+",
        ]
    )
    assert_equal(expected, result)


def test_long_integers():
    "Regression: long integers should be printed as integers (issue #48)"
    table = [[18446744073709551614]]
    result = tabulate(table, tablefmt="plain")
    expected = "18446744073709551614"
    assert_equal(expected, result)


def test_colorclass_colors():
    "Regression: ANSI colors in a unicode/str subclass (issue #49)"
    try:
        import colorclass

        s = colorclass.Color("{magenta}3.14{/magenta}")
        result = tabulate([[s]], tablefmt="plain")
        expected = "\x1b[35m3.14\x1b[39m"
        assert_equal(expected, result)
    except ImportError:

        class textclass(str):
            pass

        s = textclass("\x1b[35m3.14\x1b[39m")
        result = tabulate([[s]], tablefmt="plain")
        expected = "\x1b[35m3.14\x1b[39m"
        assert_equal(expected, result)


def test_mix_normal_and_wide_characters():
    "Regression: wide characters in a grid format (issue #51)"
    try:
        import wcwidth  # noqa: F401

        ru_text = "\u043f\u0440\u0438\u0432\u0435\u0442"
        cn_text = "\u4f60\u597d"
        result = tabulate([[ru_text], [cn_text]], tablefmt="grid")
        expected = "\n".join(
            [
                "+--------+",
                "| \u043f\u0440\u0438\u0432\u0435\u0442 |",
                "+--------+",
                "| \u4f60\u597d   |",
                "+--------+",
            ]
        )
        assert_equal(expected, result)
    except ImportError:
        skip("test_mix_normal_and_wide_characters is skipped (requires wcwidth lib)")


def test_multiline_with_wide_characters():
    "Regression: multiline tables with varying number of wide characters (github issue #28)"
    try:
        import wcwidth  # noqa: F401

        table = [["가나\n가ab", "가나", "가나"]]
        result = tabulate(table, tablefmt="fancy_grid")
        expected = "\n".join(
            [
                "╒══════╤══════╤══════╕",
                "│ 가나 │ 가나 │ 가나 │",
                "│ 가ab │      │      │",
                "╘══════╧══════╧══════╛",
            ]
        )
        assert_equal(expected, result)
    except ImportError:
        skip("test_multiline_with_wide_characters is skipped (requires wcwidth lib)")


def test_align_long_integers():
    "Regression: long integers should be aligned as integers (issue #61)"
    table = [[1], [234]]
    result = tabulate(table, tablefmt="plain")
    expected = "\n".join(["  1", "234"])
    assert_equal(expected, result)


def test_numpy_array_as_headers():
    "Regression: NumPy array used as headers (issue #62)"
    try:
        import numpy as np

        headers = np.array(["foo", "bar"])
        result = tabulate([], headers, tablefmt="plain")
        expected = "foo    bar"
        assert_equal(expected, result)
    except ImportError:
        raise skip("") from None


def test_boolean_columns():
    "Regression: recognize boolean columns (issue #64)"
    xortable = [[False, True], [True, False]]
    expected = "\n".join(["False  True", "True   False"])
    result = tabulate(xortable, tablefmt="plain")
    assert_equal(expected, result)


def test_numpy_boolean_columns():
    "Regression: NumPy boolean cells render as True/False, not as floats."
    try:
        import numpy as np
    except ImportError:
        raise skip("test_numpy_boolean_columns is skipped") from None

    data = np.array([[True, False], [False, True]])
    expected = "True   False\nFalse  True"
    result = tabulate(data, tablefmt="plain", floatfmt=".2f")
    assert_equal(expected, result)


def test_pandas_boolean_columns():
    "Regression: boolean DataFrame columns render as True/False, not as 1/0."
    try:
        import pandas as pd
    except ImportError:
        raise skip("test_pandas_boolean_columns is skipped") from None

    data = pd.DataFrame({"ok": [True, False]})
    expected = "ok\nTrue\nFalse"
    result = tabulate(data, headers="keys", tablefmt="plain", showindex="never")
    assert_equal(expected, result)


def test_ansi_color_bold_and_fgcolor():
    "Regression: set ANSI color and bold face together (issue #65)"
    table = [["1", "2", "3"], ["4", "\x1b[1;31m5\x1b[1;m", "6"], ["7", "8", "9"]]
    result = tabulate(table, tablefmt="grid")
    expected = "\n".join(
        [
            "+---+---+---+",
            "| 1 | 2 | 3 |",
            "+---+---+---+",
            "| 4 | \x1b[1;31m5\x1b[1;m | 6 |",
            "+---+---+---+",
            "| 7 | 8 | 9 |",
            "+---+---+---+",
        ]
    )
    assert_equal(expected, result)


def test_empty_table_with_keys_as_header():
    "Regression: headers='keys' on an empty table (issue #81)"
    result = tabulate([], headers="keys")
    expected = ""
    assert_equal(expected, result)


def test_escape_empty_cell_in_first_column_in_rst():
    "Regression: escape empty cells of the first column in RST format (issue #82)"
    table = [["foo", 1], ["", 2], ["bar", 3]]
    headers = ["", "val"]
    expected = "\n".join(
        [
            "====  =====",
            "..      val",
            "====  =====",
            "foo       1",
            "..        2",
            "bar       3",
            "====  =====",
        ]
    )
    result = tabulate(table, headers, tablefmt="rst")
    assert_equal(expected, result)


def test_ragged_rows():
    "Regression: allow rows with different number of columns (issue #85)"
    table = [[1, 2, 3], [1, 2], [1, 2, 3, 4]]
    expected = "\n".join(["-  -  -  -", "1  2  3", "1  2", "1  2  3  4", "-  -  -  -"])
    result = tabulate(table)
    assert_equal(expected, result)


def test_empty_pipe_table_with_columns():
    "Regression: allow empty pipe tables with columns, like empty dataframes (github issue #15)"
    table = []
    headers = ["Col1", "Col2"]
    expected = "\n".join(["| Col1   | Col2   |", "|--------|--------|"])
    result = tabulate(table, headers, tablefmt="pipe")
    assert_equal(expected, result)


def test_custom_tablefmt():
    "Regression: allow custom TableFormat that specifies with_header_hide (github issue #20)"
    tablefmt = TableFormat(
        lineabove=Line("", "-", "  ", ""),
        linebelowheader=Line("", "-", "  ", ""),
        linebetweenrows=None,
        linebelow=Line("", "-", "  ", ""),
        headerrow=DataRow("", "  ", ""),
        datarow=DataRow("", "  ", ""),
        padding=0,
        with_header_hide=["lineabove", "linebelow"],
    )
    rows = [["foo", "bar"], ["baz", "qux"]]
    expected = "\n".join(["A    B", "---  ---", "foo  bar", "baz  qux"])
    result = tabulate(rows, headers=["A", "B"], tablefmt=tablefmt)
    assert_equal(expected, result)


def test_string_with_comma_between_digits_without_floatfmt_grouping_option():
    "Regression: accept commas in numbers-as-text when grouping is not defined (github issue #110)"
    table = [["126,000"]]
    expected = "126,000"
    result = tabulate(table, tablefmt="plain")
    assert_equal(expected, result)  # no exception


def test_iterable_row_index():
    "Regression: accept 'infinite' row indices (github issue #175)"
    table = [["a"], ["b"], ["c"]]

    def count(start, step=1):
        n = start
        while True:
            yield n
            n += step
            if n >= 10:  # safety valve
                raise IndexError("consuming too many values from the count iterator")

    expected = "1  a\n2  b\n3  c"
    result = tabulate(table, showindex=count(1), tablefmt="plain")
    assert_equal(expected, result)


def test_numpy_array_as_showindex():
    "Regression: numpy array as showindex must not raise ValueError on == comparison"
    try:
        import numpy as np
    except ImportError:
        raise skip("") from None

    table = [["a"], ["b"], ["c"]]
    # np.array([...]) == "default" returns an element-wise boolean array whose
    # truth value is ambiguous; the fix short-circuits the comparison when
    # showindex is not a string.
    expected = "10  a\n20  b\n30  c"
    result = tabulate(table, showindex=np.array([10, 20, 30]), tablefmt="plain")
    assert_equal(expected, result)


def test_preserve_line_breaks_with_maxcolwidths():
    "Regression: preserve line breaks when using maxcolwidths (github issue #190)"
    table = [["123456789 bbb\nccc"]]
    expected = "\n".join(
        [
            "+-----------+",
            "| 123456789 |",
            "| bbb       |",
            "| ccc       |",
            "+-----------+",
        ]
    )
    result = tabulate(table, tablefmt="grid", maxcolwidths=10)
    assert_equal(expected, result)


def test_maxcolwidths_accepts_list_or_tuple():
    "Regression: maxcolwidths can accept a list or a tuple (github issue #214)"
    table = [["lorem ipsum dolor sit amet"] * 3]
    expected = "\n".join(
        [
            "+-------------+----------+----------------------------+",
            "| lorem ipsum | lorem    | lorem ipsum dolor sit amet |",
            "| dolor sit   | ipsum    |                            |",
            "| amet        | dolor    |                            |",
            "|             | sit amet |                            |",
            "+-------------+----------+----------------------------+",
        ]
    )
    # test with maxcolwidths as a list
    result = tabulate(table, tablefmt="grid", maxcolwidths=[12, 8])
    assert_equal(expected, result)
    # test with maxcolwidths as a tuple
    result = tabulate(table, tablefmt="grid", maxcolwidths=(12, 8))
    assert_equal(expected, result)


def test_exception_on_empty_data_with_maxcolwidths():
    "Regression: exception on empty data when using maxcolwidths (github issue #180)"
    result = tabulate([], maxcolwidths=5)
    assert_equal(result, "")


def test_numpy_int64_as_integer():
    "Regression: format numpy.int64 as integer (github issue #18)"
    try:
        import numpy as np

        headers = ["int", "float"]
        table = [[np.int64(1), 3.14159]]
        result = tabulate(table, headers, tablefmt="pipe", floatfmt=".2f")
        expected = "\n".join(
            [
                "|   int |   float |",
                "|------:|--------:|",
                "|     1 |    3.14 |",
            ]
        )
        assert_equal(expected, result)
    except ImportError:
        raise skip("") from None


def test_empty_table_with_colalign():
    "Regression: empty table with colalign kwarg"
    table = tabulate([], ["a", "b", "c"], colalign=("center", "left", "left", "center"))
    expected = "\n".join(
        [
            "a    b    c",
            "---  ---  ---",
        ]
    )
    assert_equal(expected, table)


def test_empty_table_with_maxheadercolwidths():
    "Regression: empty table with maxheadercolwidths kwarg (issue #365)"
    result = tabulate([], headers=["one", "two", "three"], maxheadercolwidths=5)
    expected = "\n".join(
        [
            "one    two    three",
            "-----  -----  -------",
        ]
    )
    assert_equal(expected, result)


def test_mixed_bool_strings_and_numeric_strings():
    "Regression: column with bool-like strings and numeric strings should not crash (issue #209)"
    result = tabulate([["False"], ["1."]])
    expected = "\n".join(["-----", "False", "    1", "-----"])
    assert_equal(expected, result)


def test_asciidoc_without_trailing_whitespace():
    "Regression: asciidoc format output must not generate trailing whitespace (issue #408)"
    result = tabulate([["foo"]], headers=("longheader",), tablefmt="asciidoc")
    expected = '[cols="<14",options="header"]\n|====\n| longheader\n| foo\n|===='
    assert_equal(expected, result)

    result = tabulate([["longtext"]], headers=("bar",), tablefmt="asciidoc")
    expected = '[cols="<10",options="header"]\n|====\n| bar\n| longtext\n|===='
    assert_equal(expected, result)


def test_github_escape_pipe_character():
    "Regression: github format escapes pipe char and aligns columns (issues #241, #244)"
    result = tabulate([["foo|bar"]], headers=("spam|eggs",), tablefmt="github")
    expected = "| spam\\|eggs   |\n|:-------------|\n| foo\\|bar     |"
    assert_equal(expected, result)


def test_crlf_header_matches_lf_header():
    "Regression: CRLF is one line break in multiline headers (issue #488)"
    expected = tabulate([[1]], headers=["A\nB"], tablefmt="grid")
    result = tabulate([[1]], headers=["A\r\nB"], tablefmt="grid")
    assert_equal(expected, result)


def test_wrap_preserves_blank_lines():
    "Regression: wrapping preserves intentional blank lines (issue #440)"
    result = tabulate([["para 1\n\n para 2"]], maxcolwidths=[20], tablefmt="grid")
    expected = "\n".join(
        ["+---------+", "| para 1  |", "|         |", "|  para 2 |", "+---------+"]
    )
    assert_equal(expected, result)


def test_bel_terminated_osc8_has_visible_text_width():
    "Regression: BEL-terminated OSC 8 sequences are invisible (issue #460)"
    from tabulate import _CustomTextWrap, _strip_ansi

    for terminator in ("\x1b\\", "\x07"):
        label = f"\x1b]8;;https://example.com{terminator}docs\x1b]8;;{terminator}"
        assert_equal("docs", _strip_ansi(label))
        assert_equal(b"docs", _strip_ansi(label.encode()))
        assert_equal(4, _CustomTextWrap._len(label))


def test_separating_lines_do_not_consume_row_indices():
    "Regression: separator rows do not consume row indices (issue #464)"
    rows = [["a"], SEPARATING_LINE, ["b"]]
    result = tabulate(rows, showindex=[10, 20], tablefmt="grid")
    expected = "\n".join(
        ["+----+---+", "| 10 | a |", "+----+---+", "+----+---+", "| 20 | b |", "+----+---+"]
    )
    assert_equal(expected, result)

    automatic = tabulate(rows, showindex="always", tablefmt="grid")
    assert "| 0 | a |" in automatic
    assert "| 1 | b |" in automatic
    assert "| 2 |" not in automatic

    legacy = tabulate(rows, showindex=[10, 99, 20], tablefmt="grid")
    assert "| 10 | a |" in legacy
    assert "| 99 | b |" in legacy
    assert "| 20 |" not in legacy

    with pytest.raises(ValueError, match="number of data rows"):
        tabulate(rows, showindex=[10, 20, 30, 40], tablefmt="grid")


def test_separating_lines_preserve_dataframe_index_labels():
    "Regression: separator rows do not shift DataFrame labels (issue #464)"
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame(
        [["a", 1], [SEPARATING_LINE, None], ["b", 2]],
        index=["row-a", "separator", "row-b"],
    )
    result = tabulate(frame, tablefmt="grid")
    expected = "\n".join(
        [
            "+-------+---+---+",
            "| row-a | a | 1 |",
            "+-------+---+---+",
            "+-------+---+---+",
            "| row-b | b | 2 |",
            "+-------+---+---+",
        ]
    )
    assert_equal(expected, result)

    legacy = tabulate(frame, showindex=list(frame.index), tablefmt="grid")
    assert "| row-a" in legacy
    assert "| separator | b | 2 |" in legacy


def test_headersalign_does_not_change_body_alignment():
    "Regression: header alignment does not mutate body alignment (issue #476)"
    result = tabulate(
        [["item", 42]],
        headers=["Label", "Value"],
        tablefmt="html",
        headersalign=("center", "left"),
    )
    expected = "\n".join(
        [
            "<table>",
            "<thead>",
            '<tr><th style="text-align: center;"> Label </th>'
            '<th style="text-align: left;">Value  </th></tr>',
            "</thead>",
            "<tbody>",
            '<tr><td style="text-align: left;">item   </td>'
            '<td style="text-align: right;">     42</td></tr>',
            "</tbody>",
            "</table>",
        ]
    )
    assert_equal(expected, result)

    explicit = tabulate(
        [["item", 42]],
        headers=["Label", "Value"],
        tablefmt="html",
        colalign=("right", "left"),
        headersalign=("center", "center"),
    )
    assert (
        '<tr><td style="text-align: right;">   item</td>'
        '<td style="text-align: left;">42     </td></tr>'
    ) in explicit

    pipe = tabulate(
        [["item", 42]],
        headers=["Label", "Value"],
        tablefmt="pipe",
        headersalign=("center", "left"),
    )
    assert "|:--------|--------:|" in pipe
    assert "| item    |      42 |" in pipe

    latex = tabulate(
        [["item", 42]],
        headers=["Label", "Value"],
        tablefmt="latex",
        headersalign=("center", "left"),
    )
    assert "\\begin{tabular}{lr}" in latex

    mediawiki = tabulate(
        [["item", 42]],
        headers=["Label", "Value"],
        tablefmt="mediawiki",
        headersalign=("center", "left"),
    )
    assert '| item    || style="text-align: right;"|      42' in mediawiki


def test_osc8_redos_payload_completes():
    "Regression: OSC 8 ReDoS payload must complete in linear time (issue #554)"
    import os
    import subprocess
    import sys

    # This payload caused exponential backtracking with the old (\w+=\w+:?)* pattern.
    # At 96 bytes it took >2.5s (extrapolates to hours at larger sizes).
    # With the fix it completes in microseconds.
    payload = "\x1b]8;a=" + "aaaa=" * 24  # 126 bytes — would take hours unpatched

    # In-process call (fast, always works)
    result_inprocess = tabulate([[payload]])
    assert result_inprocess is not None

    # Subprocess call with timeout (deterministic, catches regressions)
    # Set cwd to repo root so `import tabulate` resolves correctly
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    code = f"import tabulate; tabulate.tabulate([[{payload!r}]]); print('OK')"
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=10,
        cwd=repo_root,
    )
    assert result.returncode == 0, f"subprocess failed: {result.stderr}"
    assert "OK" in result.stdout


def test_bel_osc8_redos_payload_completes():
    "Regression: BEL terminators do not cause quadratic regex time (issues #460, #554)"
    import os
    import subprocess
    import sys

    payload = "\x1b]8;;" + "\x07" * 100000
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    code = "import sys, tabulate; tabulate.tabulate([[sys.stdin.read()]]); print('OK')"
    result = subprocess.run(
        [sys.executable, "-c", code],
        input=payload,
        capture_output=True,
        text=True,
        timeout=5,
        cwd=repo_root,
    )
    assert result.returncode == 0, f"subprocess failed: {result.stderr}"
    assert "OK" in result.stdout


def test_osc8_params_with_hyphens_and_empty_values():
    "Regression: OSC 8 params accept hyphens, dots, and empty values (issue #554)"
    from tabulate import _strip_ansi

    # These were rejected by the old \w+=\w+ pattern but are valid in practice
    # (e.g. id=gcc-warning-1 from GCC/Clang/Rich/systemd)
    cases = [
        ("\x1b]8;id=doc-1;https://ex.com\x1b\\link\x1b]8;;\x1b\\", "link"),
        ("\x1b]8;id=;https://ex.com\x1b\\link\x1b]8;;\x1b\\", "link"),
        ("\x1b]8;id=a.b.c;https://ex.com\x1b\\link\x1b]8;;\x1b\\", "link"),
        ("\x1b]8;foo=bar:baz=qux;https://ex.com\x1b\\link\x1b]8;;\x1b\\", "link"),
        ("\x1b]8;;https://ex.com\x1b\\link\x1b]8;;\x1b\\", "link"),
    ]
    for s, expected in cases:
        assert_equal(expected, _strip_ansi(s))


def test_strip_ansi_bytes():
    "Regression: _strip_ansi() works on bytes input (issue #555)"
    from tabulate import _strip_ansi

    assert_equal(b"link", _strip_ansi(b"\x1b]8;;https://ex.com\x1b\\link\x1b]8;;\x1b\\"))
    assert_equal(b"red text", _strip_ansi(b"\x1b[31mred\x1b[0m text"))
    assert_equal(b"hello", _strip_ansi(b"hello"))


def test_strip_ansi_bare_esc_sequences():
    "Regression: _strip_ansi() handles bare ESC sequences like charset selection (issue #269)"
    from tabulate import _strip_ansi, _visible_width

    # blessed module produces sequences like \x1b(B (charset selection)
    assert_equal("testing", _strip_ansi("\x1b[32mtesting\x1b(B\x1b[m"))
    assert_equal(7, _visible_width("\x1b[32mtesting\x1b(B\x1b[m"))
    assert_equal("", _strip_ansi("\x1b(B"))
    assert_equal("", _strip_ansi("\x1b)0"))
    assert_equal("hello", _strip_ansi("\x1b(0hello\x1b(B"))


def test_bare_esc_column_width():
    "Regression: bare ESC sequences do not inflate column width (issue #269)"
    result = tabulate([["\x1b[32mtesting\x1b(B\x1b[m", "normal"]], tablefmt="grid")
    lines = result.split("\n")
    # Column border should be 9 dashes (7 visible chars + 2 padding), not 12
    assert_equal("+---------+--------+", lines[0])


def test_bare_esc_maxcolwidths_wrapping():
    "Regression: bare ESC sequences wrap correctly with maxcolwidths (issue #269)"
    from tabulate import _strip_ansi

    result = tabulate(
        [["\x1b[32mred\x1b(B\x1b[m one two three"]], maxcolwidths=5, tablefmt="plain"
    )
    assert_equal(["red", "one", "two", "three"], _strip_ansi(result).splitlines())


def test_bare_esc_number_detection():
    "Regression: bare ESC sequences in numbers are detected and formatted (issue #269)"
    result = tabulate([["\x1b[32m1234\x1b(B\x1b[m"], ["1234567"]], intfmt=",", tablefmt="plain")
    assert_equal("  \x1b[32m1,234\x1b(B\x1b[m\n1234567", result)


def test_bare_esc_float_format_keeps_color_code():
    "Regression: floatfmt keeps the color code of a number with ESC sequences (issues #269, #598)"
    result = tabulate([["\x1b[32m2\x1b(B\x1b[m"], ["1.5"]], floatfmt=".2f", tablefmt="plain")
    assert_equal("\x1b[32m2.00\x1b(B\x1b[m\n1.50", result)


def test_iterator_rows_with_headers_keys():
    "Regression: iterator rows with headers='keys' (issue #515)"
    result = tabulate([iter([1, 2])], headers="keys", tablefmt="plain")
    expected = "  0    1\n  1    2"
    assert_equal(expected, result)
    result_map = tabulate([map(str, [1, 2])], headers="keys", tablefmt="plain")
    assert_equal(expected, result_map)


def test_separating_line_first_row_with_headers_keys():
    "Regression: SEPARATING_LINE as first row finds first data row for headers (issue #515)"
    from tabulate import SEPARATING_LINE

    result = tabulate([SEPARATING_LINE, [1, 2]], headers="keys", tablefmt="plain")
    expected = "  0    1\n\n  1    2"
    assert_equal(expected, result)
    # Also with iterator as the data row
    result2 = tabulate([SEPARATING_LINE, iter([1, 2])], headers="keys", tablefmt="plain")
    assert_equal(expected, result2)


def test_all_separating_lines_with_headers_keys():
    "Regression: all SEPARATING_LINE rows with headers='keys' (issue #515 edge case)"
    from tabulate import SEPARATING_LINE

    result = tabulate([SEPARATING_LINE, SEPARATING_LINE], headers="keys", tablefmt="plain")
    assert result is not None


def test_tuple_rowalign_and_maxcolwidths():
    "Regression: tuple rowalign/maxcolwidths accepted (issue #434)"
    result = tabulate([[1, 2], [3, 4]], rowalign=("top", "bottom"))
    assert result is not None
    result2 = tabulate([[1, 2], [3, 4]], maxcolwidths=(10, 10))
    assert result2 is not None
    # Lists still work identically
    assert_equal(
        tabulate([[1, 2], [3, 4]], rowalign=["top", "bottom"]),
        tabulate([[1, 2], [3, 4]], rowalign=("top", "bottom")),
    )


def test_generator_rowalign():
    "Regression: generator rowalign accepted (issue #434 hardening)"
    result = tabulate([[1, 2], [3, 4]], rowalign=(x for x in ["top", "bottom"]))
    assert result is not None


def test_multiple_separating_lines_no_dropped_rows():
    "Regression: multiple SEPARATING_LINEs don't drop rows (issue #508)"
    from tabulate import SEPARATING_LINE

    data = [["A"], SEPARATING_LINE, ["B"], SEPARATING_LINE, ["C"], ["D"]]
    result = tabulate(data, tablefmt="grid")
    for val in ["A", "B", "C", "D"]:
        assert val in result, f"{val} dropped from output"


def test_rowalign_with_separating_line():
    "Regression: SEPARATING_LINE doesn't consume rowalign values (issue #508)"
    from tabulate import SEPARATING_LINE

    data = [["A\nB", "x"], SEPARATING_LINE, ["C\nD", "y"]]
    result = tabulate(data, tablefmt="grid", rowalign=["top", "bottom"])
    lines = result.split("\n")
    # 'y' should be bottom-aligned (in the D row, not the C row)
    y_line = next(line for line in lines if "y" in line)
    c_line = next(line for line in lines if "| C" in line)
    # y is in a different line than C (bottom-aligned)
    assert y_line != c_line, "rowalign consumed by SEPARATING_LINE"


def test_trailing_separating_line_with_linebetweenrows():
    "Regression: trailing SEPARATING_LINE with linebetweenrows format (issue #508 edge case)"
    from tabulate import SEPARATING_LINE

    data = [["A"], ["B"], SEPARATING_LINE]
    result = tabulate(data, tablefmt="grid")
    assert "A" in result
    assert "B" in result


def test_short_headers_keep_trailing_columns():
    "Regression: short headers don't drop trailing columns (issue #494)"
    result = tabulate([["a"], ["b", "KEEP"]], headers=["tail"])
    assert "KEEP" in result, "trailing column dropped with short headers"
    # Header should be left-padded to align with the correct column
    grid_result = tabulate([["a"], ["b", "KEEP"]], headers=["tail"], tablefmt="grid")
    assert "|    | tail   |" in grid_result, "header not left-padded correctly"


def test_disable_numparse_with_maxcolwidths():
    "Regression: disable_numparse honored with maxcolwidths (issue #428/#448)"
    result = tabulate(
        [["ports", "str", "comma-separated port list", "80,443"]],
        ["name", "type", "desc", "default"],
        tablefmt="grid",
        disable_numparse=True,
        maxcolwidths=40,
    )
    assert "80,443" in result


def test_maxcolwidths_thousands_separator_default():
    "Regression: '100,120' with maxcolwidths and default numparse (issue #448)"
    result = tabulate([["100,120"]], maxcolwidths=10)
    assert "100,120" in result


def test_maxcolwidths_false_string_not_corrupted():
    "Regression: 'False' not corrupted to 'True' with maxcolwidths (issue #448)"
    result = tabulate([["False"]], disable_numparse=True, maxcolwidths=10)
    assert "False" in result
    assert "True" not in result


def test_maxcolwidths_ansi_colored_number():
    "Regression: ANSI-colored number with maxcolwidths (issue #448)"
    result = tabulate([["\x1b[31m42\x1b[0m"]], maxcolwidths=10)
    assert "42" in result


def test_format_int_preserves_all_ansi_codes():
    "Regression: _format() int branch preserves all preceding ANSI codes"
    from tabulate import _format

    # Multiple ANSI codes before the number - all must be preserved
    val = "\x1b[43m\x1b[30m3\x1b[0m"
    result = _format(val, int, "", ",", "N/A", True)
    assert_equal(val, result)

    # With intfmt applied
    val2 = "\x1b[43m\x1b[30m1234567\x1b[0m"
    result2 = _format(val2, int, "", ",", "N/A", True)
    assert_equal("\x1b[43m\x1b[30m1,234,567\x1b[0m", result2)


def test_format_int_does_not_corrupt_ansi_code_digits():
    "Regression: intfmt does not corrupt digits inside ANSI color codes"
    from tabulate import _format

    # Digits in color codes must not be replaced
    val = "\x1b[31m1\x1b[0m"
    result = _format(val, int, "", "03d", "N/A", True)
    assert_equal("\x1b[31m001\x1b[0m", result)

    val = "\x1b[31m0\x1b[0m"
    result = _format(val, int, "", "+", "N/A", True)
    assert_equal("\x1b[31m+0\x1b[0m", result)


def test_format_int_does_not_corrupt_osc8_urls():
    "Regression: intfmt does not corrupt digits inside OSC 8 hyperlink URLs"
    from tabulate import _format

    val = "\x1b]8;;https://x.test/1234567\x1b\\1234567\x1b]8;;\x1b\\"
    result = _format(val, int, "", ",", "N/A", True)
    assert "https://x.test/1234567" in result
    assert "https://x.test/1,234,567" not in result


def test_format_int_default_output_unchanged():
    "Regression: default intfmt preserves signs and underscores in colored numbers"
    from tabulate import _format

    # With default intfmt="", non-digit characters must be preserved
    val = "\x1b[31m+5\x1b[0m"
    result = _format(val, int, "", "", "N/A", True)
    assert "+5" in result

    val = "\x1b[31m1_000\x1b[0m"
    result = _format(val, int, "", "", "N/A", True)
    assert "1_000" in result


def test_format_int_split_number_unchanged():
    "Regression: number split by ANSI codes is returned unchanged"
    from tabulate import _format

    val = "\x1b[31m12\x1b[32m34\x1b[0m"
    result = _format(val, int, "", ",", "N/A", True)
    assert_equal(val, result)


def test_format_int_no_trailing_code():
    "Regression: intfmt applies to a colored number without a reset code"
    result = tabulate([["\x1b[31m1234567"]], intfmt=",", tablefmt="plain")
    assert_equal("\x1b[31m1,234,567", result)


def test_format_float_does_not_corrupt_ansi_code_digits():
    "Regression: floatfmt does not corrupt digits inside ANSI color codes (issue #598)"
    result = tabulate(
        [["\x1b[31m1.5\x1b[0m"], ["\x1b[31m1\x1b[0m"]], floatfmt=".2f", tablefmt="plain"
    )
    assert "\x1b[31m1.00\x1b[0m" in result
    assert "\x1b[31.00m" not in result


def test_format_float_does_not_corrupt_osc8_urls():
    "Regression: floatfmt does not corrupt digits inside OSC 8 URLs (issue #598)"
    result = tabulate(
        [["\x1b]8;;https://x.test/1.5\x1b\\1.5\x1b]8;;\x1b\\"]], floatfmt=".2f", tablefmt="plain"
    )
    assert "https://x.test/1.5" in result
    assert "https://x.test/1.50" not in result


def test_format_float_colored_number_in_float_column():
    "Regression: floatfmt applies to colored numbers without corrupting codes (issue #598)"
    result = tabulate([["\x1b[32m2\x1b[0m"], ["1.5"]], floatfmt=".2f", tablefmt="plain")
    assert_equal("\x1b[32m2.00\x1b[0m\n1.50", result)


def test_pandas_na_with_maxcolwidths():
    "Regression: pandas NA with maxcolwidths (issue #429)"
    pd = pytest.importorskip("pandas")
    df = pd.DataFrame({"id": ["a"], "x": [pd.NA]})
    result = tabulate(df, maxcolwidths=10, tablefmt="grid")
    assert "<NA>" in result


def test_pandas_na_pyarrow_with_maxcolwidths():
    "Regression: pandas NA with pyarrow-backed dtype and maxcolwidths (issue #429)"
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    df = pd.DataFrame({"id": ["a"], "x": [pd.NA]}).astype(
        {"id": "string", "x": "float32[pyarrow]"}
    )
    result = tabulate(df, maxcolwidths=10)
    assert result is not None


def test_overflow_error_with_huge_int():
    "Regression: OverflowError with very large integers (issue #565)"
    from fractions import Fraction

    result = tabulate([[1.5], [10**400]])
    assert "1.5" in result
    # Fraction and int subclass variants
    result2 = tabulate([[1.5], [Fraction(10**400, 1)]])
    assert "1.5" in result2

    class MyInt(int):
        pass

    result3 = tabulate([[1.5], [MyInt(10**400)]])
    assert "1.5" in result3


def test_bytes_cell_next_to_ansi_string():
    "Regression: bytes cell next to ANSI string (issue #571)"
    result = tabulate([[b"1.2", "\x1b[31mx\x1b[0m"], [b"2.3", "y"]])
    assert "1.2" in result
    assert "2.3" in result


def test_bytes_with_intfmt():
    "Regression: bytes cells with intfmt (issue #566)"
    result = tabulate([[b"123"]], intfmt=",")
    assert "123" in result

    # All lines must have consistent width (issue #244)
    lines = result.split("\n")
    widths = {len(line) for line in lines}
    assert len(widths) == 1, f"misaligned columns: widths={widths}"


def test_latex_escape_alignment():
    "Regression: latex escaped cells align columns (issue #244)"
    result = tabulate(
        {"col1": ["first", "a_long_second_row", "third_row"], "col2": [1, 2, 3]},
        tablefmt="latex",
    )
    data_lines = [line for line in result.split("\n") if "&" in line]
    widths = {len(line) for line in data_lines}
    assert len(widths) == 1, f"misaligned latex columns: widths={widths}"
