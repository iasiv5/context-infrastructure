"""tools/heartbeat_hook.sh 的单元测试：Copilot CLI 在 macOS / Linux 上走的分支。

    python -m unittest discover -s tools/tests -p test_*.py -v

需要 bash，Windows 上跳过。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
SCRIPT = TOOLS / "heartbeat_hook.sh"
V0 = TOOLS.parent / "periodic_jobs" / "ai_heartbeat" / "src" / "v0"
STALE = datetime.now(timezone.utc) - timedelta(days=30)


def _state(last_success: datetime, prompted_on: str | None) -> dict:
    stamp = last_success.isoformat()
    task = {
        "last_success_at": stamp,
        "last_attempt_at": stamp,
        "last_status": "success",
        "last_target_date": last_success.date().isoformat(),
        "last_error": None,
        "last_prompted_on": prompted_on,
    }
    return {"version": 1, "observer": dict(task), "reflector": dict(task)}


@unittest.skipIf(
    sys.platform == "win32" or not shutil.which("bash"),
    "需要 bash：Copilot CLI 只在 macOS / Linux 上走这个分支",
)
class HeartbeatHookTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "tools").mkdir()
        v0 = self.root / "periodic_jobs" / "ai_heartbeat" / "src" / "v0"
        v0.mkdir(parents=True)
        shutil.copy(SCRIPT, self.root / "tools" / "heartbeat_hook.sh")
        for name in ("heartbeat_preflight.py", "heartbeat_state.py"):
            shutil.copy(V0 / name, v0 / name)
        self.state = self.root / "periodic_jobs" / "ai_heartbeat" / "state" / "heartbeat_status.json"

    def write_state(self, state: dict) -> None:
        self.state.parent.mkdir(parents=True, exist_ok=True)
        self.state.write_text(json.dumps(state), encoding="utf-8")

    def run_hook(self, env: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["bash", str(self.root / "tools" / "heartbeat_hook.sh")],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            cwd=cwd,
        )

    def assert_reminder(self, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.isascii(), result.stdout)
        message = json.loads(result.stdout)["additionalContext"]
        self.assertIn("AI Heartbeat 会前提醒", message)
        self.assertIn("/ai-heartbeat", message)

    def test_no_state_file_means_no_output(self) -> None:
        """全新克隆、CI、Copilot 云端沙箱：没有状态文件就不提醒。"""
        result = self.run_hook()
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)

    def test_due_tasks_produce_ascii_json_reminder(self) -> None:
        self.write_state(_state(STALE, None))
        # 从与仓库无关的目录调用：脚本自己定位仓库根
        self.assert_reminder(self.run_hook(cwd=Path(tempfile.gettempdir())))

    def test_fresh_state_means_no_output(self) -> None:
        now = datetime.now(timezone.utc)
        self.write_state(_state(now, now.date().isoformat()))
        result = self.run_hook()
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)

    def test_broken_interpreter_first_on_path_is_skipped(self) -> None:
        """Windows 自带的 python3 商店占位程序有输出、退出码 9009，不能被选中，输出也不能外泄。"""
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        stub = bin_dir / "python3"
        stub.write_text(
            "#!/bin/sh\n"
            "echo 'Python was not found; run without arguments to install from the Microsoft Store.'\n"
            "exit 9009\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        # 后备解释器：模拟仓库自带 .venv 的机器。没有它，占位程序挡住 python3 之后
        # 脚本会按设计静默退出，就测不到「跳过坏解释器、继续找下一个」这条链
        venv_bin = self.root / ".venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "python").symlink_to(sys.executable)
        self.write_state(_state(STALE, None))
        env = dict(os.environ, PATH=f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}")
        self.assert_reminder(self.run_hook(env=env))
        self.assertNotIn("Microsoft Store", self.run_hook(env=env).stdout)


if __name__ == "__main__":
    unittest.main()
