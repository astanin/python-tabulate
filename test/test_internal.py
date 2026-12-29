"""Tests of the internal tabulate functions."""

import pytest

import tabulate as T

from common import assert_equal, cols_to_pipe_str, raises, rows_to_pipe_table_str, skip


def test_multiline_width():
    "Internal: _multiline_width()"
    multiline_string = "\n".join(["foo", "barbaz", "spam"])
    assert_equal(T._multiline_width(multiline_string), 6)
    oneline_string = "12345"
    assert_equal(T._multiline_width(oneline_string), len(oneline_string))


def test_align_column_decimal():
    "Internal: _align_column(..., 'decimal')"
    column = ["12.345", "-1234.5", "1.23", "1234.5", "1e+234", "1.0e234"]
    result = T._align_column(column, "decimal")
    expected = [
        "   12.345  ",
        "-1234.5    ",
        "    1.23   ",
        " 1234.5    ",
        "    1e+234 ",
        "    1.0e234",
    ]
    assert_equal(expected, result)


def test_align_column_decimal_with_thousand_separators():
    "Internal: _align_column(..., 'decimal')"
    column = ["12.345", "-1234.5", "1.23", "1,234.5", "1e+234", "1.0e234"]
    output = T._align_column(column, "decimal")
    expected = [
        "   12.345  ",
        "-1234.5    ",
        "    1.23   ",
        "1,234.5    ",
        "    1e+234 ",
        "    1.0e234",
    ]
    assert_equal(expected, output)


def test_align_column_decimal_with_incorrect_thousand_separators():
    "Internal: _align_column(..., 'decimal')"
    column = ["12.345", "-1234.5", "1.23", "12,34.5", "1e+234", "1.0e234"]
    output = T._align_column(column, "decimal")
    expected = [
        "     12.345  ",
        "  -1234.5    ",
        "      1.23   ",
        "12,34.5      ",
        "      1e+234 ",
        "      1.0e234",
    ]
    assert_equal(expected, output)


def test_align_column_none():
    "Internal: _align_column(..., None)"
    column = ["123.4", "56.7890"]
    output = T._align_column(column, None)
    expected = ["123.4", "56.7890"]
    assert_equal(expected, output)


def test_align_column_multiline():
    "Internal: _align_column(..., is_multiline=True)"
    column = ["1", "123", "12345\n6"]
    output = T._align_column(column, "center", is_multiline=True)
    expected = ["  1  ", " 123 ", "12345" + "\n" + "  6  "]
    assert_equal(expected, output)


def test_align_cell_veritically_one_line_only():
    "Internal: Aligning a single height cell is same regardless of alignment value"
    lines = ["one line"]
    column_width = 8

    top = T._align_cell_veritically(lines, 1, column_width, "top")
    center = T._align_cell_veritically(lines, 1, column_width, "center")
    bottom = T._align_cell_veritically(lines, 1, column_width, "bottom")
    none = T._align_cell_veritically(lines, 1, column_width, None)

    expected = ["one line"]
    assert top == center == bottom == none == expected


def test_align_cell_veritically_top_single_text_multiple_pad():
    "Internal: Align single cell text to top"
    result = T._align_cell_veritically(["one line"], 3, 8, "top")

    expected = ["one line", "        ", "        "]

    assert_equal(expected, result)


def test_align_cell_veritically_center_single_text_multiple_pad():
    "Internal: Align single cell text to center"
    result = T._align_cell_veritically(["one line"], 3, 8, "center")

    expected = ["        ", "one line", "        "]

    assert_equal(expected, result)


def test_align_cell_veritically_bottom_single_text_multiple_pad():
    "Internal: Align single cell text to bottom"
    result = T._align_cell_veritically(["one line"], 3, 8, "bottom")

    expected = ["        ", "        ", "one line"]

    assert_equal(expected, result)


