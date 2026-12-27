"""Command-line interface for tabulate."""

import codecs
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import partial
import getopt
import json
import re
import sys
import textwrap

try:
    from . import (
        _DEFAULT_FLOATFMT,
        _DEFAULT_INTFMT,
        _is_file,
        tabulate,
        tabulate_formats,
    )
except ImportError:  # pragma: no cover
    # running as a script: python tabulate/cli.py
    import os as _os
    import sys as _sys

    _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    from tabulate import (
        _DEFAULT_FLOATFMT,
        _DEFAULT_INTFMT,
        _is_file,
        tabulate,
        tabulate_formats,
    )

#: Input formats understood by --read.
FILEFORMATS = ("rsv", "csv", "jsonl")
#: Column separator for rsv input (a regular expression).
DEFAULT_SEP = r"\s+"
#: Encoding used to read input files. `utf-8-sig` is plain UTF-8 that also
#: strips a leading byte order mark, as written by many spreadsheet apps.
DEFAULT_ENCODING = "utf-8-sig"
#: Encoding used for --output files. Kept independent from the input encoding
#: so that a GBK input still produces a portable, UTF-8 output file.
OUTPUT_ENCODING = "utf-8"
#: Values of --headers that are keywords rather than literal column names.
SPECIAL_HEADERS = ("firstrow", "keys")
#: Exit status for command line syntax errors.
EXIT_USAGE_ERROR = 2
#: Exit status for values cli cannot work with (unknown format, bad data, ...).
EXIT_DATA_ERROR = 3
#: Exit status for input/output failures (missing file, undecodable input, ...).
EXIT_IO_ERROR = 1

SHORT_OPTIONS = "h1C:e:H:r:o:s:F:I:f:"
LONG_OPTIONS = [
    "help",
    "header",  # deprecated in CLI > 0.10
    "headers=",  # CLI > 0.10
    "read=",  # CLI > 0.10
    "output=",
    "sep=",
    "float=",
    "int=",
    "colalign=",
    "format=",
    "encoding=",
]


class CLIError(Exception):
    """An error that should be reported to the user instead of a traceback.

    ``exit_code`` is the status the process exits with, ``show_usage`` asks for
    the usage text to be printed after the message.
    """

    def __init__(self, message, exit_code=EXIT_DATA_ERROR, show_usage=False):
        super().__init__(message)
        self.exit_code = exit_code
        self.show_usage = show_usage


@dataclass
class Config:
    """Everything the CLI needs to know, parsed from the command line."""

    headers: object = ()
    colalign: list | None = None
    tablefmt: str = "simple"
    floatfmt: str = _DEFAULT_FLOATFMT
    intfmt: str = _DEFAULT_INTFMT
    fileformat: str = "rsv"
    sep: str = DEFAULT_SEP
    outfile: str = "-"
    encoding: str = DEFAULT_ENCODING
    files: list = field(default_factory=list)


def _usage():
    """Return the usage message, generated from the actually supported formats."""
    formats = textwrap.fill(", ".join(tabulate_formats), width=80)
    return textwrap.dedent(
        f"""\
        Usage: tabulate [options] [FILE ...]

        Pretty-print tabular data. Use Python module for more features.

        FILE                      a filename of the file with tabular data;
                                  if "-" or missing, read data from stdin.

        Options:

        -h, --help                show this message

        INPUT:
        -r, --read FILEFORMAT     parse input FILEs as:
                                    rsv (REGEXP-separated values, default),
                                    csv (comma-separated valued, Excel dialect),
                                    jsonl (one JSON object per line)
        -s REGEXP, --sep REGEXP   column separator for rsv data (default: whitespace)
        -e ENCODING, --encoding ENCODING
                                  character encoding of the input FILEs
                                  (default: utf-8-sig)

        FORMAT:
        --headers HEADERS         HEADERS can be one of:
                                    "firstrow" (for csv and rsv data),
                                    "keys" (for jsonl data),
                                    "HEADER1,HEADER2,..." (for csv and rsv data),
                                    "KEY1:HEADER1,KEY2:HEADER2,..." (for jsonl data)
        -1                        use the first row of input data as a table header
                                  (the same as --headers firstrow)
        -F FPFMT, --float FPFMT   floating point number format (default: g)
        -I INTFMT, --int INTFMT   integer point number format (default: "")
        -C, --colalign ALIGNMENTS whitespace separated column alignments, each one
                                  of: left, right, center (default: auto)
        -f FMT, --format FMT      set output table format (default: simple)

        Supported output formats:
        {formats}

        OUTPUT:
        -o FILE, --output FILE    print table to FILE (default: stdout)
        """
    )


