#!/usr/bin/env python3
"""Basic configuration validation for the _server stack."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES: tuple[Path, ...] = (
    Path("age.key"),
    Path("docker-compose.yml"),
    Path("secrets.enc.yml"),
    Path(".env"),
)

REQUIRED_ENV_KEYS: tuple[str, ...] = (
    "PUID",
    "PGID",
    "TZ",
    "SWAG_DOMAIN",
    "SWAG_SUBDOMAINS",
    "WAKAPI_PASSWORD_SALT",
)

REQUIRED_SECRET_KEYS: tuple[tuple[str, ...], ...] = (
    ("authelia", "identity_validation", "reset_password", "jwt_secret"),
    ("authelia", "session", "secret"),
    ("authelia", "storage", "encryption_key"),
)


class CheckResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def add_error(self, message: str) -> None:
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    @property
    def ok(self) -> bool:
        return not self.errors

    def report(self) -> int:
        for msg in self.errors:
            print(f"[FAIL] {msg}")
        for msg in self.warnings:
            print(f"[WARN] {msg}")
        if self.ok:
            print("[OK] Configuration looks good.")
            return 0
        print("[ERROR] Configuration validation failed.")
        return 1


def ensure_files(result: CheckResult, root: Path) -> None:
    for rel_path in REQUIRED_FILES:
        path = root / rel_path
        if not path.exists():
            result.add_error(f"Missing required file: {rel_path}")
        elif path.is_dir():
            result.add_error(f"Expected a file but found directory: {rel_path}")


def parse_env(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if (
            value.startswith(("'", '"'))
            and value.endswith(("'", '"'))
            and len(value) >= 2
        ):
            value = value[1:-1]
        data[key] = value
    return data


def check_env(result: CheckResult, root: Path) -> None:
    env_path = root / ".env"
    if not env_path.exists():
        result.add_error("Missing .env file; cannot validate environment keys.")
        return
    env_vars = parse_env(env_path)
    for key in REQUIRED_ENV_KEYS:
        value = env_vars.get(key, "").strip()
        if not value:
            result.add_error(f"Missing or empty .env variable: {key}")


class SimpleYaml:
    """Minimal YAML path tracker for nested mappings."""

    def __init__(self, path: Path) -> None:
        self.path: Path = path

    def load_paths(self) -> dict[tuple[str, ...], str]:
        data: dict[tuple[str, ...], str] = {}
        stack: list[tuple[int, tuple[str, ...]]] = [(-1, tuple())]
        for raw_line in self.path.read_text().splitlines():
            if not raw_line.strip() or raw_line.lstrip().startswith("#"):
                continue
            indent = len(raw_line) - len(raw_line.lstrip(" "))
            stripped = raw_line.lstrip()
            if stripped.startswith("- "):
                continue
            if ":" not in stripped:
                continue
            key_part, _, value_part = stripped.partition(":")
            key = key_part.strip()
            value = value_part.strip()
            while stack and indent <= stack[-1][0]:
                _ = stack.pop()
            current_path = stack[-1][1] + (key,)
            if value and value != "|":
                data[current_path] = value
            else:
                stack.append((indent, current_path))
        return data


def format_key(path_tuple: Iterable[str]) -> str:
    return ".".join(path_tuple)


def check_secrets(result: CheckResult, root: Path) -> None:
    secrets_path = root / "secrets.enc.yml"
    if not secrets_path.exists():
        result.add_error("Missing secrets.enc.yml file; cannot validate secret keys.")
        return
    loader = SimpleYaml(secrets_path)
    values = loader.load_paths()
    for key_path in REQUIRED_SECRET_KEYS:
        value = values.get(key_path, "").strip()
        if not value:
            result.add_error(
                "Missing or empty secrets.enc.yml entry: " + format_key(key_path)
            )


def main(root: Path | None = None) -> int:
    if root is None:
        root = DEFAULT_ROOT

    result = CheckResult()
    ensure_files(result, root)
    check_env(result, root)
    check_secrets(result, root)
    return result.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Basic configuration validation for the _server stack."
    )
    _ = parser.add_argument(  # type: ignore
        "--root",
        "-r",
        type=Path,
        default=DEFAULT_ROOT,
        help="Root directory to check (default: %(default)s)",
    )
    args = parser.parse_args()

    if not isinstance(args.root, Path):
        print(f"[ERROR] Invalid root directory: {args.root}")
        sys.exit(1)

    if not args.root.is_dir():
        print(f"[ERROR] Invalid root directory: {args.root}")
        sys.exit(1)

    sys.exit(main(args.root))
