#!/usr/bin/env python3
"""提交前隐私扫描（只读）。

默认扫描当前 Git 跟踪文件；--history 同时扫描全部提交说明与标签注释。
--denylist PATH 可提供不随仓库提交的本地敏感词列表（每行一个词，# 开头为注释）。

退出码：0 = 未发现；1 = 发现潜在敏感内容。
为降低二次泄露风险，输出只报告类别和文件/提交位置，不回显命中文本。
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PATTERNS: dict[str, re.Pattern[str]] = {
    "absolute_path": re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s`'\"<>]+"),
    "unix_home_path": re.compile(r"(?<![\w.])/(?:home|Users)/[^\s/]+"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "secret_like": re.compile(
        r"(?i)(api[_-]?key|secret|password|passwd|access[_-]?token|auth[_-]?token)"
        r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"
        r"|ghp_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,}"
        r"|sk-[A-Za-z0-9]{16,}"
        r"|AKIA[0-9A-Z]{16}"
    ),
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def run_git(repo: Path, args: list[str]) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def load_denylist(path: str | None) -> list[str]:
    if not path:
        return []
    terms: list[str] = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        term = line.strip()
        if term and not term.startswith("#"):
            terms.append(term)
    return terms


def line_categories(line: str, denylist: list[str]) -> list[str]:
    hits = [name for name, pattern in PATTERNS.items() if pattern.search(line)]
    for term in denylist:
        if term.casefold() in line.casefold():
            hits.append("denylist")
            break
    return hits


def scan_tracked_files(repo: Path, denylist: list[str]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    raw = subprocess.check_output(["git", "-C", str(repo), "ls-files", "-z"])
    files = [x for x in raw.decode("utf-8").split("\0") if x]
    for rel in files:
        path = repo / rel
        if not path.is_file():
            continue
        data = path.read_bytes()
        if b"\x00" in data:
            continue
        text = data.decode("utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for category in line_categories(line, denylist):
                findings.append(
                    {"scope": "file", "location": f"{rel}:{lineno}", "category": category}
                )
    return findings


def scan_history(repo: Path, denylist: list[str]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    log = run_git(repo, ["log", "--all", "--format=%H%x1f%B%x1e"])
    for record in log.split("\x1e"):
        if not record.strip():
            continue
        parts = record.split("\x1f", 1)
        if len(parts) != 2:
            continue
        commit, body = parts[0].strip(), parts[1]
        categories: set[str] = set()
        for line in body.splitlines():
            categories.update(line_categories(line, denylist))
        for category in sorted(categories):
            findings.append(
                {"scope": "commit", "location": commit[:12], "category": category}
            )

    for tag in run_git(repo, ["tag", "--list"]).splitlines():
        tag = tag.strip()
        if not tag:
            continue
        body = run_git(
            repo, ["for-each-ref", f"refs/tags/{tag}", "--format=%(contents)"]
        )
        categories = set()
        for line in body.splitlines():
            categories.update(line_categories(line, denylist))
        for category in sorted(categories):
            findings.append(
                {"scope": "tag", "location": tag, "category": category}
            )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="提交前隐私扫描（只读）")
    parser.add_argument(
        "--repo",
        default=".",
        help="Git 仓库路径，默认当前目录",
    )
    parser.add_argument(
        "--history",
        action="store_true",
        help="同时扫描全部提交说明与标签注释",
    )
    parser.add_argument(
        "--denylist",
        help="本地敏感词文件路径（每行一个词，不随仓库提交）",
    )
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not (repo / ".git").exists():
        print(f"不是 Git 仓库：{repo}", file=sys.stderr)
        return 1

    denylist = load_denylist(args.denylist)
    findings = scan_tracked_files(repo, denylist)
    if args.history:
        findings.extend(scan_history(repo, denylist))

    for item in findings:
        print(
            f"[{item['scope']}] {item['location']} : {item['category']}"
        )
    print(f"合计：{len(findings)} 个潜在隐私/敏感项")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