def test_align_cell_veritically_top_multi_text_multiple_pad():
    "Internal: Align multiline celltext text to top"
    text = ["just", "one ", "cell"]
    result = T._align_cell_veritically(text, 6, 4, "top")

    expected = ["just", "one ", "cell", "    ", "    ", "    "]

    assert_equal(expected, result)


def test_align_cell_veritically_center_multi_text_multiple_pad():
    "Internal: Align multiline celltext text to center"
    text = ["just", "one ", "cell"]
    result = T._align_cell_veritically(text, 6, 4, "center")

    # Even number of rows, can't perfectly center, but we pad less
    # at top when required to do make a judgement
    expected = ["    ", "just", "one ", "cell", "    ", "    "]

    assert_equal(expected, result)


def test_align_cell_veritically_bottom_multi_text_multiple_pad():
    "Internal: Align multiline celltext text to bottom"
    text = ["just", "one ", "cell"]
    result = T._align_cell_veritically(text, 6, 4, "bottom")

    expected = ["    ", "    ", "    ", "just", "one ", "cell"]

    assert_equal(expected, result)


def test_wrap_text_to_colwidths():
    "Internal: Test _wrap_text_to_colwidths to show it will wrap text based on colwidths"
    rows = [
        ["mini", "medium", "decently long", "wrap will be ignored"],
        [
            "small",
            "JustOneWordThatIsWayTooLong",
            "this is unreasonably long for a single cell length",
            "also ignored here",
        ],
    ]
    widths = [10, 10, 20, None]
    expected = [
        ["mini", "medium", "decently long", "wrap will be ignored"],
        [
            "small",
            "JustOneWor\ndThatIsWay\nTooLong",
            "this is unreasonably\nlong for a single\ncell length",
            "also ignored here",
        ],
    ]
    result = T._wrap_text_to_colwidths(rows, widths)

    assert_equal(expected, result)


def test_wrap_text_wide_chars():
    "Internal: Wrap wide characters based on column width"
    try:
        import wcwidth  # noqa: F401
    except ImportError:
        skip("test_wrap_text_wide_chars is skipped")

    rows = [["청자청자청자청자청자", "약간 감싸면 더 잘 보일 수있는 다소 긴 설명입니다"]]
    widths = [5, 20]
    expected = [
        [
            "청자\n청자\n청자\n청자\n청자",
            "약간 감싸면 더 잘\n보일 수있는 다소 긴\n설명입니다",
        ]
    ]
    result = T._wrap_text_to_colwidths(rows, widths)

    assert_equal(expected, result)


def test_wrap_text_to_numbers():
    """Internal: Test _wrap_text_to_colwidths force ignores numbers by
    default so as not to break alignment behaviors"""
    rows = [
        ["first number", 123.456789, "123.456789"],
        ["second number", "987654.123", "987654.123"],
    ]
    widths = [6, 6, 6]
    expected = [
        ["first\nnumber", 123.456789, "123.45\n6789"],
        ["second\nnumber", "987654.123", "987654\n.123"],
    ]

    result = T._wrap_text_to_colwidths(rows, widths, numparses=[True, True, False])
    assert_equal(expected, result)


def test_wrap_text_to_colwidths_single_ansi_colors_full_cell():
    """Internal: autowrapped text can retain a single ANSI colors
    when it is at the beginning and end of full cell"""
    data = [
        [
            (
                "\033[31mThis is a rather long description that might"
                " look better if it is wrapped a bit\033[0m"
            )
        ]
    ]
    result = T._wrap_text_to_colwidths(data, [30])

    expected = [
        [
            "\n".join(
                [
                    "\033[31mThis is a rather long\033[0m",
                    "\033[31mdescription that might look\033[0m",
                    "\033[31mbetter if it is wrapped a bit\033[0m",
                ]
            )
        ]
    ]
    assert_equal(expected, result)


