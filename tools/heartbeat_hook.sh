#!/usr/bin/env bash
# AI Heartbeat 会话启动提醒的 bash 分支：GitHub Copilot CLI 在 macOS / Linux 上执行。
# 本机有状态文件、且 observer / reflector 到期时，输出宿主消费的 JSON：
#   {"additionalContext": "<提醒文字>"}
# 其余情况不输出，也不修改 prompted 状态。
# Windows 不走这里：宿主执行 hook 清单里的 command（PowerShell 弹窗）。
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE="$REPO_ROOT/periodic_jobs/ai_heartbeat/state/heartbeat_status.json"
PREFLIGHT="$REPO_ROOT/periodic_jobs/ai_heartbeat/src/v0/heartbeat_preflight.py"

# 状态文件是 gitignored 的：全新克隆、CI、Copilot 云端沙箱里都没有，那里不需要提醒
[ -f "$STATE" ] || exit 0

# 逐个真正执行一次版本检查来挑解释器：Windows 自带的 python3 商店占位程序、
# 坏掉的 python 都会在这里被跳过，探针的输出不外泄
PY=""
for candidate in python3 python "$REPO_ROOT/.venv/bin/python"; do
  if command -v "$candidate" >/dev/null 2>&1 \
    && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    PY="$candidate"
    break
  fi
done
[ -n "$PY" ] || exit 0

# PYTHONUTF8=1：子进程的读写固定 UTF-8，不受这一端 locale 影响
message="$(PYTHONUTF8=1 "$PY" "$PREFLIGHT" --hook-mode --state-path "$STATE" </dev/null 2>/dev/null || true)"
[ -n "$message" ] || exit 0

# json.dumps 默认 ensure_ascii：输出纯 ASCII 的 JSON，宿主解码时不依赖任何代码页
printf '%s' "$message" | PYTHONUTF8=1 "$PY" -c 'import json, sys; print(json.dumps({"additionalContext": sys.stdin.read()}))'
