"""Read-only static dependency scans for public GitHub commit snapshots."""

import ast
import hashlib
import json
import posixpath
import re
import stat
from collections import defaultdict
from io import BytesIO
from pathlib import PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import BadZipFile, ZipFile

from pydantic import BaseModel, Field
from tree_sitter import Language, Parser
from tree_sitter_typescript import language_tsx, language_typescript

MAX_ARCHIVE_BYTES = 12 * 1024 * 1024
MAX_SOURCE_BYTES = 6 * 1024 * 1024
MAX_FILE_BYTES = 256 * 1024
MAX_FILES = 240
MAX_EDGES = 3000
IGNORED_DIRS = {".git", ".venv", "node_modules", "__pycache__", "vendor", "dist", "build", "coverage"}
JS_SUFFIXES = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
JS_TO_TS = {".js": (".ts", ".tsx"), ".jsx": (".tsx",), ".mjs": (".mts",), ".cjs": (".cts",)}
TS = Language(language_typescript())
TSX = Language(language_tsx())


class ScanError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


class GitHubScanRequest(BaseModel):
    url: str = Field(min_length=1, max_length=230)


class SourceFile(BaseModel):
    path: str
    digest: str


class SourceImport(BaseModel):
    provider: str
    consumer: str
    line: int


class RepositoryScan(BaseModel):
    repository: str
    commit: str
    files: list[SourceFile]
    dependencies: list[SourceImport]
    unreadable_paths: list[str]


