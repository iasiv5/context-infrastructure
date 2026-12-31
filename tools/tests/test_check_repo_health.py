"""check_repo_health.py 的单元测试：只用标准库，unittest 直接跑。

    python3 -m unittest discover -s tools/tests -p 'test_*.py' -v
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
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

    def test_missing_doc_is_reported(self) -> None:
        ok, lines = health.check_routing_paths(self.root, (Path("AGENTS.md"), Path("rules/NOPE.md")))
        self.assertFalse(ok)
        self.assertTrue(any("rules/NOPE.md" in line for line in lines), lines)


class SyncAnchorTest(unittest.TestCase):
    """临时 git 仓库：iasi 先合过一次 main（旧锚点），之后 main 又领先两个提交。"""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self._cwd = os.getcwd()
        self.addCleanup(os.chdir, self._cwd)
        os.chdir(self.repo)
        # 屏蔽全局 git 配置：签名、全局 hooks、模板目录都不该影响测试仓库
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=os.devnull,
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