def _parse_args(argv):
    """Parse command line arguments into a :class:`Config`.

    Raises :class:`CLIError` (with exit code 0 for `--help`) instead of
    exiting directly, so that the parsing can be tested in isolation.
    """
    try:
        opts, args = getopt.getopt(argv, SHORT_OPTIONS, LONG_OPTIONS)
    except getopt.GetoptError as err:
        raise CLIError(str(err), EXIT_USAGE_ERROR, show_usage=True) from None

    config = Config(files=list(args))
    headers = []

    for opt, value in opts:
        if opt in ("-h", "--help"):
            raise CLIError(_usage(), exit_code=0)
        elif opt in ("-1", "--header"):
            # "header" option is for backwards compatibility with CLI <= 0.10
            # CLI >= 0.11 should user --headers
            headers = "firstrow"
        elif opt in ("-H", "--headers"):
            headers = value  # may need to be processed
        elif opt in ("-o", "--output"):
            config.outfile = value
        elif opt in ("-F", "--float"):
            config.floatfmt = value
        elif opt in ("-I", "--int"):
            config.intfmt = value
        elif opt in ("-C", "--colalign"):
            config.colalign = value.split()
        elif opt in ("-e", "--encoding"):
            config.encoding = _validated_encoding(value)
        elif opt in ("-r", "--read"):
            config.fileformat = value.lower()
            if config.fileformat not in FILEFORMATS:
                raise CLIError(f"{value} is not a supported file format")
        elif opt in ("-f", "--format"):
            if value not in tabulate_formats:
                raise CLIError(f"{value} is not a supported output format")
            config.tablefmt = value
        elif opt in ("-s", "--sep"):
            config.sep = _validated_sep(value)

    config.headers = _parse_headers(headers, config.fileformat)
    return config


def _validated_encoding(encoding):
    """Return `encoding` if Python knows it, raise CLIError otherwise."""
    try:
        codecs.lookup(encoding)
    except LookupError:
        raise CLIError(f"{encoding} is not a known encoding", EXIT_USAGE_ERROR, True) from None
    return encoding


def _validated_sep(sep):
    """Return `sep` if it is a valid regular expression, raise CLIError otherwise."""
    try:
        re.compile(sep)
    except re.error as err:
        raise CLIError(
            f"{sep!r} is not a valid column separator: {err}", EXIT_USAGE_ERROR, show_usage=True
        ) from None
    return sep


def _parse_headers(headers, fileformat):
    """Turn the raw --headers value into what `tabulate` expects for `fileformat`."""
    if isinstance(headers, str) and headers not in SPECIAL_HEADERS:
        if fileformat == "jsonl":
            # "," and ":" in header titles are not supported in CLI
            try:
                return dict(tuple(hh.split(":", 1)) for hh in _split_columns(headers))
            except ValueError:
                print(f"cannot parse headers parameter: {headers}", file=sys.stderr)
                return "keys"
        return _split_columns(headers)
    if fileformat == "jsonl" and not headers:
        return "keys"  # reasonable default
    return headers


def _split_columns(value):
    """Split a comma separated header list, ignoring blanks and stray spaces."""
    return [item.strip() for item in value.split(",") if item.strip()]


def _split_rsv_line(line, sep):
    """Split one rsv line into cells.

    A line indented with whitespace would otherwise start with a phantom empty
    cell, because the leading whitespace itself matches a whitespace separator.
    Such a cell is dropped, while a leading cell that is real data (the line
    starts with the separator itself, e.g. ",a,b") is preserved.
    """
    cells = re.split(sep, line.rstrip())
    if cells and cells[0] == "" and line[:1].isspace():
        cells = cells[1:]
    return cells


def _read_rsv_file(fobject, sep=DEFAULT_SEP):
    """Read REGEXP-separated values, one table row per non-blank line."""
    return [_split_rsv_line(line, sep) for line in fobject if line.strip()]