def test_wrap_text_to_colwidths_colors_wide_char():
    """Internal: autowrapped text can retain a ANSI colors with wide chars"""
    try:
        import wcwidth  # noqa: F401
    except ImportError:
        skip("test_wrap_text_to_colwidths_colors_wide_char is skipped")

    data = [
        [
            (
                "\033[31m약간 감싸면 더 잘 보일 수있는 다소 긴"
                " 설명입니다 설명입니다 설명입니다 설명입니다 설명\033[0m"
            )
        ]
    ]
    result = T._wrap_text_to_colwidths(data, [30])

    expected = [
        [
            "\n".join(
                [
                    "\033[31m약간 감싸면 더 잘 보일 수있는\033[0m",
                    "\033[31m다소 긴 설명입니다 설명입니다\033[0m",
                    "\033[31m설명입니다 설명입니다 설명\033[0m",
                ]
            )
        ]
    ]
    assert_equal(expected, result)


def test_wrap_text_to_colwidths_multi_ansi_colors_full_cell():
    """Internal: autowrapped text can retain multiple ANSI colors
    when they are at the beginning and end of full cell
    (e.g. text and background colors)"""
    data = [
        [
            (
                "\033[31m\033[43mThis is a rather long description that"
                " might look better if it is wrapped a bit\033[0m"
            )
        ]
    ]
    result = T._wrap_text_to_colwidths(data, [30])

    expected = [
        [
            "\n".join(
                [
                    "\033[31m\033[43mThis is a rather long\033[0m",
                    "\033[31m\033[43mdescription that might look\033[0m",
                    "\033[31m\033[43mbetter if it is wrapped a bit\033[0m",
                ]
            )
        ]
    ]
    assert_equal(expected, result)


def test_wrap_text_to_colwidths_multi_ansi_colors_in_subset():
    """Internal: autowrapped text can retain multiple ANSI colors
    when they are around subsets of the cell"""
    data = [
        [
            (
                "This is a rather \033[31mlong description\033[0m that"
                " might look better \033[93mif it is wrapped\033[0m a bit"
            )
        ]
    ]
    result = T._wrap_text_to_colwidths(data, [30])

    expected = [
        [
            "\n".join(
                [
                    "This is a rather \033[31mlong\033[0m",
                    "\033[31mdescription\033[0m that might look",
                    "better \033[93mif it is wrapped\033[0m a bit",
                ]
            )
        ]
    ]
    assert_equal(expected, result)


def test__remove_separating_lines():
    with_rows = [
        [0, "a"],
        [1, "b"],
        T.SEPARATING_LINE,
        [2, "c"],
        T.SEPARATING_LINE,
        [3, "c"],
        T.SEPARATING_LINE,
    ]
    result, sep_lines = T._remove_separating_lines(with_rows)
    expected = rows_to_pipe_table_str([[0, "a"], [1, "b"], [2, "c"], [3, "c"]])

    assert_equal(expected, rows_to_pipe_table_str(result))
    assert_equal("2|4|6", cols_to_pipe_str(sep_lines))


def test_is_multiline_bytes():
    "Internal: _is_multiline() bytes branch detects newlines in bytestrings"
    assert T._is_multiline(b"foo\nbar") is True
    assert T._is_multiline(b"foo\rbar") is True
    assert T._is_multiline(b"foo\r\nbar") is True
    assert T._is_multiline(b"foobar") is False


def test_pipe_segment_with_colons_center():
    "Internal: _pipe_segment_with_colons() center branch returns ':' + dashes + ':'"
    assert T._pipe_segment_with_colons("center", 6) == ":----:"
    assert T._pipe_segment_with_colons("center", 4) == ":--:"
    assert T._pipe_segment_with_colons("center", 3) == ":-:"


def test_grid_segment_with_colons_else():
    "Internal: _grid_segment_with_colons() else branch returns '=' * width for non-standard alignment"
    assert T._grid_segment_with_colons(6, "decimal") == "======"
    assert T._grid_segment_with_colons(5, "") == "====="
    assert T._grid_segment_with_colons(4, "decimal") == "===="


