#!/usr/bin/env python3
"""check_repo_health.py — iasi fork 一键机械体检。

覆盖 bestpractice_forked_upstream_sync.md 验收清单中的机械项：

1. tracked .md 无遗留合并冲突标记（<<<<<<< / >>>>>>>；孤立 ======= 视为
   setext 标题不报，与硬标记同文件共存时才计为冲突残留）
2. rules/skills/INDEX.md 相对链接全部可解析
3. 同步基线锚点（OBSERVATIONS.md 最后一个「下次增量起点锚定」）真实存在、
   可达当前分支 HEAD，且没有记账滞后（origin/main 的提交已合入当前分支、
   锚点却停在这些提交之前）；加 --post-sync 时进一步断言 origin/main 零领先
   （仅 merge 落地后立即跑才有意义）
4. 会话必读的路由文档（AGENTS.md / rules/WORKSPACE.md / rules/skills/INDEX.md /
   rules/WRITING_VOICE.md）反引号内的仓库根相对路径真实存在，防改名或删目录
   后留下死链；带占位符（<x>、*、{}）的片段与 HTML 注释里的示例不查；被
   .gitignore 排除的路径缺失不算死链（嵌套子仓、缓存、overlay 只存在于部分
   机器）；路径逐段区分大小写比对，Windows / macOS 上写错大小写到 Linux 才暴露

语义抽查（fork 曾改文件 hunk 级是否重叠）不在脚本能力内，仍须人工。

仅用标准库；无 pip 的机器（DSH Linux 服务器）可直接跑：
    python tools/check_repo_health.py [--post-sync]

Windows 与 Linux 行为一致：子进程输出固定按 UTF-8 解码、标准输出固定 UTF-8，
不依赖系统代码页；冲突标记的行尾容忍 CRLF。
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unicodedata
from collections.abc import Callable
from pathlib import Path

# 行尾容忍 \r：Windows 按 autocrlf 检出后，工作区文件是 CRLF
CONFLICT_HARD = re.compile(r"^<{7}(?: |\r?$)|^>{7}(?: |\r?$)", re.M)
CONFLICT_SEP = re.compile(r"^={7}\s*$", re.M)
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
ANCHOR = re.compile(r"锚定\s+`?([0-9a-f]{7,40})`?")
INDEX_DEFAULT = Path("rules/skills/INDEX.md")
OBSERVATIONS = Path("contexts/memory/OBSERVATIONS.md")
ROUTING_DOCS = (
    Path("AGENTS.md"),
    Path("rules/WORKSPACE.md"),
    Path("rules/skills/INDEX.md"),
    Path("rules/WRITING_VOICE.md"),
)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
INLINE_CODE = re.compile(r"`([^`\n]+)`")
# 仓库根相对路径：至少一个「段/」，末段可为空（目录写法以 / 结尾）；
# 段内排除空白与常见标点，命令字符串里的路径也能单独取出来
INLINE_PATH = re.compile(
    r"(?<![\w.\-])((?:[^\s/`'\"<>|$*{}()\[\]，。；：、]+/)+[^\s/`'\"<>|$*{}()\[\]，。；：、]*)"
)
PLACEHOLDER = re.compile(r"[<>{}*$\\]")


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    # git 的输出（路径、提交号）固定按 UTF-8 解码，不交给 locale 决定：
    # 非 UTF-8 代码页的 Windows 上，中文路径会让默认解码直接抛异常
    return subprocess.run(
        args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd
    )


def git(*args: str, cwd: Path | None = None) -> str:
    r = run("git", *args, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def toplevel() -> Path:
    return Path(git("rev-parse", "--show-toplevel").strip())


def check_conflict_markers(root: Path) -> tuple[bool, list[str]]:
    """Check 1: tracked .md 无遗留冲突标记。"""
    problems: list[str] = []
    scanned = 0
    # -z：非 ASCII 路径不做八进制转义/加引号；cwd=root 保证相对路径基于仓库根
    tracked = git("ls-files", "-z", "--", "*.md", cwd=root).split("\0")
    for rel in filter(None, tracked):
        path = root / rel
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            problems.append(f"{rel}: 读取失败 {exc}")
            continue
        scanned += 1
        hard_lines = [
            f"{rel}:{i}" for i, line in enumerate(text.splitlines(), 1) if CONFLICT_HARD.search(line)
        ]
        if hard_lines:
            problems.extend(hard_lines)
        elif CONFLICT_SEP.search(text):
            problems.append(f"{rel}: 孤立 ======= 且同文件含 <<<<<<< / >>>>>>>，疑似冲突残留")
    detail = f"扫描 {scanned} 个 tracked .md"
    return not problems, problems + ([detail] if not problems else [])


def check_index_links(root: Path, index_rel: Path) -> tuple[bool, list[str]]:
    """Check 2: INDEX.md 相对链接可解析。"""
    index_path = root / index_rel
    if not index_path.is_file():
        return False, [f"INDEX 文件不存在: {index_rel.as_posix()}"]
    index_dir = index_path.parent
    missing: list[str] = []
    total = 0
    for target in MD_LINK.findall(index_path.read_text(encoding="utf-8")):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        total += 1
        resolved = (index_dir / target.split("#", 1)[0]).resolve()
        if not resolved.exists():
            missing.append(f"{index_rel.as_posix()}: 断链 -> {target}")
    detail = f"{total} 个相对链接全部可解析" if not missing else f"{len(missing)} 个断链"
    return not missing, missing + [f"{index_rel.as_posix()}: {detail}"]


def check_sync_anchor(root: Path, post_sync: bool) -> tuple[bool, list[str]]:
    """Check 3: 基线锚点存在、可达 HEAD、无记账滞后；--post-sync 时要求 origin/main 零领先。"""
    obs = root / OBSERVATIONS
    if not obs.is_file():
        return False, [f"{OBSERVATIONS} 不存在，无法提取基线锚点"]
    anchors = ANCHOR.findall(obs.read_text(encoding="utf-8"))
    if not anchors:
        return False, [f"{OBSERVATIONS} 中没有「下次增量起点锚定」记录"]
    anchor = anchors[-1]
    problems: list[str] = []
    verify = run("git", "rev-parse", "--verify", "--quiet", f"{anchor}^{{commit}}")
    if verify.returncode != 0:
        return False, [f"锚点 {anchor} 不是有效提交（检查 {OBSERVATIONS} 末条记录）"]
    # 锚点是 fork 侧的 merge commit，不可能也不需要是 origin/main 的祖先；
    # 正确不变式：锚点可达当前分支 HEAD（防基线记错/记到别的分支）
    is_ancestor = run("git", "merge-base", "--is-ancestor", anchor, "HEAD")
    if is_ancestor.returncode != 0:
        problems.append(f"锚点 {anchor} 不可达当前分支 HEAD（基线记错或不在本分支）")
    try:
        since_anchor = int(git("rev-list", "--count", f"{anchor}..origin/main").strip())
        # 锚点之后、尚未合入当前分支的提交：两次同步之间的正常增量，不是问题
        pending = int(git("rev-list", "--count", f"{anchor}..origin/main", "^HEAD").strip())
    except (RuntimeError, ValueError) as exc:
        return False, [f"无法核对 origin/main 相对锚点 {anchor} 的增量：{exc}"]
    # 已在当前分支里、却晚于锚点的上游提交 = merge 做了但 OBSERVATIONS.md 没记账
    merged_unrecorded = since_anchor - pending
    if merged_unrecorded > 0:
        problems.append(
            f"同步基线记账滞后：origin/main 有 {merged_unrecorded} 个提交已合入当前分支，"
            f"锚点 {anchor} 未推进（补记步骤见 rules/skills/bestpractice_forked_upstream_sync.md）"
        )
    if post_sync and since_anchor != 0:
        problems.append(f"--post-sync：origin/main 领先锚点 {anchor} 共 {since_anchor} 个提交，基线未推进")
    detail = (
        f"锚点 {anchor} 可达当前分支 HEAD，origin/main 领先 {since_anchor}"
        f"（{pending} 个待同步，{merged_unrecorded} 个已合入未记账）"
    )
    return not problems, problems + [detail]


def is_gitignored(root: Path, candidate: str) -> bool:
    """路径是否被 .gitignore 排除。这类路径（嵌套子仓、缓存、overlay）只存在于
    部分机器上，缺失是正常现象。不在 git 仓库里时按「未被排除」处理。"""
    stem = candidate.rstrip("/")
    # 文件与目录两种写法都试：带斜杠的模式只匹配目录
    for name in (stem, stem + "/"):
        if run("git", "check-ignore", "-q", "--", name, cwd=root).returncode == 0:
            return True
    return False


def _same_name(left: str, right: str) -> bool:
    """两个文件名是否等价：只做 NFC 归一，区分大小写（macOS 的文件名是 NFD）。"""
    return unicodedata.normalize("NFC", left) == unicodedata.normalize("NFC", right)


def locate_path(
    root: Path, candidate: str, names_of: Callable[[Path], list[str]]
) -> tuple[bool, str | None]:
    """逐段按原样解析仓库根相对路径，区分大小写。

    返回 (是否存在, 实际写法)。实际写法只在某一段的大小写与文档不一致时给出：
    Windows 和 macOS 的文件系统不区分大小写，exists() 会放行，但同一条路径到
    Linux 上就是死链，所以这里拿目录里的真实名字逐段比对。
    """
    segments = candidate.rstrip("/").split("/")

    def walk(directory: Path, index: int, parts: list[str], mismatch: bool) -> tuple[bool, str | None]:
        if index == len(segments):
            if not mismatch:
                return True, None
            return True, "/".join(parts) + ("/" if candidate.endswith("/") else "")
        segment = segments[index]
        names = names_of(directory)
        folded = unicodedata.normalize("NFC", segment).casefold()
        exact = [name for name in names if _same_name(name, segment)]
        # Linux 上可以同时有只差大小写的两个目录，所以只有大小写不同的同级条目也要逐个试
        others = [
            name
            for name in names
            if name not in exact and unicodedata.normalize("NFC", name).casefold() == folded
        ]
        for name, differs in [(n, False) for n in exact] + [(n, True) for n in others]:
            found, actual = walk(directory / name, index + 1, parts + [name], mismatch or differs)
            if found:
                return found, actual
        return False, None

    return walk(root, 0, [], False)


def check_routing_paths(root: Path, docs: tuple[Path, ...] = ROUTING_DOCS) -> tuple[bool, list[str]]:
    """Check 4: 会话必读文档里反引号内的仓库根相对路径存在，且大小写与磁盘一致。"""
    try:
        root_entries = [entry.name for entry in root.iterdir()]
    except OSError as exc:
        return False, [f"无法列出仓库根目录：{exc}"]
    listings: dict[Path, list[str]] = {root: root_entries}
    top_keys = {unicodedata.normalize("NFC", name).casefold() for name in root_entries}

    def names_of(directory: Path) -> list[str]:
        # 同一个目录一次体检只列一遍；不是目录或读不了时当作空的
        if directory not in listings:
            try:
                listings[directory] = [entry.name for entry in directory.iterdir()]
            except OSError:
                listings[directory] = []
        return listings[directory]

    problems: list[str] = []
    optional = 0
    checked = 0
    for rel in docs:
        shown = rel.as_posix()  # 报告里统一用正斜杠，和文档里的写法一致
        path = root / rel
        if not path.is_file():
            problems.append(f"{shown}: 文件不存在")
            continue
        text = path.read_text(encoding="utf-8")
        # 去掉 HTML 注释但保留行数，注释里的示例路径不算数，行号也要对得上
        text = HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)
        for lineno, line in enumerate(text.splitlines(), 1):
            for code in INLINE_CODE.findall(line):
                # 带占位符的片段是模式而非具体路径（按需生成的目录、命令模板），整段不查
                if PLACEHOLDER.search(code):
                    continue
                for candidate in INLINE_PATH.findall(code):
                    # 首段不是仓库根下的条目：是别的仓库、家目录或 URL 里的路径，管不着。
                    # 这里不区分大小写，首段写错大小写的路径留给下面去报
                    first = unicodedata.normalize("NFC", candidate.split("/", 1)[0]).casefold()
                    if first not in top_keys:
                        continue
                    checked += 1
                    found, actual = locate_path(root, candidate, names_of)
                    if found and actual is None:
                        continue
                    if not found:
                        if is_gitignored(root, candidate):
                            optional += 1
                            continue
                        problems.append(f"{shown}:{lineno}: 路径不存在 -> {candidate}")
                    else:
                        problems.append(f"{shown}:{lineno}: 大小写不一致 -> {candidate}（实际是 {actual}）")
    summary = f"{len(docs)} 份文档中 {checked} 个内联路径"
    detail = summary + (f"，{len(problems)} 处有问题（不存在或大小写不一致）" if problems else "全部存在")
    if optional:
        detail += f"（另有 {optional} 个被 .gitignore 排除的路径本机没有，属正常）"
    return not problems, problems + [detail]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        # 输出固定 UTF-8：被 agent 或 CI 以管道接收时不依赖代码页，也不会因无法编码而中断
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="iasi fork 机械体检（冲突标记 / INDEX 链接 / 同步基线 / 路由文档内联路径）")
    parser.add_argument("--post-sync", action="store_true", help="merge 落地后立即跑：断言 origin/main 零领先于基线锚点")
    parser.add_argument("--index", type=Path, default=INDEX_DEFAULT, help="INDEX.md 路径（默认 rules/skills/INDEX.md）")
    args = parser.parse_args()

    try:
        root = toplevel()
    except RuntimeError as exc:
        print(f"[错误] 不在 git 仓库内：{exc}", file=sys.stderr)
        return 2

    checks = [
        ("冲突标记", check_conflict_markers(root)),
        ("INDEX 链接", check_index_links(root, args.index)),
        ("同步基线锚点", check_sync_anchor(root, args.post_sync)),
        ("路由文档内联路径", check_routing_paths(root)),
    ]

    failed = False
    for i, (name, (ok, lines)) in enumerate(checks, 1):
        status = "PASS" if ok else "FAIL"
        print(f"[{i}/{len(checks)}] {name}: {status}")
        for line in lines:
            print(f"  - {line}")
        failed |= not ok

    if failed:
        print("体检未通过：先解决以上 FAIL 项再提交/推送。")
        return 1
    print("体检通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
