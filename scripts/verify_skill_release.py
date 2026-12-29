#!/usr/bin/env python3
"""校验 Skill 版本与发布快照一致性；可选校验已配置的 harness 安装副本。

默认只检查与具体 harness 无关的核心发布内容：
- SKILL.md frontmatter；
- README.md、CHANGELOG.md、检查脚本、插件清单、市场清单的版本一致性；
- zcode-package 副本与 zip 快照（存在时）。

可选本地 harness 校验必须显式提供配置：
    python scripts/verify_skill_release.py --harness-config harness-targets.json

配置示例（JSON，路径支持 ~ 和环境变量；相对路径相对配置文件所在目录解析）：
{
  "harnesses": [
    {
      "name": "example-harness",
      "skillPath": "~/.example-harness/skills/personal-project-development",
      "compareFiles": true,
      "checks": [
        {
          "label": "插件启用状态",
          "path": "~/.example-harness/config.json",
          "pointer": "/plugins/personal-project-development",
          "equals": true
        },
        {
          "label": "本地市场源指向当前工作区",
          "path": "~/.example-harness/marketplace.json",
          "pointer": "/source/path",
          "equalsWorkspace": true
        },
        {
          "label": "已安装记录版本",
          "path": "~/.example-harness/installed.json",
          "pointer": "/plugins/0/version",
          "equalsSkillVersion": true
        }
      ]
    }
  ]
}

退出码：0 = 无失败项；1 = 存在失败项。
边界：不修改任何文件，不运行 harness，不访问网络。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

SKILL_NAME = "personal-project-development"
IGNORED_PARTS = {".git", "__pycache__"}


class Report:
    def __init__(self) -> None:
        self.items: list[dict[str, str]] = []

    def add(self, level: str, message: str) -> None:
        self.items.append({"level": level, "message": message})

    def ok(self, message: str) -> None:
        self.add("ok", message)

    def info(self, message: str) -> None:
        self.add("info", message)

    def skip(self, message: str) -> None:
        self.add("skip", message)

    def fail(self, message: str) -> None:
        self.add("fail", message)

    @property
    def failures(self) -> int:
        return sum(1 for i in self.items if i["level"] == "fail")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return data.replace(b"\r\n", b"\n")


def collect_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_PARTS for part in path.parts):
            continue
        if path.suffix == ".pyc":
            continue
        files.append(path)
    return sorted(files)


def read_frontmatter(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        return {}
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def resolve_config_path(base_dir: Path, value: str | os.PathLike[str]) -> Path:
    expanded = os.path.expanduser(os.path.expandvars(str(value)))
    path = Path(expanded)
    if not path.is_absolute():
        path = base_dir / path
    return path.resolve()


def json_pointer_get(data: object, pointer: str) -> object:
    if pointer in ("", "/"):
        return data
    if not pointer.startswith("/"):
        raise ValueError(f"JSON pointer 必须以 / 开头：{pointer!r}")
    current = data
    for raw_token in pointer.split("/")[1:]:
        token = raw_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, list):
            current = current[int(token)]
        elif isinstance(current, dict):
            current = current[token]
        else:
            raise KeyError(f"无法在 {type(current).__name__} 上访问 {token!r}")
    return current


def compare_tree(
    src_root: Path,
    dst_root: Path,
    report: Report,
    label: str,
    normalize_text: bool = False,
) -> None:
    if not dst_root.is_dir():
        report.skip(f"{label}：目录不存在，跳过（{dst_root}）")
        return

    src_files = collect_files(src_root)
    dst_files = collect_files(dst_root)
    src_map = {p.relative_to(src_root).as_posix(): p for p in src_files}
    dst_map = {p.relative_to(dst_root).as_posix(): p for p in dst_files}

    missing = sorted(set(src_map) - set(dst_map))
    extra = sorted(set(dst_map) - set(src_map))
    if missing:
        report.fail(f"{label}：缺少 {len(missing)} 个文件，例如 {missing[0]}")
    if extra:
        report.fail(f"{label}：多出 {len(extra)} 个文件，例如 {extra[0]}")

    different: list[str] = []
    for rel in sorted(set(src_map) & set(dst_map)):
        src_data = src_map[rel].read_bytes()
        dst_data = dst_map[rel].read_bytes()
        if normalize_text:
            src_data = normalized_bytes(src_map[rel])
            dst_data = normalized_bytes(dst_map[rel])
        if sha256_bytes(src_data) != sha256_bytes(dst_data):
            different.append(rel)

    if different:
        report.fail(
            f"{label}：{len(different)} 个文件内容不同，例如 {different[0]}"
        )
    elif not missing and not extra:
        report.ok(
            f"{label}：{len(src_map)} 个文件一致"
            + ("（文本换行已规范化）" if normalize_text else "")
        )


def check_frontmatter(repo_root: Path, report: Report) -> str | None:
    skill_md = repo_root / "SKILL.md"
    if not skill_md.is_file():
        report.fail(f"缺少 SKILL.md：{skill_md}")
        return None
    data = read_frontmatter(skill_md)
    if not data:
        report.fail("SKILL.md 缺少合法 frontmatter")
        return None
    name = data.get("name", "")
    version = data.get("version", "")
    description = data.get("description", "")
    if name != SKILL_NAME:
        report.fail(f"SKILL.md name 应为 {SKILL_NAME}，实际为 {name!r}")
    else:
        report.ok(f"SKILL.md frontmatter：name={name}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        report.fail(f"SKILL.md version 非 x.y.z：{version!r}")
        return None
    report.ok(f"SKILL.md frontmatter：version={version}")
    if not description:
        report.fail("SKILL.md description 为空")
    return version


def check_version_sources(
    repo_root: Path, workspace_root: Path, version: str, report: Report
) -> None:
    def expect_version(label: str, found: str | None) -> None:
        if found is None:
            report.fail(f"{label}：找不到版本字段")
        elif found != version:
            report.fail(f"{label}：版本 {found} 与 SKILL.md {version} 不一致")
        else:
            report.ok(f"{label}：版本 {found}")

    readme = repo_root / "README.md"
    if readme.is_file():
        m = re.search(
            r"当前版本\s*[:：]\s*([0-9]+(?:\.[0-9]+){2})",
            readme.read_text(encoding="utf-8"),
        )
        expect_version("README.md", m.group(1) if m else None)
    else:
        report.fail("缺少 README.md")

    changelog = repo_root / "CHANGELOG.md"
    if changelog.is_file():
        m = re.search(
            r"^##\s+([0-9]+\.[0-9]+\.[0-9]+)\s+—",
            changelog.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        expect_version("CHANGELOG.md 最新版本", m.group(1) if m else None)
    else:
        report.fail("缺少 CHANGELOG.md")

    checker = repo_root / "assets" / "templates" / "15_文档结构检查脚本.py"
    if checker.is_file():
        m = re.search(
            r'TEMPLATE_VERSION\s*=\s*["\']([^"\']+)["\']',
            checker.read_text(encoding="utf-8"),
        )
        expect_version("15_文档结构检查脚本.py TEMPLATE_VERSION", m.group(1) if m else None)
    else:
        report.fail("缺少 15_文档结构检查脚本.py")

    plugin_json = (
        workspace_root / "zcode-package" / SKILL_NAME / ".zcode-plugin" / "plugin.json"
    )
    if plugin_json.is_file():
        try:
            data = read_json(plugin_json)
            expect_version("zcode-package plugin.json", data.get("version"))
        except json.JSONDecodeError as exc:
            report.fail(f"zcode-package plugin.json 解析失败：{exc}")
    else:
        report.skip(f"未找到发布插件清单，跳过：{plugin_json}")

    marketplace = workspace_root / "marketplace.json"
    if marketplace.is_file():
        try:
            data = read_json(marketplace)
            plugins = data.get("plugins", [])
            entry = next(
                (p for p in plugins if isinstance(p, dict) and p.get("name") == SKILL_NAME),
                None,
            )
            expect_version(
                "marketplace.json",
                entry.get("version") if isinstance(entry, dict) else None,
            )
        except json.JSONDecodeError as exc:
            report.fail(f"marketplace.json 解析失败：{exc}")
    else:
        report.skip(f"未找到 marketplace.json，跳过：{marketplace}")


def check_release_snapshots(
    repo_root: Path, workspace_root: Path, report: Report
) -> None:
    package_skill = (
        workspace_root
        / "zcode-package"
        / SKILL_NAME
        / "skills"
        / SKILL_NAME
    )
    if package_skill.is_dir():
        compare_tree(repo_root, package_skill, report, "zcode-package 副本")
    else:
        report.skip(f"未找到 zcode-package 副本，跳过：{package_skill}")

    zip_path = workspace_root / "personal-project-development.zip"
    if not zip_path.is_file():
        report.skip(f"未找到发布 zip，跳过：{zip_path}")
        return

    expected = {
        f"{SKILL_NAME}/{p.relative_to(repo_root).as_posix()}": p
        for p in collect_files(repo_root)
    }
    try:
        with zipfile.ZipFile(zip_path) as zf:
            actual_names = {n for n in zf.namelist() if not n.endswith("/")}
            missing = sorted(set(expected) - actual_names)
            extra = sorted(actual_names - set(expected))
            different: list[str] = []
            for name in sorted(set(expected) & actual_names):
                if sha256_bytes(expected[name].read_bytes()) != sha256_bytes(zf.read(name)):
                    different.append(name)
            if missing or extra or different:
                report.fail(
                    f"发布 zip 不一致：缺少 {len(missing)}，多出 {len(extra)}，内容不同 {len(different)}"
                )
            else:
                report.ok(f"发布 zip：{len(expected)} 个文件逐字节一致")
    except zipfile.BadZipFile as exc:
        report.fail(f"发布 zip 无法读取：{exc}")


def check_harnesses(
    repo_root: Path,
    workspace_root: Path,
    version: str,
    config_path: Path,
    report: Report,
) -> None:
    """按通用配置检查本地 harness；不在核心代码中写死任何 harness 或本机路径。"""
    if not config_path.is_file():
        report.fail(f"harness 配置文件不存在：{config_path}")
        return
    try:
        config = read_json(config_path)
    except json.JSONDecodeError as exc:
        report.fail(f"harness 配置解析失败：{exc}")
        return

    harnesses = config.get("harnesses", [])
    if not isinstance(harnesses, list) or not harnesses:
        report.fail("harness 配置必须包含非空 harnesses 数组")
        return

    base_dir = config_path.parent
    for index, entry in enumerate(harnesses, start=1):
        if not isinstance(entry, dict):
            report.fail(f"harnesses[{index}] 必须是对象")
            continue
        name = str(entry.get("name") or f"harness-{index}")
        skill_value = entry.get("skillPath")
        if not isinstance(skill_value, str) or not skill_value.strip():
            report.fail(f"harness {name}：缺少 skillPath")
            continue
        skill_path = resolve_config_path(base_dir, skill_value)
        fm = read_frontmatter(skill_path / "SKILL.md")
        installed_version = fm.get("version")
        if installed_version != version:
            report.fail(
                f"harness {name}：安装版本 {installed_version!r} 与 {version} 不一致"
            )
        else:
            report.ok(f"harness {name}：版本 {version}")
        if entry.get("compareFiles", True):
            compare_tree(
                repo_root,
                skill_path,
                report,
                f"harness {name} 安装副本",
                normalize_text=True,
            )

        checks = entry.get("checks", [])
        if not isinstance(checks, list):
            report.fail(f"harness {name}：checks 必须是数组")
            continue
        for check_index, check in enumerate(checks, start=1):
            if not isinstance(check, dict):
                report.fail(f"harness {name} checks[{check_index}] 必须是对象")
                continue
            label = str(check.get("label") or f"check-{check_index}")
            raw_path = check.get("path")
            if not isinstance(raw_path, str) or not raw_path.strip():
                report.fail(f"harness {name} / {label}：缺少 path")
                continue
            data_path = resolve_config_path(base_dir, raw_path)
            if not data_path.is_file():
                report.fail(f"harness {name} / {label}：文件不存在 {data_path}")
                continue
            try:
                payload = read_json(data_path)
                pointer = str(check.get("pointer", ""))
                actual = json_pointer_get(payload, pointer)
            except (json.JSONDecodeError, KeyError, IndexError, ValueError) as exc:
                report.fail(f"harness {name} / {label}：读取 {pointer!r} 失败：{exc}")
                continue

            recognized = False
            ok = True
            if "equals" in check:
                recognized = True
                expected = check["equals"]
                if actual != expected:
                    ok = False
                    report.fail(
                        f"harness {name} / {label}：实际 {actual!r}，期望 {expected!r}"
                    )
            if check.get("equalsWorkspace") is True:
                recognized = True
                try:
                    actual_path = resolve_config_path(base_dir, str(actual))
                    expected_path = workspace_root.resolve()
                    if actual_path != expected_path:
                        ok = False
                        report.fail(
                            f"harness {name} / {label}：路径 {actual_path} 不指向当前工作区 {expected_path}"
                        )
                except OSError as exc:
                    ok = False
                    report.fail(f"harness {name} / {label}：路径无法解析：{exc}")
            if check.get("equalsSkillVersion") is True:
                recognized = True
                if actual != version:
                    ok = False
                    report.fail(
                        f"harness {name} / {label}：版本 {actual!r} 与 {version} 不一致"
                    )
            if not recognized:
                report.fail(
                    f"harness {name} / {label}：至少需要 equals、equalsWorkspace 或 equalsSkillVersion 之一"
                )
            elif ok:
                report.ok(f"harness {name} / {label}：通过")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="校验 Skill 版本、发布快照与可选的本地 harness 安装副本（只读）"
    )
    parser.add_argument(
        "--check-harnesses",
        action="store_true",
        help="启用本地 harness 检查；必须同时提供 --harness-config",
    )
    parser.add_argument(
        "--harness-config",
        help="通用 harness 检查配置 JSON 路径；提供后自动启用 harness 检查",
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    workspace_root = repo_root.parent
    report = Report()

    version = check_frontmatter(repo_root, report)
    if version:
        check_version_sources(repo_root, workspace_root, version, report)
        check_release_snapshots(repo_root, workspace_root, report)

    harness_config: Path | None = None
    if args.harness_config:
        harness_config = resolve_config_path(Path.cwd(), args.harness_config)
    elif args.check_harnesses:
        report.fail("--check-harnesses 需要同时提供 --harness-config PATH")

    if version and harness_config:
        check_harnesses(repo_root, workspace_root, version, harness_config, report)

    if args.json:
        print(
            json.dumps(
                {
                    "repo": str(repo_root),
                    "version": version,
                    "failures": report.failures,
                    "harnesses_checked": bool(harness_config),
                    "items": report.items,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for item in report.items:
            print(f"[{item['level'].upper():4}] {item['message']}")
        print(f"\n合计：{report.failures} 个失败项")

    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())
