#!/usr/bin/env python3
"""Minimal deploy, verify, and propose helper for the local Orca writing bot (流丹)."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent
REPO_ROOT = PROJECT_DIR.parents[2]
BOT_SRC_DIR = PROJECT_DIR / "bot"
DEFAULT_BOT_NAME = "流丹"
DEFAULT_AGENT = "claude"

ORCA_DIR = Path(os.path.expanduser("~/.orca"))
RUNTIME_JSON = ORCA_DIR / "orca-runtime.json"
BOTS_ROOT = ORCA_DIR / "bots"
LIVE_VOICE_PROFILE = Path(os.path.expanduser("~/.dsh/guizang-design/voice.md"))
OVERLAY_SRC = REPO_ROOT / "external_skills" / "writing-skill" / "src"

PROPOSE_PURPOSE = (
    "我是流丹（出自飞阁流丹），主人 iasi 基于 context-infrastructure 仓库的专职写作 Bot："
    "写公众号、博客、简报、内部文档与锐评改写，双门禁验收后交付到本地文件。"
    f"首次工作前先读 {BOT_SRC_DIR / 'SOUL.md'}。"
)
PROPOSE_WATCHES = "主人在本机交给我的写作、改稿、锐评、选题和渠道改写委托"
PROPOSE_DOES = (
    "直读仓库规则与语气档案写契约，派隔离 sub-agent 起草、事实核查与盲冷读，"
    "跑 prose lint 与回读密度双门禁并落盘本地 Markdown"
)
PROPOSE_REPORTS = "在 Orca Chat 与 Item 里回报 Brief Gate 审批卡、门禁结果、成稿路径与残余风险，绝不自动外发"


class OrcaRPC:
    def __init__(self) -> None:
        if not RUNTIME_JSON.is_file():
            raise RuntimeError(f"Orca runtime metadata not found: {RUNTIME_JSON}")
        rt = json.loads(RUNTIME_JSON.read_text(encoding="utf-8"))
        self.token = rt["authToken"]
        unix_eps = [t["endpoint"] for t in rt.get("transports", []) if t.get("kind") == "unix"]
        if not unix_eps:
            raise RuntimeError(f"No unix transport found in {RUNTIME_JSON}")
        self.endpoint = unix_eps[0]

    def call(self, method: str, params: dict[str, Any] | None = None, timeout: float = 25.0) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "id": str(uuid.uuid4()),
            "authToken": self.token,
            "method": method,
        }
        if params is not None:
            payload["params"] = params
        raw_req = (json.dumps(payload) + "\n").encode("utf-8")
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect(self.endpoint)
            s.sendall(raw_req)
            buf = b""
            while b"\n" not in buf:
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
        if not buf:
            raise RuntimeError(f"Empty RPC response for {method}")
        return json.loads(buf.split(b"\n", 1)[0].decode("utf-8"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_bot(rpc: OrcaRPC, bot_name: str) -> dict[str, Any] | None:
    resp = rpc.call("bots.list")
    bots = resp.get("result") or resp.get("bots") or []
    if isinstance(bots, dict):
        bots = bots.get("bots") or []
    for b in bots:
        if b.get("name") == bot_name:
            return b
    for b in bots:
        if bot_name in str(b.get("name", "")):
            return b
    return None


def resolve_bot_home(bot: dict[str, Any]) -> Path:
    folder = bot.get("folder") or bot.get("name")
    if not folder:
        raise RuntimeError(f"Bot record missing folder/name: {bot}")
    return BOTS_ROOT / str(folder)


def cmd_propose(args: argparse.Namespace) -> int:
    orca_cli = os.environ.get("ORCA_CLI_COMMAND") or shutil.which("orca-ide") or shutil.which("orca") or "orca"
    cmd = [
        orca_cli,
        "bot",
        "create",
        "--offer",
        "--name",
        args.bot_name,
        "--agent",
        args.agent,
        "--purpose",
        PROPOSE_PURPOSE,
        "--watches",
        PROPOSE_WATCHES,
        "--does",
        PROPOSE_DOES,
        "--reports",
        PROPOSE_REPORTS,
    ]
    if args.dry_run:
        print("DRY RUN:", " ".join(json.dumps(x, ensure_ascii=False) for x in cmd))
        return 0
    return subprocess.run(cmd, check=False).returncode


def cmd_install(args: argparse.Namespace) -> int:
    rpc = OrcaRPC()
    bot = find_bot(rpc, args.bot_name)
    if not bot:
        print(
            f"ERROR: Orca bot '{args.bot_name}' not found. "
            "Accept the creation card in Orca first (or run `propose`).",
            file=sys.stderr,
        )
        return 1

    bot_home = resolve_bot_home(bot)
    print(f"Target bot: {bot.get('name')} (id={bot.get('id')}) -> {bot_home}")
    if not bot_home.is_dir():
        print(f"ERROR: bot home directory does not exist: {bot_home}", file=sys.stderr)
        return 1

    src_soul = BOT_SRC_DIR / "SOUL.md"
    dst_soul = bot_home / "SOUL.md"
    if dst_soul.is_file() and sha256_file(dst_soul) != sha256_file(src_soul):
        ts = dt.datetime.now().strftime("%Y%m%d%H%M%S")
        backup = bot_home / f"SOUL.md.bak.{ts}"
        print(f"  backup SOUL.md -> {backup.name}")
        if not args.dry_run:
            shutil.copy2(dst_soul, backup)
    print("  sync SOUL.md")
    if not args.dry_run:
        shutil.copy2(src_soul, dst_soul)

    src_mem = BOT_SRC_DIR / "MEMORY.md"
    dst_mem = bot_home / "MEMORY.md"
    is_default_stub = (
        dst_mem.is_file()
        and not any(line.lstrip().startswith("- ") for line in dst_mem.read_text(encoding="utf-8").splitlines())
    )
    if args.force_memory or not dst_mem.is_file() or is_default_stub:
        print("  sync MEMORY.md")
        if not args.dry_run:
            shutil.copy2(src_mem, dst_mem)
    else:
        print("  keep existing MEMORY.md (pass --force-memory to overwrite)")

    if args.model or args.effort:
        launch = dict(bot.get("launch") or {})
        options = dict(launch.get("options") or {})
        if args.model:
            launch["model"] = args.model
        if args.effort:
            options["effort"] = args.effort
            launch["options"] = options
        print(f"  update launch config: model={launch.get('model')} effort={options.get('effort')}")
        if not args.dry_run:
            upd = rpc.call("bots.update", {"botId": bot["id"], "updates": {"launch": launch}})
            if upd.get("error") or not upd.get("ok", True):
                print(f"  WARN: bots.update returned error: {upd.get('error') or upd}", file=sys.stderr)
            else:
                after = find_bot(rpc, args.bot_name) or {}
                al = after.get("launch") or {}
                print(
                    f"  verified launch: model={al.get('model')} "
                    f"effort={(al.get('options') or {}).get('effort')}"
                )

    print("Install complete." + (" (dry-run)" if args.dry_run else ""))
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    ok = True
    print(f"=== Check: {args.bot_name} ===")
    print(f"Repo root:  {REPO_ROOT}")
    print(f"Bundle dir: {BOT_SRC_DIR}")

    if OVERLAY_SRC.is_dir():
        print(f"[OK] writing-skill overlay present: {OVERLAY_SRC}")
        env = dict(os.environ)
        env["PYTHONPATH"] = str(OVERLAY_SRC)
        p = subprocess.run(
            [sys.executable, "-m", "writing_skill.external_prose_lint_cli", "--help"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if p.returncode == 0:
            print("[OK] external_prose_lint_cli runnable")
        else:
            ok = False
            print(f"[FAIL] external_prose_lint_cli --help exit={p.returncode}: {p.stderr.strip()}")
    else:
        ok = False
        print(f"[FAIL] writing-skill overlay missing: {OVERLAY_SRC}")

    if LIVE_VOICE_PROFILE.is_file():
        print(f"[OK] live voice profile present: {LIVE_VOICE_PROFILE}")
    else:
        print(f"[WARN] live voice profile missing ({LIVE_VOICE_PROFILE}); fallback to repo backup")

    try:
        rpc = OrcaRPC()
        bot = find_bot(rpc, args.bot_name)
    except Exception as exc:
        print(f"[FAIL] Orca RPC error: {exc}")
        return 1

    if not bot:
        print(f"[PENDING] Orca bot '{args.bot_name}' not created yet (accept card in Orca, then run `install`)")
        return 0

    bot_home = resolve_bot_home(bot)
    launch = bot.get("launch") or {}
    print(
        f"[OK] bot registered: name={bot.get('name')} id={bot.get('id')} "
        f"agent={bot.get('agent')} model={launch.get('model')} "
        f"effort={(launch.get('options') or {}).get('effort')} home={bot_home}"
    )

    src_soul = BOT_SRC_DIR / "SOUL.md"
    dst_soul = bot_home / "SOUL.md"
    if not dst_soul.is_file() or sha256_file(src_soul) != sha256_file(dst_soul):
        ok = False
        print("[DRIFT] SOUL.md differs from repo bundle (run `install` to sync)")
    else:
        print("[OK] SOUL.md in sync with repo bundle")

    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Manage the local Orca writing bot (流丹)")
    p.add_argument("--bot-name", default=DEFAULT_BOT_NAME, help=f"Orca bot name (default: {DEFAULT_BOT_NAME})")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_prop = sub.add_parser("propose", help="Propose bot creation card via `orca bot create --offer`")
    p_prop.add_argument("--agent", default=DEFAULT_AGENT, help=f"Agent runtime (default: {DEFAULT_AGENT})")
    p_prop.add_argument("--dry-run", action="store_true", help="Print command without executing")
    p_prop.set_defaults(func=cmd_propose)

    p_inst = sub.add_parser("install", help="Copy SOUL.md and seed MEMORY.md to bot home")
    p_inst.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    p_inst.add_argument("--force-memory", action="store_true", help="Overwrite existing MEMORY.md")
    p_inst.add_argument("--model", help="Optional launch.model to set via Orca RPC (e.g. glm-5.4)")
    p_inst.add_argument("--effort", help="Optional launch.options.effort (e.g. max, high)")
    p_inst.set_defaults(func=cmd_install)

    p_chk = sub.add_parser("check", help="Verify overlay, lint CLI, bot registration, and SOUL sync")
    p_chk.set_defaults(func=cmd_check)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
