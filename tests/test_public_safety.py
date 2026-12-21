"""Public-safety guard: no real tenant, subscription or machine-specific identifiers in committed files."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".upstream", ".azure", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache"}
TEXT_SUFFIXES = {".md", ".ps1", ".py", ".js", ".html", ".css", ".json", ".yml", ".yaml", ".txt"}
GUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")

# Identifiers that Microsoft publishes and that the scripts need.
PUBLIC_CONSTANTS = {
    "fdcc1f02-fc51-4226-8753-f668596af7f7",  # the Work IQ application, published in the IQ Deep Dive sample
    "8e3af657-a8ff-443c-a75c-2fe8c4bcb635",  # built-in role: Owner
    "b24988ac-6180-42a0-ab88-20f7382dd24c",  # built-in role: Contributor
    "18d7d88d-d35e-4fb5-a5c3-7773c20a72d9",  # built-in role: User Access Administrator
    "f58310d9-a9f6-439a-9e8d-f62e7b41a168",  # built-in role: Role Based Access Control Administrator
}
# Obviously fake values that the wrapper's own tests use.
TEST_FIXTURES = {"aaaaaaaa-1111-4111-8111-111111111111", "bbbbbbbb-2222-4222-8222-222222222222"}


def committed_text_files():
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        relative = path.relative_to(ROOT)
        if set(relative.parts) & SKIP_DIRS:
            continue
        if relative.parts[:2] == ("docs", "assets"):  # official icons and diagrams embed vendor identifiers
            continue
        if ".local." in path.name:  # your own identifiers, which Git ignores
            continue
        yield relative, path.read_text(encoding="utf-8", errors="replace")


def unknown_guids(text):
    return {guid for guid in GUID.findall(text) if guid.lower() not in PUBLIC_CONSTANTS | TEST_FIXTURES}


def test_only_published_guids_appear_in_committed_files():
    found = {str(rel): unknown_guids(text) for rel, text in committed_text_files() if unknown_guids(text)}
    assert not found, f"Unrecognised GUIDs (a real tenant, subscription or resource id?): {found}"


def test_no_machine_paths_or_directory_names_in_committed_files():
    pattern = re.compile(r"[A-Za-z]:\\Users\\|/home/[a-z][\w.-]*/|\.onmicrosoft\.com")
    hits = {str(rel): pattern.findall(text) for rel, text in committed_text_files() if pattern.search(text)}
    assert not hits, f"Personal paths or tenant domain names found: {hits}"


def test_gitignore_keeps_local_state_and_downloads_out_of_git():
    rules = {line.strip() for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()}
    for rule in ("demo-ids.local.json", "*.local.*", ".upstream/", ".azure/", ".env"):
        assert rule in rules, f".gitignore must contain {rule}"


def test_guard_can_fail_on_a_real_looking_identifier():
    invented = "-".join(["11111111", "2222", "3333", "4444", "555555555555"])
    assert unknown_guids(f"tenant {invented} here") == {invented}
    assert unknown_guids(f"role {next(iter(PUBLIC_CONSTANTS))}") == set()