def _read_jsonl_file(fobject):
    """Read one JSON value per line, skipping blank lines."""
    rows = []
    for lineno, line in enumerate(fobject, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as err:
            raise CLIError(f"invalid JSON on line {lineno}: {err.msg}") from None
    return rows


def _read_csv_file(fobject):
    import csv

    reader = csv.reader(fobject, dialect="excel")
    return [list(row) for row in reader]


def _make_reader(fileformat, sep):
    """Return a callable that reads a table from an open file object."""
    if fileformat == "rsv":
        return partial(_read_rsv_file, sep=sep)
    elif fileformat == "csv":
        return _read_csv_file
    elif fileformat == "jsonl":
        return _read_jsonl_file
    # unreachable: --read is validated while parsing the command line
    raise CLIError(f"{fileformat} is not a supported file format")  # pragma: no cover


def _read_table(reader, source, encoding):
    """Read a table from `source` (a filename, '-' for stdin, or open file)."""
    if _is_file(source):
        return reader(source)
    if source == "-":
        return _read_labeled(reader, sys.stdin, "<stdin>")
    try:
        with open(source, encoding=encoding) as fobj:
            return _read_labeled(reader, fobj, source)
    except UnicodeDecodeError as err:
        raise CLIError(
            f"cannot decode {source} as {encoding} ({err.reason}); "
            f"try --encoding with the actual file encoding",
            EXIT_IO_ERROR,
        ) from None
    except OSError as err:
        raise CLIError(f"cannot read {source}: {err.strerror}", EXIT_IO_ERROR) from None


def _read_labeled(reader, fobject, label):
    """Call `reader`, prefixing any CLIError with the data source name."""
    try:
        return reader(fobject)
    except CLIError as err:
        raise CLIError(f"{label}: {err}", err.exit_code) from None


def _print_table(rows, config, file):
    """Format `rows` and print the table to `file`."""
    try:
        text = tabulate(
            rows,
            config.headers,
            config.tablefmt,
            floatfmt=config.floatfmt,
            intfmt=config.intfmt,
            colalign=config.colalign,
        )
    except ValueError as err:  # pragma: no cover - defensive, no CLI input triggers it
        raise CLIError(f"cannot format table: {err}") from None
    try:
        print(text, file=file)
    except UnicodeEncodeError as err:
        raise CLIError(
            f"cannot encode the output as {err.encoding}: {err.reason}; "
            f"try --output FILE or set PYTHONIOENCODING",
            EXIT_IO_ERROR,
        ) from None


@contextmanager
def _open_output(outfile):
    """Yield a writable stream for `outfile` ("-" means stdout).

    Unlike a plain ``with sys.stdout``, this leaves stdout open: the CLI is
    also callable in-process, and closing stdout there breaks the caller.
    """
    if outfile == "-":
        yield sys.stdout
        return
    try:
        with open(outfile, "w", encoding=OUTPUT_ENCODING) as out:
            yield out
    except OSError as err:
        raise CLIError(f"cannot write {outfile}: {err.strerror}", EXIT_IO_ERROR) from None


def _run(config):
    """Read every input file, format it, and write the result to the output."""
    reader = _make_reader(config.fileformat, config.sep)
    with _open_output(config.outfile) as out:
        for source in config.files or ["-"]:
            _print_table(_read_table(reader, source, config.encoding), config, out)


def _report(message, stream):
    """Print `message` to `stream`, surviving stdout/stderr encoding limits."""
    try:
        print(message, file=stream)
    except UnicodeEncodeError:  # pragma: no cover - depends on the locale
        encoding = stream.encoding or "ascii"
        stream.buffer.write(message.encode(encoding, "backslashreplace"))


def _main(argv=None):
    """Entry point of the ``tabulate`` command line utility."""
    argv = sys.argv[1:] if argv is None else argv
    try:
        config = _parse_args(argv)
        _run(config)
    except CLIError as err:
        _report(err, sys.stdout if err.exit_code == 0 else sys.stderr)
        if err.show_usage:
            _report(_usage(), sys.stderr)
        sys.exit(err.exit_code)


if __name__ == "__main__":  # pragma: no cover
    _main()