def test__reinsert_separating_lines():
    with_rows = [
        [0, "a"],
        [1, "b"],
        T.SEPARATING_LINE,
        [2, "c"],
        T.SEPARATING_LINE,
        [3, "c"],
        T.SEPARATING_LINE,
    ]
    sans_rows, sep_lines = T._remove_separating_lines(with_rows)
    T._reinsert_separating_lines(sans_rows, sep_lines)
    expected = rows_to_pipe_table_str(with_rows)

    assert_equal(expected, rows_to_pipe_table_str(sans_rows))


def test_grid_line_with_colons_no_colaligns():
    "Internal: _grid_line_with_colons() with empty colaligns uses default empty strings"
    result = T._grid_line_with_colons([4, 6], [])
    assert_equal("+====+======+", result)
    result_none = T._grid_line_with_colons([4, 6], None)
    assert_equal("+====+======+", result_none)


def test_asciidoc_row_invalid_arity():
    "Internal: _asciidoc_row() raises ValueError for wrong number of arguments"
    with raises(ValueError):
        T._asciidoc_row(True)  # 0 args after is_header
    with raises(ValueError):
        T._asciidoc_row(True, "a")  # 1 arg after is_header
    with raises(ValueError):
        T._asciidoc_row(True, "a", "b", "c", "d")  # 4 args after is_header


def test_rst_escape_first_column_empty_row():
    "Internal: _rst_escape_first_column() handles empty rows (skip index 0 escape)"
    rows = [["", "a"], [], ["x", "b"]]
    headers = ["", "h"]
    new_rows, new_headers = T._rst_escape_first_column(rows, headers)
    assert_equal([["..", "a"], [], ["x", "b"]], new_rows)
    assert_equal(["..", "h"], new_headers)


def test_visible_width_non_str_with_legacy_wcwidth(monkeypatch):
    "Internal: _visible_width() with non-str input and legacy wcwidth (no .width attr)"

    class LegacyWcwidth:
        @staticmethod
        def wcswidth(s):
            return len(s)

    monkeypatch.setattr(T, "wcwidth", LegacyWcwidth)
    monkeypatch.setattr(T, "WIDE_CHARS_MODE", True)
    # Non-str/bytes input goes through wcwidth.wcswidth(str(s)) at line 1116
    assert T._visible_width(12345) == 5
    assert T._visible_width(3.14) == 4


def test_align_column_choose_padfn_preserve_whitespace():
    "Internal: _align_column_choose_padfn() with preserve_whitespace=True skips stripping"
    strings_right, padfn_right = T._align_column_choose_padfn(["  a  "], "right", False, True)
    assert padfn_right == T._padleft
    assert_equal(["  a  "], strings_right)
    strings_center, padfn_center = T._align_column_choose_padfn(["  a  "], "center", False, True)
    assert padfn_center == T._padboth
    assert_equal(["  a  "], strings_center)


def test_format_colored_float_parse_error():
    "Internal: _format() with colored float that fails float() parsing returns original"
    # A colored string that looks like it has a number but float() fails on the stripped value
    val = "\x1b[31mnot_a_number\x1b[0m"
    result = T._format(val, float, ".2f", "", "N/A", True)
    assert_equal(val, result)


def test_remove_separating_lines_non_list():
    "Internal: _remove_separating_lines() with non-list input returns (rows, None)"
    rows_tuple = ([1, "a"], [2, "b"])
    result, sep_lines = T._remove_separating_lines(rows_tuple)
    assert result is rows_tuple
    assert sep_lines is None


def test_prepend_row_index_none_or_false():
    "Internal: _prepend_row_index() with index=None or False returns rows unchanged"
    rows = [[1, "a"], [2, "b"]]
    assert T._prepend_row_index(rows, None) is rows
    assert T._prepend_row_index(rows, False) is rows


def test_bool_numpy_multi_element():
    "Internal: _bool() returns False for NumPy multi-element arrays (ValueError path)"
    np = pytest.importorskip("numpy")
    arr = np.array([1, 2, 3])
    assert T._bool(arr) is False


