"""Everything that a player's own Python runs has to work with Python 3.9: a Mac brings no newer one. This reads the scripts that tools/package.py puts
into the packages and looks for grammar and for parts of the library that came later. The package run also starts tools/check_package.py with Apple's Python.
From my engine ps2nr (64fc91c).

    python tests/player_python.py [FILE ...]

The library is known by a list (NAMES, ARGUMENTS), from the "New in version" notes of Python's documentation. It cannot know a part that nobody entered."""
import ast
import io
from pathlib import Path
import sys
import tokenize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
MODULES = {"tomllib": "3.11", "compression": "3.14", "annotationlib": "3.14", "pathlib.types": "3.14", "concurrent.interpreters": "3.14", "string.templatelib": "3.14"}
NAMES = {  # as an attribute of anything, or imported; names that an object of ours could have too stand with their module
    "3.10": "bit_count pairwise aclosing orig_argv stdlib_module_names hardlink_to freedesktop_os_release text_encoding EncodingWarning NoneType UnionType EllipsisType ParamSpec "
            "TypeAlias TypeGuard covariance aiter anext eventfd splice getprofile_all",
    "3.11": "file_digest StrEnum ReprEnum TaskGroup ExceptionGroup BaseExceptionGroup add_note assert_never LiteralString enterContext cbrt exp2 getencoding sys.exception contextlib.chdir "
            "datetime.UTC operator.call Self NotRequired",
    "3.12": "batched listdrives listvolumes listmounts isjunction is_junction splitroot with_segments sumprod Path.walk get_protocol_members autocommit",
    "3.13": "process_cpu_count full_match from_uri isreserved PythonFinalizationError copy.replace get_annotations",
    "3.14": "copy_into move_into reload_environment"}
ARGUMENTS = {  # function: {argument: version}; "*" stands for every call
    "TemporaryDirectory": {"ignore_cleanup_errors": "3.10", "delete": "3.12"}, "NamedTemporaryFile": {"delete_on_close": "3.12"}, "zip": {"strict": "3.10"}, "map": {"strict": "3.14"},
    "write_text": {"newline": "3.10"}, "read_text": {"newline": "3.13"}, "exists": {"follow_symlinks": "3.12"}, "is_file": {"follow_symlinks": "3.13"}, "is_dir": {"follow_symlinks": "3.13"},
    "chmod": {"follow_symlinks": "3.10"}, "stat": {"follow_symlinks": "3.10"}, "relative_to": {"walk_up": "3.12"}, "rmtree": {"onexc": "3.12", "dir_fd": "3.11"},
    "extractall": {"filter": "3.9.17"}, "extract": {"filter": "3.9.17"}, "unpack_archive": {"filter": "3.9.17"}, "ZipFile": {"metadata_encoding": "3.11"},
    "dataclass": {"slots": "3.10", "kw_only": "3.10", "weakref_slot": "3.11"}, "field": {"kw_only": "3.10"}, "ArgumentParser": {"suggest_on_error": "3.14", "color": "3.14"},
    "*": {"process_group": "3.11", "pipesize": "3.10", "root_dir": "3.10", "include_hidden": "3.11", "case_sensitive": "3.12", "recurse_symlinks": "3.13", "deprecated": "3.13"}}
ARGUMENTS["bisect"] = ARGUMENTS["bisect_left"] = ARGUMENTS["bisect_right"] = ARGUMENTS["insort"] = {"key": "3.10"}
TYPES = {"int", "str", "bytes", "float", "bool", "list", "dict", "tuple", "set", "Path"}
failed = 0


def check(ok, what, more=""):
    global failed
    failed += not ok
    print("ok  " if ok else "FAIL", what, "" if ok else f"\n{more}")


def name_of(node):
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""


