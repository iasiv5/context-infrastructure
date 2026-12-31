"""check_repo_health.py 的单元测试：只用标准库，unittest 直接跑。

    python -m unittest discover -s tools/tests -p test_*.py -v

模式不要加引号：cmd.exe 会把引号当成模式的一部分，结果是 0 个测试却显示通过。
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check_repo_health.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("check_repo_health", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


health = _load_module()


class RoutingPathsTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "contexts" / "blog" / "content").mkdir(parents=True)
        (self.root / "rules").mkdir()

    def check(self, text: str) -> tuple[bool, list[str]]:
        (self.root / "AGENTS.md").write_text(text, encoding="utf-8")
        return health.check_routing_paths(self.root, (Path("AGENTS.md"),))

    def test_existing_paths_pass(self) -> None:
        ok, lines = self.check("成稿在 `contexts/blog/content/`，规则在 `rules/`，命令 `python3 tools/x.py`")
        self.assertTrue(ok, lines)
        # tools/ 在假仓库里不存在，首段不是仓库根条目的路径不查，所以是 2 个
        self.assertIn("2 个内联路径", lines[-1])

    def test_missing_path_is_reported_with_line_number(self) -> None:
        ok, lines = self.check("第一行\n\n路由到 `contexts/zpd/` 和 `contexts/blog/nope.md`\n")
        self.assertFalse(ok)
        self.assertEqual(sum(line.startswith("AGENTS.md:3:") for line in lines), 2)
        self.assertTrue(any("-> contexts/zpd/" in line for line in lines), lines)

    def test_placeholders_comments_and_foreign_paths_are_skipped(self) -> None:
        text = (
            "`adhoc_jobs/<project>/`、`contexts/ai_sessions/<source>/`、`contexts/blog/*.md`\n"
            "<!-- 示例：`contexts/blog/ghost/` -->\n"
            "相对链接 `../rules/x.md`，家目录 `~/.claude/skills`，"
            "别的仓 `src/v0/reflector.py`，URL `http://example.com.cn:3129`\n"
        )
        ok, lines = self.check(text)
        self.assertTrue(ok, lines)

    def test_gitignored_path_may_be_absent(self) -> None:
        """嵌套子仓、缓存、overlay 被 .gitignore 排除，只存在于部分机器，缺失不是死链。"""
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / ".gitignore").write_text("adhoc_jobs/nested/\n", encoding="utf-8")
        (self.root / "adhoc_jobs").mkdir()
        ok, lines = self.check("子仓 `adhoc_jobs/nested/`，死链 `adhoc_jobs/missing/`")
        self.assertFalse(ok)
        self.assertEqual(len(lines), 2, lines)
        self.assertIn("adhoc_jobs/missing/", lines[0])
        self.assertIn("1 个被 .gitignore 排除", lines[1])
        # 被排除的路径存在时照常通过，也不再单独提起
        (self.root / "adhoc_jobs" / "missing").mkdir()
        ok, lines = self.check("子仓 `adhoc_jobs/nested/`，目录 `adhoc_jobs/missing/`")
        self.assertTrue(ok, lines)
        self.assertIn("全部存在", lines[-1])

    def test_wrong_case_is_reported_on_every_filesystem(self) -> None:
        """Windows / macOS 的文件系统不区分大小写，exists() 会放行；写错大小写的路径到 Linux 上才是死链。"""
        (self.root / "rules" / "WORKSPACE.md").write_text("x", encoding="utf-8")
        (self.root / "rules" / "x.md").write_text("x", encoding="utf-8")
        ok, lines = self.check("首段也查 `RULES/x.md`；文件 `Rules/WORKSPACE.md`；目录 `CONTEXTS/blog/content/`")
        self.assertFalse(ok)
        self.assertEqual(
            lines[:3],
            [
                "AGENTS.md:1: 大小写不一致 -> RULES/x.md（实际是 rules/x.md）",
                "AGENTS.md:1: 大小写不一致 -> Rules/WORKSPACE.md（实际是 rules/WORKSPACE.md）",
                "AGENTS.md:1: 大小写不一致 -> CONTEXTS/blog/content/（实际是 contexts/blog/content/）",
            ],
            lines,
        )

    def test_locate_path_prefers_the_exact_name(self) -> None:
        # Linux 上可以同时有 contexts 与 Contexts 两个目录。用假的目录列表测，三个系统结果一致；
        # key 用 posix 字符串而不是 Path：WindowsPath 的相等比较不区分大小写，两个 key 会互相覆盖
        root = Path("/repo")
        tree = {
            "/repo": ["contexts", "Contexts"],
            "/repo/contexts": ["b.md"],
            "/repo/Contexts": ["a.md"],
        }

        def names_of(directory: Path) -> list[str]:
            return tree.get(directory.as_posix(), [])

        self.assertEqual(health.locate_path(root, "Contexts/a.md", names_of), (True, None))
        self.assertEqual(health.locate_path(root, "contexts/b.md", names_of), (True, None))
        self.assertEqual(health.locate_path(root, "contexts/a.md", names_of), (True, "Contexts/a.md"))
        self.assertEqual(health.locate_path(root, "contexts/c.md", names_of), (False, None))
        self.assertEqual(health.locate_path(root, "contexts/b.md/x", names_of), (False, None))
        self.assertEqual(health.locate_path(root, "contexts/B.md", names_of), (True, "contexts/b.md"))
        self.assertEqual(health.locate_path(root, "Contexts/A.md", names_of), (True, "Contexts/a.md"))
        self.assertEqual(health.locate_path(root, "CONTEXTS/A.MD", names_of), (True, "Contexts/a.md"))

    def test_missing_doc_is_reported(self) -> None:
        ok, lines = health.check_routing_paths(self.root, (Path("AGENTS.md"), Path("rules/NOPE.md")))
        self.assertFalse(ok)
        self.assertTrue(any("rules/NOPE.md" in line for line in lines), lines)


class EncodingTest(unittest.TestCase):
    """解码与输出不依赖系统代码页：中文 Windows 默认 GBK，英文 Windows 是 cp1252。"""

    def test_subprocess_output_is_decoded_as_utf8(self) -> None:
        code = "import sys; sys.stdout.buffer.write('中文路径'.encode('utf-8'))"
        result = health.run(sys.executable, "-c", code)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "中文路径")

    def test_bare_conflict_markers_are_found_with_crlf(self) -> None:
        # Windows 按 autocrlf 检出后行尾是 CRLF；只按 \n 切行时每行末尾留着 \r
        lines = "正文\r\n<<<<<<<\r\nours\r\n=======\r\ntheirs\r\n>>>>>>>\r\n".split("\n")
        flagged = [i for i, line in enumerate(lines, 1) if health.CONFLICT_HARD.search(line)]
        self.assertEqual(flagged, [2, 6])

    def test_short_or_glued_markers_are_not_flagged(self) -> None:
        for line in ("<<< x", "<<<8 eight\r", "<<<<<<<glued\r", "正文 >>>>>>> tail"):
            self.assertIsNone(health.CONFLICT_HARD.search(line), line)


class SyncAnchorTest(unittest.TestCase):
    """临时 git 仓库：iasi 先合过一次 main（旧锚点），之后 main 又领先两个提交。"""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self._cwd = os.getcwd()
        self.addCleanup(os.chdir, self._cwd)
        os.chdir(self.repo)
        # 屏蔽全局与系统 git 配置：签名、全局 hooks、模板目录都不该影响测试仓库。
        # 不用 os.devnull：Windows 上它是 nul，git 对它的处理没有把握，空文件两边都稳。
        global_config = self.repo / "empty.gitconfig"
        global_config.write_text("", encoding="utf-8")
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=str(global_config),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="test",
            GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="test",
            GIT_COMMITTER_EMAIL="test@example.com",
        )
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.commit("base.txt")
        self.git("checkout", "-q", "-b", "iasi")
        self.commit("fork-only.txt")
        self.git("checkout", "-q", "main")
        self.commit("main-1.txt")
        self.git("checkout", "-q", "iasi")
        self.git("merge", "-q", "--no-edit", "main")  # 上一次同步的 merge commit
        self.old_merge = "HEAD"
        self.git("checkout", "-q", "main")
        self.commit("main-2.txt")
        self.commit("main-3.txt")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("checkout", "-q", "iasi")

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], check=True, capture_output=True, text=True, env=self.env)
        return result.stdout.strip()

    def commit(self, name: str) -> None:
        (self.repo / name).write_text(name, encoding="utf-8")
        self.git("add", name)
        self.git("commit", "-q", "-m", name)

    def set_anchor(self, rev: str) -> None:
        sha = self.git("rev-parse", "--short=7", rev)
        observations = self.repo / health.OBSERVATIONS
        observations.parent.mkdir(parents=True, exist_ok=True)
        observations.write_text(f"下次增量起点锚定 `{sha}`\n", encoding="utf-8")

    def test_pending_upstream_is_not_lag(self) -> None:
        self.set_anchor(self.old_merge)
        ok, lines = health.check_sync_anchor(self.repo, post_sync=False)
        self.assertTrue(ok, lines)
        self.assertIn("2 个待同步，0 个已合入未记账", lines[-1])
        ok, lines = health.check_sync_anchor(self.repo, post_sync=True)
        self.assertFalse(ok)

    def test_merged_but_unrecorded_is_flagged(self) -> None:
        self.set_anchor(self.old_merge)
        self.git("merge", "-q", "--no-edit", "main")
        ok, lines = health.check_sync_anchor(self.repo, post_sync=False)
        self.assertFalse(ok)
        self.assertTrue(any("记账滞后" in line and "2 个提交" in line for line in lines), lines)

    def test_recorded_anchor_passes(self) -> None:
        self.git("merge", "-q", "--no-edit", "main")
        self.set_anchor("HEAD")
        ok, lines = health.check_sync_anchor(self.repo, post_sync=False)
        self.assertTrue(ok, lines)
        ok, lines = health.check_sync_anchor(self.repo, post_sync=True)
        self.assertTrue(ok, lines)

    def test_anchor_outside_current_branch_is_reported(self) -> None:
        self.set_anchor("main")
        ok, lines = health.check_sync_anchor(self.repo, post_sync=False)
        self.assertFalse(ok)
        self.assertTrue(any("不可达当前分支 HEAD" in line for line in lines), lines)


if __name__ == "__main__":
    unittest.main()