def test_normalize_tabular_data_dict_non_iterable_values():
    "Internal: _normalize_tabular_data() raises TypeError for dict with non-iterable values"

    class BadDict:
        def keys(self):
            return ["a"]

        def values(self):
            return [42]  # non-iterable value

    with raises(TypeError):
        T._normalize_tabular_data(BadDict(), "keys")


def test_normalize_tabular_data_dataframe_list_index_name():
    "Internal: _normalize_tabular_data() handles DataFrame-like with list index.name"

    class FakeIndex:
        name = ["idx1", "idx2"]

        def __iter__(self):
            return iter([0, 1])

    class FakeDataFrame:
        def keys(self):
            return ["a", "b"]

        @property
        def values(self):
            return [[1, 3], [2, 4]]

        @property
        def index(self):
            return FakeIndex()

        def __iter__(self):
            return iter(["a", "b"])

    rows, headers, _ = T._normalize_tabular_data(FakeDataFrame(), "keys")
    assert "idx1" in headers
    assert "idx2" in headers


def test_normalize_tabular_data_dict_like_not_dict_or_dataframe():
    "Internal: _normalize_tabular_data() raises ValueError for dict-like non-dict non-DataFrame"

    class WeirdMapping:
        def keys(self):
            return ["a"]

        @property
        def values(self):
            return [[1, 2]]

    with raises(ValueError, match="doesn't appear to be a dict or a DataFrame"):
        T._normalize_tabular_data(WeirdMapping(), "keys")


def test_normalize_tabular_data_non_iterable():
    "Internal: _normalize_tabular_data() raises TypeError for non-iterable input"
    with raises(TypeError):
        T._normalize_tabular_data(42, "keys")


def test_normalize_tabular_data_empty_list_of_dicts_firstrow():
    "Internal: _normalize_tabular_data() with empty list and headers='firstrow'"
    rows, headers, _ = T._normalize_tabular_data([], "firstrow")
    assert_equal([], rows)
    assert_equal([], headers)


def test_normalize_tabular_data_showindex_always_no_index():
    "Internal: _normalize_tabular_data() with showindex='always' generates default index"
    rows, headers, _ = T._normalize_tabular_data([["a"], ["b"]], (), showindex="always")
    assert_equal([[0, "a"], [1, "b"]], rows)


def test_format_list_floatfmt_shorter_than_cols():
    "Internal: _format_table() pads floatfmt list shorter than column count with default"
    result = T.tabulate([[1.234, 5.678]], floatfmt=[".1f"])
    assert "1.2" in result
    # Second column uses default floatfmt (not ".1f")
    assert "5.678" in result


def test_format_list_intfmt_sequence():
    "Internal: _format_table() with sequence-valued intfmt (one per column)"
    result = T.tabulate([[1000, 2000]], intfmt=[",", ""])
    assert "1,000" in result
    assert "2000" in result


def test_format_list_intfmt_shorter_than_cols():
    "Internal: _format_table() pads intfmt list shorter than column count with _DEFAULT_INTFMT"
    result = T.tabulate([[1000, 2000, 3000]], intfmt=[","], tablefmt="grid")
    # First column uses "," format; remaining columns use _DEFAULT_INTFMT ("")
    assert "| 1,000 | 2000 | 3000 |" in result
    assert "2,000" not in result
    assert "3,000" not in result


def test_format_list_missingval_shorter_than_cols():
    "Internal: _format_table() pads missingval list shorter than column count with _DEFAULT_MISSINGVAL"
    result = T.tabulate([[None, None, None]], missingval=["NA"], tablefmt="grid")
    # First column uses "NA"; remaining columns use _DEFAULT_MISSINGVAL ("")
    assert "| NA |  |  |" in result


def test_pad_row_separating_line():
    "Internal: _pad_row() returns SEPARATING_LINE unchanged"
    result = T._pad_row(T.SEPARATING_LINE, 2)
    assert result is T.SEPARATING_LINE


def test_build_row_none_rowfmt():
    "Internal: _build_row() returns None when rowfmt is falsy"
    result = T._build_row([["a"]], [1], ["left"], None)
    assert result is None