def newer(text):
    """What Python 3.9 does not have: (line, what it is)"""
    try:
        tree = ast.parse(text, feature_version=(3, 9))
    except SyntaxError as error:
        return [(error.lineno, f"grammar: {error.msg}")]
    later = {name: version for version, names in NAMES.items() for name in names.split()}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [(node.lineno, f"{a.name}, {MODULES[a.name]}") for a in node.names if a.name in MODULES]
        elif isinstance(node, ast.ImportFrom):
            found += [(node.lineno, f"{node.module}, {MODULES[node.module]}") for _ in [0] if node.module in MODULES]
            found += [(node.lineno, f"{node.module}.{a.name}, {v}") for a in node.names for v in [later.get(a.name) or later.get(f"{node.module}.{a.name}")] if v]
        elif isinstance(node, (ast.Attribute, ast.Name)):
            whole = f"{name_of(node.value)}.{node.attr}" if isinstance(node, ast.Attribute) else node.id
            if version := later.get(name_of(node)) or later.get(whole):
                found.append((node.lineno, f"{whole}, {version}"))
        elif isinstance(node, ast.Call):
            function = name_of(node.func)
            for argument in node.keywords:
                if version := ARGUMENTS.get(function, {}).get(argument.arg) or ARGUMENTS["*"].get(argument.arg):
                    found.append((node.lineno, f"{function}({argument.arg}=), {version}"))
                if argument.arg == "encoding" and isinstance(argument.value, ast.Constant) and argument.value.value == "locale":
                    found.append((node.lineno, 'encoding="locale", 3.10'))
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            if any(isinstance(side, ast.Constant) and side.value is None or name_of(side) in TYPES for side in (node.left, node.right)):
                found.append((node.lineno, "types joined with |, 3.10"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and "(?>" in node.value:
            found.append((node.lineno, "an atomic group in a regular expression, 3.11"))
    return sorted(set(found + braces(text)))


def braces(text):
    """f-strings with a backslash or their own quotes inside the braces, 3.12. Only a Python that allows them gets here with one."""
    found, open_ones = [], []
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        kind, quotes = tokenize.tok_name[token.type], token.string.lstrip("rRfFbBuU")
        if kind == "FSTRING_START":
            found += [(token.start[0], "the same quotes inside an f-string, 3.12") for _ in [0] if quotes in open_ones]
            open_ones.append(quotes)
        elif kind == "FSTRING_END":
            open_ones.pop()
        elif open_ones and kind == "STRING" and ("\\" in token.string or any(len(o) == 1 and quotes[0] == o for o in open_ones)):
            found.append((token.start[0], "a backslash or the same quotes inside an f-string, 3.12"))
    return found


def main():
    for what, line in {"an argument": "tempfile.TemporaryDirectory(dir=a, ignore_cleanup_errors=True)", "a function": "hashlib.file_digest(f, 'sha256')", "a module": "import tomllib",
                       "an imported name": "from itertools import pairwise", "grammar": "match a:\n    case 1: pass", "a safe way to unpack that Apple's 3.9.6 lacks": "t.extractall(p, filter='tar')",
                       "types": "def f(a: int | None): pass", "a clean-up": "shutil.rmtree(p, onexc=f)"}.items():
        check(newer(line), f"noticed: {what}", line)
    check(not newer("import shutil\nshutil.rmtree(a, onerror=f)\nb = {} | c\nd = re.A | re.M\ne = f'{a[\"b\"]}'\nx.removeprefix('a')\n(y := 1)"), "and nothing that 3.9 has")
    files = [Path(f) for f in sys.argv[1:]]
    if not files:
        import package
        files = [ROOT / f"tools/{name}.py" for name in (*package.TOOLS, "check_package")]
        check(len(files) > 9, f"{len(files)} scripts run at the player's")
    for file in files:
        found = newer(file.read_text(encoding="utf-8"))
        check(not found, f"Python 3.9 has what {file.name} uses", "\n".join(f"{file}:{line}: {what}" for line, what in found))
    print(f"player's Python: {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
