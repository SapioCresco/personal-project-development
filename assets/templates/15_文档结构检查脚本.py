#!/usr/bin/env python3
"""文档结构检查脚本（可选）

用途：在项目根目录执行，检查这套流程要求的关键文档是否存在、变更方案字段是否完整、
实施计划是否回指变更方案、进行中的方案是否长期未归档、流程状态与方案状态是否一致、
文档是否存在明显膨胀或本地死链，以及规则文本是否被多处置顶。

用法：

    python scripts/check_docs.py                 # 检查当前目录，默认"标准"配置
    python scripts/check_docs.py <项目根目录>     # 检查指定目录
    python scripts/check_docs.py --config 轻量    # 轻量 / 标准 / 完整
    python scripts/check_docs.py --json          # 以 JSON 输出
    python scripts/check_docs.py --phrases       # 额外扫描疑似重复定义的短语
    python scripts/check_docs.py --no-links      # 跳过本地相对链接检查

退出码：0 = 无 error 级问题；1 = 存在 error 级问题。

边界说明：
- 本脚本只做结构检查，不判断内容是否正确，也不修改任何文件。
- 项目规则文件支持 `PROJECT_RULES.md` 或客户端约定名 `CLAUDE.md` / `AGENTS.md` 三选一；三者均缺失报 error，同时存在多份时给 warning 提示只保留一份正文。
- 小节检查以标题行为准：只在正文里提到某个小节名称，不算存在。
- 小节标题接受同义写法（例如「评审意见」/「评审记录」），避免因命名习惯误报。
- 实施计划的分步小节（验证方式 / 完成标准 / 停止条件）缺失只提示：格式允许因地制宜，
  真实项目常用「批次 + 表格」结构。缺失「CHG 回指」才是硬错误。
- 归档方案（`docs/plans/archive/`）是历史记录，只校验编号唯一性与文件名格式，不做内容追溯检查；可选大型主题地图（`MAP-*.md`）不按 CHG 字段校验。
- 未启用 `memory-bank/` 时，实施计划按模板 11 顶部声明落地为 `docs/plans/active/IMP-*.md`，执行与记忆库实施计划相同的检查（CHG 回指为硬错误，分步小节结构仅提示）。
- `docs/domain-rules.md`、`docs/glossary.md` 这类条件性文档缺失只提示，不告警。
- 文档体量、滚动窗口条目数、记忆库反超正式文档与本地死链检查均只输出 warning / info，不阻断旧项目。
- 短语重复扫描默认关闭：真实项目中「唯一真相源」等词会合法地出现在多份文档里，噪声偏高。
- 允许误报。它是提醒工具，不替代人工核对，也不构成门禁本身。
- 流程状态与方案状态不一致、模板版本落后只给提示（warning / info），不阻断旧项目。
- 模板版本检查依赖脚本自身版本：只有项目更新了脚本，或从新版 Skill 运行本脚本时才有效。

实测参考（真实项目 已脱敏项目，完整档）：error 0；修正按字面判定的误报后，
告警仅剩「进度文档缺少当前阶段字段」1 条（迁移提示）。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import unquote

MARKDOWN = "*.md"

# 文档要求：(相对路径, 最低配置档, 是否必需)
# 配置档顺序：轻量 < 标准 < 完整
LEVELS = ["轻量", "标准", "完整"]

# 项目级规则文件允许的落地名（三选一，正文只能有一个来源；见 01 顶部与 10 §2）
RULE_FILE_ALIASES = ("PROJECT_RULES.md", "CLAUDE.md", "AGENTS.md")

REQUIRED = [
    ("README.md", "轻量", True),
    ("docs/requirements.md", "轻量", True),
    ("docs/architecture.md", "轻量", True),
    ("records/progress.md", "轻量", True),
    ("docs/tech-stack.md", "标准", True),
    ("docs/acceptance.md", "标准", True),
    ("records/CHANGELOG.md", "标准", True),
    ("records/evidence", "标准", True),
    ("docs/domain-rules.md", "标准", False),
    ("docs/glossary.md", "标准", False),
    ("docs/plans/active", "轻量", True),
    ("docs/plans/archive", "轻量", True),
    ("docs/decisions", "完整", True),
    ("docs/contracts", "完整", True),
    ("docs/operations.md", "完整", True),
]

OPTIONAL_DOC_HINTS = {
    "docs/domain-rules.md": "存在口径类规则时建议建立",
    "docs/glossary.md": "出现需要统一的领域术语时建议建立",
}

CHG_FIELDS = ["变更编号", "标题", "状态", "风险等级"]
# 每个必需小节给一组可接受的同义标题：真实项目常按自己的习惯命名
# （实测：项目把评审节写成「§0.1 评审记录」，只认「评审意见」会误报）
CHG_NEEDED_SECTIONS = [
    (["验收标准"], True),
    (["风险"], True),
    (["回滚"], False),
    (["评审意见", "评审记录"], False),
    (["实施记录"], False),
]

# 规则文本应只出现在一处；这些短语出现次数 > 1 即提示
DUPLICATE_PHRASES = ["唯一真相源", "只能拆解", "以正式文档为准"]

# 「当前阶段」的合法取值（定义处：09_进度与变更日志模板.md §A）
STAGES = ["空闲", "编制中", "待评审", "待授权", "实施中", "待验收", "待收口", "已归档", "已暂停"]
# 处于这些阶段时，必须登记「当前方案」
STAGES_NEEDING_PLAN = {"编制中", "待评审", "待授权", "实施中", "待验收", "待收口"}

# CHG / IMP 头部的合法状态（定义处：09_进度与变更日志模板.md §C）
PLAN_STATES = ["草案", "待批准", "实施中", "待验收", "待收口", "已完成", "已暂停", "已废弃"]

# 流程阶段 → 允许的方案/实施计划状态（定义处：SKILL.md「阶段判定与推进」）
STAGE_TO_PLAN_STATES = {
    "编制中": {"草案"},
    "待评审": {"草案"},
    "待授权": {"待批准"},
    "实施中": {"实施中"},
    "待验收": {"待验收"},
    "待收口": {"待收口"},
    "已归档": {"已完成", "已废弃"},
    "已暂停": {"已暂停"},
}

# 当前 Skill 的模板版本；项目 progress.md 的「流程模板版本」落后时提示
TEMPLATE_VERSION = "1.7.0"

SECRET_PATTERN = re.compile(
    r'(?i)\b(api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*["\']?[A-Za-z0-9_\-]{12,}'
)

ACTIVE_STALE_DAYS = 45

# 文档防膨胀软阈值（仅 warning / info，不阻断旧项目）
PROGRESS_MAX_LINES = 300
PROGRESS_MAX_BYTES = 30_000
PROGRESS_MAX_ENTRIES = 20
RULES_MAX_LINES = 300
RULES_MAX_BYTES = 25_000
MEMORY_BANK_MAX_LINES = 200
MEMORY_BANK_MAX_BYTES = 20_000
ARCH_INFO_LINES = 600
ARCH_INFO_BYTES = 60_000

MEMORY_BANK_OFFICIAL_MAP = {
    "project-requirements.md": "docs/requirements.md",
    "tech-stack.md": "docs/tech-stack.md",
    "architecture.md": "docs/architecture.md",
    "progress.md": "records/progress.md",
}

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
LINK_PLACEHOLDER_MARKERS = ("{", "}", "<", ">", "*", "...", "YYYY", "NNN", "X.Y")


class Result:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, level: str, message: str, path: str = "") -> None:
        self.items.append({"level": level, "message": message, "path": path})

    def error(self, message: str, path: str = "") -> None:
        self.add("error", message, path)

    def warn(self, message: str, path: str = "") -> None:
        self.add("warning", message, path)

    def info(self, message: str, path: str = "") -> None:
        self.add("info", message, path)

    @property
    def errors(self) -> int:
        return sum(1 for i in self.items if i["level"] == "error")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def has_heading(text: str, keyword: str) -> bool:
    """判断是否存在包含该关键词的标题行。

    只认标题行，避免正文里提到"验收标准"这类词就把缺失的小节掩盖掉（假阴性）。
    """
    return re.search(
        rf"^#{{1,6}}\s*[^\n]*{re.escape(keyword)}", text, re.MULTILINE
    ) is not None


def check_required_docs(root: Path, config: str, res: Result) -> None:
    existing_rules = [name for name in RULE_FILE_ALIASES if (root / name).is_file()]
    if not existing_rules:
        res.error(
            "缺少项目规则文档：PROJECT_RULES.md（或客户端约定名 CLAUDE.md / AGENTS.md）",
            "PROJECT_RULES.md",
        )
    elif len(existing_rules) > 1:
        res.warn(
            f"同时存在多份项目规则候选文件（{'、'.join(existing_rules)}）；"
            "规则正文只能有一个来源，避免维护两份",
            ", ".join(existing_rules),
        )

    allowed = LEVELS.index(config)
    for rel, min_level, required in REQUIRED:
        if LEVELS.index(min_level) > allowed:
            continue
        path = root / rel
        if path.exists():
            continue
        if required:
            res.error(f"缺少文档：{rel}", rel)
        else:
            # 条件性文档是否需要无法自动判断，因此只提示不告警，避免不需要它们的项目被持续打扰
            hint = OPTIONAL_DOC_HINTS.get(rel, "按需建立")
            res.info(f"缺少可选文档：{rel}（{hint}）", rel)


def parse_chg_date(name: str) -> date | None:
    m = re.search(r"CHG-(\d{4})(\d{2})(\d{2})-(\d+)", name)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def find_plan_files(root: Path) -> list[Path]:
    """返回当前生效的 CHG 与 IMP 文件：active 方案 + 记忆库实施计划。"""
    paths: list[Path] = []
    active_dir = root / "docs" / "plans" / "active"
    if active_dir.is_dir():
        paths += sorted(active_dir.glob("CHG-*.md"))
        paths += sorted(active_dir.glob("IMP-*.md"))
    mb_plan = root / "memory-bank" / "implementation-plan.md"
    if mb_plan.is_file():
        paths.append(mb_plan)
    return paths


def parse_plan_state(text: str) -> str | None:
    """读取方案/实施计划头部的「状态」字段。"""
    m = re.search(r"^\s*状态\s*[:：]\s*([^\s|，,。]*)", text, re.MULTILINE)
    if not m:
        m = re.search(r"^\s*当前状态\s*[:：]\s*([^\s|，,。]*)", text, re.MULTILINE)
    return m.group(1) if m else None


def check_change_plans(root: Path, res: Result) -> tuple[int, int]:
    active_dir = root / "docs" / "plans" / "active"
    archive_dir = root / "docs" / "plans" / "archive"
    seen: dict[str, str] = {}
    active_count = 0
    archive_count = 0

    for plans_dir, is_active in ((active_dir, True), (archive_dir, False)):
        if not plans_dir.is_dir():
            continue
        for path in sorted(plans_dir.glob(f"CHG-*{MARKDOWN[1:]}")):
            rel = path.relative_to(root).as_posix()
            if is_active:
                active_count += 1
            else:
                archive_count += 1

            # 归档方案是历史记录，不做内容追溯检查：只保留编号唯一性与文件名格式校验。
            # 否则按旧版模板编写的历史方案，会因缺少后来新增的小节而被反复告警。
            if is_active:
                text = read_text(path)

                for field in CHG_FIELDS:
                    if not re.search(rf"{field}\s*[:：]", text):
                        res.error(f"方案缺少头部字段「{field}」", rel)

                m = re.search(r"风险等级\s*[:：]\s*(L[1-4])", text)
                if not m:
                    res.warn(
                        "风险等级未填写 L1–L4（定义见 PROJECT_RULES.md §4.1）", rel
                    )

                state = parse_plan_state(text)
                if state and state not in PLAN_STATES:
                    res.warn(
                        f"方案头部状态「{state}」不在合法取值内（{' / '.join(PLAN_STATES)}）",
                        rel,
                    )

                for keywords, required in CHG_NEEDED_SECTIONS:
                    if not any(has_heading(text, k) for k in keywords):
                        names = " / ".join(keywords)
                        (res.error if required else res.warn)(
                            f"方案缺少「{names}」小节标题", rel
                        )

            chg_date = parse_chg_date(path.name)
            if chg_date is None:
                res.warn("方案文件名未使用 CHG-YYYYMMDD-NNN 格式", rel)
            elif is_active:
                age = (date.today() - chg_date).days
                if age > ACTIVE_STALE_DAYS:
                    res.warn(
                        f"方案在 active/ 中已 {age} 天，确认是否需要归档到 archive/",
                        rel,
                    )

            m = re.search(r"CHG-\d{8}-\d+", path.name)
            if m:
                key = m.group(0)
                if key in seen:
                    res.error(f"方案编号重复：{key}（另一处：{seen[key]}）", rel)
                else:
                    seen[key] = rel
    return active_count, archive_count


def check_impl_plan(root: Path, res: Result) -> None:
    candidates = list(root.glob("memory-bank/implementation-plan.md"))
    # 未启用记忆库时，实施计划按模板 11 顶部声明落地为 docs/plans/active/IMP-*.md
    plans_active = root / "docs" / "plans" / "active"
    if plans_active.is_dir():
        candidates += list(plans_active.glob("IMP-*.md"))
    candidates += list(root.glob("**/implementation-plan.md"))
    seen: set[Path] = set()
    for path in candidates:
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        if "CHG-" not in text:
            res.error("实施计划未回指任何 CHG 变更方案，或未登记当前无进行中计划", rel)
        if "memory-bank" in rel or "/plans/active/" in rel:
            # 实施计划允许因地制宜：真实项目常用"批次 + 表格"而非模板 11 的分步小节，
            # 因此这里只提示、不告警。
            missing = [
                m
                for m in ("验证方式", "完成标准", "停止条件")
                if not has_heading(text, m)
            ]
            if missing:
                res.info(
                    "实施计划未采用模板 11 的分步小节结构（未见："
                    + " / ".join(missing)
                    + "）；若为本项目自定义的合法结构可忽略",
                    rel,
                )


def check_progress_state(root: Path, res: Result) -> None:
    """检查进度文档的「流程状态」：字段存在、取值合法、与 active 方案一致。"""
    path = root / "records" / "progress.md"
    if not path.is_file():
        return
    rel = path.relative_to(root).as_posix()
    text = read_text(path)

    m = re.search(r"当前阶段\s*[:：]\s*([^\s|，,。]*)", text)
    if not m or not m.group(1):
        res.warn(
            "进度文档缺少「当前阶段」字段（取值定义见 09_进度与变更日志模板.md §A）", rel
        )
        return
    stage = m.group(1)
    if stage not in STAGES:
        res.error(
            f"「当前阶段」取值不合法：{stage}（合法取值：{' / '.join(STAGES)}）", rel
        )
        return

    pm = re.search(r"当前方案\s*[:：]\s*([^\s|，,。]*)", text)
    current = pm.group(1) if pm and pm.group(1) else ""

    if stage in STAGES_NEEDING_PLAN and not current.startswith("CHG-"):
        res.warn(f"「当前阶段」为 {stage}，但未登记「当前方案」编号", rel)
        return

    if current.startswith("CHG-"):
        active_dir = root / "docs" / "plans" / "active"
        if active_dir.is_dir():
            names = [p.name for p in active_dir.glob("CHG-*.md")]
            if not any(n.startswith(current) for n in names):
                res.warn(
                    f"「当前方案」{current} 不在 docs/plans/active/ 中，"
                    f"确认是否应更新阶段或归档方案",
                    rel,
                )

    check_stage_matches_plans(root, stage, current, res, rel)
    check_template_version(text, res, rel)


def check_stage_matches_plans(
    root: Path, stage: str, current: str, res: Result, progress_rel: str
) -> None:
    """流程阶段与当前 CHG/IMP 的头部状态应落在映射表内。"""
    allowed = STAGE_TO_PLAN_STATES.get(stage)
    if not allowed:
        return
    targets: list[Path] = []
    if current.startswith("CHG-"):
        active_dir = root / "docs" / "plans" / "active"
        if active_dir.is_dir():
            targets += [
                p for p in sorted(active_dir.glob("CHG-*.md")) if p.name.startswith(current)
            ]
    if stage in {"编制中", "待评审", "待授权", "实施中", "待验收", "待收口"}:
        for path in find_plan_files(root):
            if not path.name.startswith("IMP-"):
                continue
            if current.startswith("CHG-") and current not in read_text(path):
                continue
            targets.append(path)
    for path in targets:
        state = parse_plan_state(read_text(path))
        if not state:
            continue
        rel = path.relative_to(root).as_posix()
        if state not in allowed:
            res.warn(
                f"流程阶段「{stage}」与 {rel} 的头部状态「{state}」不一致"
                f"（应为 {' / '.join(sorted(allowed))}；映射见 SKILL.md「阶段判定与推进」）",
                progress_rel,
            )


def check_template_version(text: str, res: Result, rel: str) -> None:
    """项目 progress.md 的「流程模板版本」落后或缺失时提示。"""
    m = re.search(r"流程模板版本\s*[:：]\s*([0-9]+(?:\.[0-9]+){1,2})", text)
    if not m:
        res.info(
            f"进度文档缺少「流程模板版本」（当前模板版本 {TEMPLATE_VERSION}；见 09 §A）",
            rel,
        )
        return
    version = m.group(1)
    if version != TEMPLATE_VERSION:
        try:
            older = tuple(int(x) for x in version.split(".")) < tuple(
                int(x) for x in TEMPLATE_VERSION.split(".")
            )
        except ValueError:
            older = True
        if older:
            res.info(
                f"流程模板版本 {version} 落后于当前模板 {TEMPLATE_VERSION}，"
                f"迁移步骤见 CHANGELOG 对应版本的「模板迁移」节",
                rel,
            )
        else:
            res.info(
                f"流程模板版本 {version} 高于本脚本内置版本 {TEMPLATE_VERSION}，"
                f"请更新检查脚本",
                rel,
            )


def check_duplicates(root: Path, res: Result) -> None:
    hits: dict[str, list[str]] = {p: [] for p in DUPLICATE_PHRASES}
    for path in sorted(root.rglob(MARKDOWN)):
        if any(part in {".git", "node_modules", ".venv"} for part in path.parts):
            continue
        try:
            text = read_text(path)
        except OSError:
            continue
        for phrase in DUPLICATE_PHRASES:
            if phrase in text:
                hits[phrase].append(path.relative_to(root).as_posix())
    for phrase, files in hits.items():
        if len(files) > 1:
            res.info(
                f"「{phrase}」出现在 {len(files)} 个文件中。请逐个确认是定义还是引用："
                f"只允许一处定义，其余应写为引用（归属表见 08_文档管理与SSOT规范.md §8）",
                ", ".join(files),
            )


def file_metrics(path: Path) -> tuple[int, int]:
    try:
        data = path.read_bytes()
    except OSError:
        return 0, 0
    lines = len(data.decode("utf-8", errors="replace").splitlines())
    return lines, len(data)


def count_progress_entries(text: str) -> int:
    """统计进度文档「最近变更索引 / 变更记录 / 变更历史」节的条目数。

    兼容旧格式（### 标题）与新格式（表格行）。若存在 ### 条目则按 ### 计数，
    避免把条目内部的子表格重复算入。
    """
    m = re.search(
        r"^##\s*(?:最近变更索引|变更记录|变更历史)[^\n]*\n(.*?)(?=^##\s+|\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not m:
        return 0

    body = m.group(1)
    in_fence = False
    h3_count = 0
    table_rows = 0
    after_separator = False

    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("### "):
            h3_count += 1
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            if re.match(r"^\|\s*:?-{2,}", stripped):
                after_separator = True
                continue
            if after_separator:
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if any(cells) and not any("YYYY-MM-DD" in c for c in cells):
                    table_rows += 1
        elif stripped == "":
            after_separator = False

    return h3_count if h3_count > 0 else table_rows


def check_doc_bloat(root: Path, res: Result) -> None:
    """文档防膨胀软检查（仅 warning / info，不阻断旧项目）。"""
    progress_path = root / "records" / "progress.md"
    if progress_path.is_file():
        rel = progress_path.relative_to(root).as_posix()
        lines, size = file_metrics(progress_path)
        if lines > PROGRESS_MAX_LINES or size > PROGRESS_MAX_BYTES:
            res.warn(
                f"进度文档偏长（{lines} 行 / {size} 字节，建议 ≤ {PROGRESS_MAX_LINES} 行且 ≤ {PROGRESS_MAX_BYTES // 1000} KB）；"
                "请按 09 §A 保持滚动窗口并移出或归档旧条目",
                rel,
            )
        entries = count_progress_entries(read_text(progress_path))
        if entries > PROGRESS_MAX_ENTRIES:
            res.warn(
                f"进度文档变更索引过多（{entries} 条，软上限 {PROGRESS_MAX_ENTRIES} 条）；"
                "建议移出旧条目或按季/月归档到 records/archive/",
                rel,
            )

    for name in RULE_FILE_ALIASES:
        rule_path = root / name
        if not rule_path.is_file():
            continue
        lines, size = file_metrics(rule_path)
        if lines > RULES_MAX_LINES or size > RULES_MAX_BYTES:
            res.warn(
                f"常驻规则文件偏长（{lines} 行 / {size} 字节，建议 ≤ {RULES_MAX_LINES} 行且 ≤ {RULES_MAX_BYTES // 1000} KB）；"
                "按 01 §7 优先将机械性约束转为自动检查并淘汰旧条款",
                name,
            )

    mb_dir = root / "memory-bank"
    if mb_dir.is_dir():
        for path in sorted(mb_dir.glob(MARKDOWN)):
            rel = path.relative_to(root).as_posix()
            lines, size = file_metrics(path)
            if lines > MEMORY_BANK_MAX_LINES or size > MEMORY_BANK_MAX_BYTES:
                res.warn(
                    f"记忆库文件偏长（{lines} 行 / {size} 字节，建议 ≤ {MEMORY_BANK_MAX_LINES} 行且 ≤ {MEMORY_BANK_MAX_BYTES // 1000} KB）；"
                    "记忆库只存摘要，请裁剪或评估停用",
                    rel,
                )
            official_rel = MEMORY_BANK_OFFICIAL_MAP.get(path.name)
            if official_rel:
                official_path = root / official_rel
                if official_path.is_file():
                    _, official_size = file_metrics(official_path)
                    if official_size > 0 and size > official_size:
                        res.warn(
                            f"记忆库摘要体量（{size} 字节）大于对应正式文档 {official_rel}（{official_size} 字节），"
                            "违背只存摘要定位",
                            rel,
                        )

    arch_path = root / "docs" / "architecture.md"
    if arch_path.is_file():
        rel = arch_path.relative_to(root).as_posix()
        lines, size = file_metrics(arch_path)
        if lines > ARCH_INFO_LINES or size > ARCH_INFO_BYTES:
            res.info(
                f"架构文档较长（{lines} 行 / {size} 字节）；请确认本文件只保留现状快照，未按方案编号追加历史流水",
                rel,
            )


def check_broken_links(root: Path, res: Result) -> None:
    """检查核心活跃文档中的本地相对 Markdown 链接是否指向不存在的文件。"""
    targets: list[Path] = []
    for name in ("README.md", *RULE_FILE_ALIASES):
        p = root / name
        if p.is_file():
            targets.append(p)
    for folder in ("docs", "records", "memory-bank"):
        base = root / folder
        if not base.is_dir():
            continue
        for p in sorted(base.rglob(MARKDOWN)):
            rel_parts = p.relative_to(root).parts
            # 跳过历史归档目录，避免旧文档噪声
            if "archive" in rel_parts:
                continue
            targets.append(p)

    for path in targets:
        rel = path.relative_to(root).as_posix()
        in_fence = False
        for lineno, line in enumerate(read_text(path).splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            clean_line = re.sub(r"`[^`]*`", "", line)
            for match in MD_LINK_RE.finditer(clean_line):
                raw = match.group(1).strip()
                if not raw:
                    continue
                target = raw.split()[0]
                if re.match(r"^(?:https?://|mailto:|tel:|data:|file://|#)", target, re.I):
                    continue
                target = target.split("#", 1)[0].split("?", 1)[0].strip()
                if not target:
                    continue
                if any(marker in target for marker in LINK_PLACEHOLDER_MARKERS):
                    continue
                decoded = unquote(target)
                if decoded.startswith("/"):
                    candidate_rel = root / decoded.lstrip("/")
                    exists = candidate_rel.exists()
                else:
                    exists = (path.parent / decoded).exists() or (root / decoded).exists()
                if not exists:
                    res.warn(f"失效的相对链接：{target}（第 {lineno} 行）", rel)


def check_secrets(root: Path, res: Result) -> None:
    for path in sorted(root.rglob(MARKDOWN)):
        if any(part in {".git", "node_modules", ".venv"} for part in path.parts):
            continue
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(read_text(path).splitlines(), start=1):
            if SECRET_PATTERN.search(line):
                res.warn(f"疑似凭据或密钥出现在文档中（第 {lineno} 行）", rel)


def main() -> int:
    parser = argparse.ArgumentParser(description="文档结构检查（只读）")
    parser.add_argument("root", nargs="?", default=".", help="项目根目录")
    parser.add_argument("--config", choices=LEVELS, default="标准", help="初始化配置档")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    parser.add_argument(
        "--phrases",
        action="store_true",
        help="额外扫描疑似重复定义的短语（真实项目中噪声较高，默认关闭）",
    )
    parser.add_argument(
        "--no-links",
        action="store_true",
        help="跳过活跃文档中的本地相对链接检查",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"目录不存在：{root}", file=sys.stderr)
        return 1

    res = Result()
    check_required_docs(root, args.config, res)
    active_count, archive_count = check_change_plans(root, res)
    check_impl_plan(root, res)
    check_progress_state(root, res)
    check_doc_bloat(root, res)
    if not args.no_links:
        check_broken_links(root, res)
    if args.phrases:
        check_duplicates(root, res)
    check_secrets(root, res)

    res.info(f"检查目录：{root}，配置档：{args.config}")
    res.info(f"变更方案：active {active_count} 份，archive {archive_count} 份")

    errors = [i for i in res.items if i["level"] == "error"]
    warnings = [i for i in res.items if i["level"] == "warning"]
    infos = [i for i in res.items if i["level"] == "info"]

    if args.json:
        print(
            json.dumps(
                {
                    "root": str(root),
                    "config": args.config,
                    "errors": errors,
                    "warnings": warnings,
                    "infos": infos,
                    "checked_at": datetime.now().isoformat(timespec="seconds"),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for level, bucket in (("error", errors), ("warning", warnings), ("info", infos)):
            for item in bucket:
                location = f" [{item['path']}]" if item["path"] else ""
                print(f"{level.upper():<8}{item['message']}{location}")
        print(f"\n合计：error {len(errors)}，warning {len(warnings)}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