def test_build_line_none_linefmt():
    "Internal: _build_line() returns None when linefmt is falsy"
    result = T._build_line([1], ["left"], None)
    assert result is None


def test_custom_textwrap_handle_long_word_width_less_than_1():
    "Internal: _CustomTextWrap._handle_long_word() with width < 1 uses space_left=1"
    wrapper = T._CustomTextWrap(width=0)
    cur_line = []
    reversed_chunks = ["hello"]
    wrapper._handle_long_word(reversed_chunks, cur_line, 0, 0)
    # With space_left=1, exactly one character "h" is consumed from "hello"
    assert_equal(["h"], cur_line)
    assert_equal(["ello"], reversed_chunks)


def test_custom_textwrap_wrap_chunks_invalid_width():
    "Internal: _CustomTextWrap._wrap_chunks() raises ValueError for width <= 0"
    wrapper = T._CustomTextWrap(width=0)
    with raises(ValueError, match="invalid width"):
        wrapper._wrap_chunks(["hello"])
    wrapper_neg = T._CustomTextWrap(width=-5)
    with raises(ValueError, match="invalid width"):
        wrapper_neg._wrap_chunks(["hello"])


def test_custom_textwrap_wrap_chunks_placeholder_too_large():
    "Internal: _CustomTextWrap._wrap_chunks() raises ValueError when placeholder too large"
    wrapper = T._CustomTextWrap(width=5, max_lines=1, placeholder=" [...] ")
    with raises(ValueError, match="placeholder too large"):
        wrapper._wrap_chunks(["hello world"])


def test_normalize_tabular_data_single_dict_firstrow():
    "Internal: _normalize_tabular_data() with single dict and headers='firstrow' hits empty headers"
    rows, headers, _ = T._normalize_tabular_data([{"a": 1, "b": 2}], "firstrow")
    assert_equal([], rows)
    assert_equal([], headers)


def test_format_colored_int_no_regex_match():
    "Internal: _format() with str val, int type, but no colored regex match returns val unchanged"
    result = T._format("hello", int, "", ",", "N/A", True)
    assert_equal("hello", result)


def test_format_colored_int_non_digit_group():
    "Internal: _format() with colored int where digits group has non-digit char returns val unchanged"
    # Real ANSI escape: \x1b[31m3.14\x1b[0m — the regex captures "3.14" as group(2),
    # and "3.14".isdigit() is False, so val is returned unchanged.
    val = "\x1b[31m3.14\x1b[0m"
    result = T._format(val, int, "", ",", "N/A", True)
    assert_equal(val, result)


def test_normalize_tabular_data_showindex_always_with_index():
    "Internal: _normalize_tabular_data() with showindex='always' and existing index (line 1601 false path)"
    pd = pytest.importorskip("pandas")
    df = pd.DataFrame({"a": [1, 2]}, index=[10, 20])
    rows, headers, _ = T._normalize_tabular_data(df, "keys", showindex="always")
    # DataFrame already provides index, so the 'if index is None' branch is False
    assert_equal([[10, 1], [20, 2]], rows)


def test_format_list_floatfmt_exact_length():
    "Internal: _format_table() with floatfmt list matching column count (line 2347 false path)"
    result = T.tabulate([[1.234, 5.678]], floatfmt=[".1f", ".2f"])
    assert "1.2" in result
    assert "5.68" in result


def test_format_list_missingval_exact_length():
    "Internal: _format_table() with missingval list matching column count (line 2359 false path)"
    result = T.tabulate([[None, None]], missingval=["NA", "N/A"])
    assert "NA" in result
    assert "N/A" in result


def test_main_backward_compatible_alias(monkeypatch):
    "Internal: tabulate._main delegates to tabulate.cli._main (backward compatibility)"
    called = []

    def fake_cli_main():
        called.append(True)

    import tabulate.cli

    monkeypatch.setattr(tabulate.cli, "_main", fake_cli_main)
    T._main()
    assert called == [True]