def repository_name(url: str) -> str:
    message = "Enter a repository URL such as https://github.com/owner/repository."
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        raise ScanError(422, message) from None
    path = re.fullmatch(r"/([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9_.-]{1,100})/?", parts.path)
    if (parts.scheme != "https" or parts.netloc.lower() != "github.com"
            or parts.query or parts.fragment or not path):
        raise ScanError(422, message)
    owner, repo = path.groups()
    repo = repo.removesuffix(".git")
    if repo in ("", ".", ".."):
        raise ScanError(422, message)
    return f"{owner}/{repo}"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url: str, max_bytes: int) -> bytes:
    request = Request(url, headers={"User-Agent": "ImpactLens", "Accept": "application/vnd.github+json"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=10) as response:
            payload = response.read(max_bytes + 1)
    except HTTPError as exc:
        limited = exc.code == 429 or (
            exc.code == 403 and (
                exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")
            )
        )
        if limited:
            raise ScanError(429, "GitHub is rate limiting scans. Try again later.") from None
        if exc.code in (403, 404):
            raise ScanError(404, "GitHub repository not found or is not public.") from None
        if exc.code == 409:
            raise ScanError(422, "This repository has no commits to scan.") from None
        raise ScanError(502, "GitHub could not provide this repository snapshot.") from None
    except (URLError, OSError):
        raise ScanError(502, "GitHub could not be reached in time. Try again.") from None
    if len(payload) > max_bytes:
        raise ScanError(413, "The repository snapshot exceeds the download limit.")
    return payload


def archive_sources(payload: bytes) -> dict[str, bytes]:
    sources: dict[str, bytes] = {}
    total_size = 0
    try:
        with ZipFile(BytesIO(payload)) as archive:
            for entry in archive.infolist():
                path = PurePosixPath(entry.filename)
                if (entry.is_dir() or len(path.parts) < 2 or path.is_absolute()
                        or ".." in path.parts or "\\" in entry.filename
                        or stat.S_ISLNK(entry.external_attr >> 16)
                        or IGNORED_DIRS.intersection(path.parts[1:-1])
                        or path.suffix not in (".py", *JS_SUFFIXES)):
                    continue
                relative = PurePosixPath(*path.parts[1:]).as_posix()
                total_size += entry.file_size
                if (len(sources) >= MAX_FILES or entry.file_size > MAX_FILE_BYTES
                        or total_size > MAX_SOURCE_BYTES or len(relative) > 500):
                    raise ScanError(413, "This repository exceeds the scan limits for supported source files.")
                if relative in sources:
                    raise ScanError(502, "GitHub returned conflicting archive entries.")
                sources[relative] = archive.read(entry)
    except (BadZipFile, NotImplementedError, RuntimeError, OSError):
        raise ScanError(502, "GitHub returned an unreadable archive.") from None
    if not sources:
        raise ScanError(422, "No supported Python or JavaScript/TypeScript source files were found.")
    return sources


def python_modules(paths: set[str]) -> dict[str, set[str]]:
    modules: dict[str, set[str]] = defaultdict(set)
    for path in sorted(paths):
        if not path.endswith(".py"):
            continue
        parts = PurePosixPath(path).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        modules[".".join(parts)].add(path)
        if len(parts) > 1 and parts[0] == "src":
            modules[".".join(parts[1:])].add(path)
    return modules


def python_imports(path: str, source: str, modules: dict[str, set[str]]):
    package = PurePosixPath(path).parent.parts
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                candidates = modules.get(alias.name, set())
                if len(candidates) == 1:
                    yield next(iter(candidates)), node.lineno
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > len(package):
                continue
            prefix = package[:len(package) - node.level + 1] if node.level else ()
            module = ".".join((*prefix, *([node.module] if node.module else [])))
            for alias in node.names:
                child = ".".join(part for part in (module, alias.name) if part)
                candidates = modules.get(child) or modules.get(module, set())
                if len(candidates) == 1:
                    yield next(iter(candidates)), node.lineno


def js_target(path: str, specifier: str, paths: set[str]) -> str | None:
    if not specifier.startswith(("./", "../")):
        return None
    base = posixpath.normpath(posixpath.join(posixpath.dirname(path), specifier))
    suffix = PurePosixPath(base).suffix
    if suffix in JS_SUFFIXES:
        stem = base.removesuffix(suffix)
        candidates = [base, *(stem + candidate for candidate in JS_TO_TS.get(suffix, ()))]
    else:
        candidates = [base + ext for ext in JS_SUFFIXES]
        candidates.extend(posixpath.join(base, "index" + ext) for ext in JS_SUFFIXES)
    return next((candidate for candidate in candidates if candidate in paths), None)


def js_imports(path: str, content: bytes, paths: set[str]):
    parser = Parser(TS if path.endswith((".ts", ".mts", ".cts")) else TSX)
    tree = parser.parse(content)
    if tree.root_node.has_error:
        raise SyntaxError("JavaScript/TypeScript parse failed")
    stack = [tree.root_node]
    while stack:
        node = stack.pop()
        source = None
        if node.type in ("import_statement", "export_statement"):
            source = node.child_by_field_name("source")
        elif node.type == "call_expression":
            function = node.child_by_field_name("function")
            arguments = node.child_by_field_name("arguments")
            if function and function.text in (b"import", b"require") and arguments:
                source = arguments.named_child(0)
        if source and source.type == "string" and source.text:
            specifier = source.text[1:-1].decode("utf-8")
            target = js_target(path, specifier, paths)
            if target:
                yield target, source.start_point.row + 1
        stack.extend(reversed(node.named_children))


def analyze_sources(repository: str, commit: str, sources: dict[str, bytes]) -> RepositoryScan:
    paths = set(sources)
    modules = python_modules(paths)
    files = []
    edges: dict[tuple[str, str], int] = {}
    unreadable = []
    for consumer, content in sorted(sources.items()):
        files.append(SourceFile(path=consumer, digest=hashlib.sha256(content).hexdigest()))
        try:
            text = content.decode("utf-8-sig")
            imports = (python_imports(consumer, text, modules) if consumer.endswith(".py")
                       else js_imports(consumer, content, paths))
            for provider, line in imports:
                if provider != consumer:
                    key = (provider, consumer)
                    edges[key] = min(line, edges.get(key, line))
                    if len(edges) > MAX_EDGES:
                        raise ScanError(413, "This repository has too many import relationships to display.")
        except (SyntaxError, UnicodeError, RecursionError):
            unreadable.append(consumer)
    return RepositoryScan(
        repository=repository,
        commit=commit,
        files=files,
        dependencies=[
            SourceImport(provider=provider, consumer=consumer, line=line)
            for (provider, consumer), line in sorted(edges.items())
        ],
        unreadable_paths=unreadable,
    )


def scan_github(url: str) -> RepositoryScan:
    repository = repository_name(url)
    response = download(f"https://api.github.com/repos/{repository}/commits?per_page=1", 1024 * 1024)
    try:
        commit = json.loads(response)[0]["sha"]
        if not isinstance(commit, str) or not re.fullmatch(r"[a-f0-9]{40}", commit):
            raise ValueError
    except (ValueError, UnicodeError, IndexError, KeyError, TypeError):
        raise ScanError(502, "GitHub did not return a valid commit to scan.") from None
    archive = download(f"https://codeload.github.com/{repository}/zip/{commit}", MAX_ARCHIVE_BYTES)
    return analyze_sources(repository, commit, archive_sources(archive))
