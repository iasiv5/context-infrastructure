#!/usr/bin/env python3
"""Orca Bot Team sync, pre-flight guardrail check, and SQLite failure diagnostics (Windows + POSIX).

Uses Orca's local runtime RPC (Windows named pipe or POSIX Unix socket) for bots.list /
bots.update / bots.groups.list / agentSession.options / agentSession.setOption without
writing directly to Orca SQLite DBs.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
import uuid
from typing import Any


def resolve_orca_dir() -> str:
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        if appdata:
            cand = os.path.join(appdata, "orca")
            if os.path.isdir(cand):
                return cand
    return os.path.expanduser("~/.orca")


def resolve_bots_root() -> str:
    home_bots = os.path.join(os.path.expanduser("~/.orca"), "bots")
    if os.path.isdir(home_bots):
        return home_bots
    return os.path.join(ORCA_DIR, "bots")


ORCA_DIR = resolve_orca_dir()
RUNTIME_JSON = os.path.join(ORCA_DIR, "orca-runtime.json")
BOTS_ROOT = resolve_bots_root()
SESSION_DB = os.path.join(ORCA_DIR, "agent-session-domain.db")
MODEL_CATALOG_DB = os.path.join(ORCA_DIR, "agent-model-catalog.db")
PROFILE_DB = os.path.join(ORCA_DIR, "profiles", "local-default", "profile-state.db")
COPILOT_SETTINGS = os.path.expanduser("~/.copilot/settings.json")

BASE_ROLES = ("zhangdeng", "ligu", "chuanshen", "zhuomu")

SECRET_PATTERNS = (
    ("GitHub token", re.compile(r"\bgh[opsu]_[A-Za-z0-9]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[a-z]-[A-Za-z0-9-]{10,}\b")),
    ("API secret key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    (
        "private IPv4 address",
        re.compile(r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
    ),
)

# Known ACP incompatibility observed on Copilot CLI + Orca
KNOWN_NO_EFFORT_ACP_MODELS = {("copilot", "gpt-6.2-sol")}


class OrcaRPC:
    def __init__(self) -> None:
        if not os.path.isfile(RUNTIME_JSON):
            raise RuntimeError(f"Orca runtime metadata not found: {RUNTIME_JSON}")
        with open(RUNTIME_JSON, "r", encoding="utf-8") as f:
            rt = json.load(f)
        transports = rt.get("transports", [])
        self.token = rt["authToken"]

        if os.name == "nt":
            pipe_eps = [
                t["endpoint"]
                for t in transports
                if t.get("kind") in ("named-pipe", "pipe") or "pipe" in str(t.get("endpoint", "")).lower()
            ]
            if not pipe_eps:
                raise RuntimeError(f"No Windows named-pipe transport found in {RUNTIME_JSON}")
            self.kind = "named-pipe"
            self.endpoint = pipe_eps[0]
        else:
            unix_eps = [t["endpoint"] for t in transports if t.get("kind") == "unix"]
            if not unix_eps:
                raise RuntimeError(f"No unix transport found in {RUNTIME_JSON}")
            self.kind = "unix"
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

        if self.kind == "named-pipe":
            with open(self.endpoint, "r+b", buffering=0) as f:
                f.write(raw_req)
                buf = b""
                while b"\n" not in buf:
                    chunk = f.read(65536)
                    if not chunk:
                        break
                    buf += chunk
        else:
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


def canonical_set_option_fp(session_id: str, key: str, value: str) -> str:
    canon = json.dumps(
        {"fields": {"key": key, "value": value}, "method": "agentSession.setOption", "sessionId": session_id},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def decompress_zstd(raw: bytes) -> bytes | None:
    node_exe = shutil.which("node")
    if node_exe:
        p = subprocess.run(
            [
                node_exe,
                "-e",
                "const zlib=require('zlib');const chunks=[];"
                "process.stdin.on('data',c=>chunks.push(c));"
                "process.stdin.on('end',()=>process.stdout.write(zlib.zstdDecompressSync(Buffer.concat(chunks))));",
            ],
            input=raw,
            capture_output=True,
            check=False,
        )
        if p.returncode == 0:
            return p.stdout
    zstd_exe = shutil.which("zstd")
    if zstd_exe:
        p = subprocess.run([zstd_exe, "-d"], input=raw, capture_output=True, check=False)
        if p.returncode == 0:
            return p.stdout
    return None


def load_catalog_models(agent: str) -> dict[str, list[str]]:
    """Return {model_id: [supported_efforts...]} for the given agent."""
    if not os.path.isfile(MODEL_CATALOG_DB):
        return {}
    models: dict[str, list[str]] = {}
    conn = sqlite3.connect(f"file:{MODEL_CATALOG_DB}?mode=ro", uri=True)
    try:
        for _, val in conn.execute("SELECT key, value FROM rows WHERE key LIKE ?", (f"{agent}%",)):
            if isinstance(val, str) and val.startswith("z1:"):
                raw = base64.b64decode(val[3:])
                dec = decompress_zstd(raw)
                if dec is None:
                    continue
                val = dec.decode("utf-8", errors="replace")
            try:
                data = json.loads(val)
            except Exception:
                continue
            for bucket in ("live", "discovered"):
                sub = data.get(bucket) or {}
                for m in sub.get("models") or []:
                    mid = m.get("id")
                    if mid:
                        effs = [e.get("value") if isinstance(e, dict) else str(e) for e in (m.get("efforts") or [])]
                        if mid not in models or effs:
                            models[mid] = [x for x in effs if x]
    finally:
        conn.close()
    return models


def resolve_repo_id(repo_path: str) -> str:
    norm = os.path.normcase(os.path.realpath(repo_path))
    conn = sqlite3.connect(f"file:{PROFILE_DB}?mode=ro", uri=True)
    try:
        row = conn.execute("SELECT payload FROM profile_state_documents WHERE domain='repos'").fetchone()
    finally:
        conn.close()
    if not row:
        raise RuntimeError(f"No repos domain in {PROFILE_DB}")
    for repo in json.loads(row[0]):
        p = repo.get("path")
        if p and os.path.normcase(os.path.realpath(p)) == norm:
            return repo["id"]
    raise RuntimeError(f"Repository path not registered in Orca repos: {repo_path}")


def get_runtime_fence(session_id: str) -> int | None:
    if not os.path.isfile(SESSION_DB):
        return None
    conn = sqlite3.connect(f"file:{SESSION_DB}?mode=ro", uri=True)
    try:
        row = conn.execute("SELECT record_json FROM agent_session_records WHERE session_id=?", (session_id,)).fetchone()
    finally:
        conn.close()
    if not row:
        return None
    return (json.loads(row[0]).get("lease") or {}).get("runtimeFence")


def set_session_options(rpc: OrcaRPC, session_id: str, model: str | None, effort: str | None) -> tuple[bool, str]:
    fence = get_runtime_fence(session_id)
    if fence is None:
        return False, "session record or runtimeFence not found"
    opt_before = rpc.call("agentSession.options", {"sessionId": session_id})
    cur_before = (opt_before.get("result") or {}).get("current", {})

    updates: list[tuple[str, str]] = []
    if model is not None and cur_before.get("model") != model:
        updates.append(("model", model))
    if effort and effort != "clear" and cur_before.get("effort") != effort:
        updates.append(("effort", effort))

    for k, v in updates:
        op_id = f"{int(time.time() * 1000)}-{uuid.uuid4().hex}"
        res = rpc.call(
            "agentSession.setOption",
            {
                "envelope": {
                    "sessionId": session_id,
                    "clientOperationId": op_id,
                    "expectedRuntimeFence": fence,
                    "payloadFingerprint": canonical_set_option_fp(session_id, k, v),
                },
                "key": k,
                "value": v,
            },
        )
        inner = res.get("result") or {}
        if not res.get("ok") or inner.get("ok") is False:
            return False, f"setOption({k}={v}) refused: {inner.get('refusal') or res.get('error')}"

    opt = rpc.call("agentSession.options", {"sessionId": session_id})
    cur = (opt.get("result") or {}).get("current", {})
    if model is not None and cur.get("model") != model:
        return False, f"readback mismatch: model={cur.get('model')} != {model}"
    if effort is not None and effort != "clear" and cur.get("effort") != effort:
        return False, f"readback mismatch: effort={cur.get('effort')} != {effort}"
    return True, f"model={cur.get('model')}, effort={cur.get('effort')}"


def extract_team_role_and_prefix(bot_name: str) -> tuple[str | None, str | None]:
    for role in BASE_ROLES:
        if bot_name == role:
            return role, ""
        if bot_name.endswith(f"-{role}"):
            return role, bot_name[: -len(role)]
    return None, None


def extract_team_prefix(bot_name: str) -> str | None:
    _, prefix = extract_team_role_and_prefix(bot_name)
    return prefix


def render_soul_template(
    template_dir: str,
    bot_name: str,
    *,
    group_name: str,
    repo_root: str,
    cold_read_model: str = "gemini-4-neon",
    cold_read_effort: str = "medium",
) -> str:
    role, prefix = extract_team_role_and_prefix(bot_name)
    if role is None or prefix is None:
        raise ValueError(f"bot name {bot_name!r} does not match canonical roles {BASE_ROLES}")
    tmpl_path = os.path.join(template_dir, f"{role}.SOUL.md.tmpl")
    if not os.path.isfile(tmpl_path):
        raise FileNotFoundError(f"missing template: {tmpl_path}")
    text = open(tmpl_path, encoding="utf-8").read()
    repo_clean = repo_root.rstrip("\\/")
    replacements = {
        "{{PREFIX}}": prefix,
        "{{GROUP_NAME}}": group_name,
        "{{REPO_ROOT}}": repo_clean,
        "{{REPO_NAME}}": os.path.basename(repo_clean),
        "{{COLD_READ_MODEL}}": cold_read_model,
        "{{COLD_READ_EFFORT}}": cold_read_effort,
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", text)
    if leftover:
        raise ValueError(f"unrendered template placeholders in {bot_name}: {sorted(set(leftover))}")
    return text


def check_soul_hygiene(bot_name: str, soul_text: str) -> list[str]:
    issues: list[str] = []
    prefix = extract_team_prefix(bot_name)
    if prefix is not None:
        for role in BASE_ROLES:
            if prefix:
                bad = re.findall(rf"@(?!{re.escape(prefix)}){re.escape(role)}\b", soul_text)
                if bad:
                    issues.append(f"unprefixed mention {sorted(set(bad))} in {bot_name} (expected @{prefix}{role})")
            else:
                bad = re.findall(rf"@[a-z0-9]+-{re.escape(role)}\b", soul_text)
                if bad:
                    issues.append(f"cross-group mention {sorted(set(bad))} in {bot_name}")
    for label, pat in SECRET_PATTERNS:
        if pat.search(soul_text):
            issues.append(f"disallowed {label} matched in {bot_name}")
    return issues


def collect_bot_sessions(bot_id: str, bot: dict[str, Any], groups: list[dict[str, Any]]) -> list[tuple[str, str]]:
    sessions: list[tuple[str, str]] = []
    if bot.get("chatSessionId"):
        sessions.append(("Home", bot["chatSessionId"]))
    for g in groups:
        gname = g.get("name", "?")
        members = list(g.get("members") or [])
        for th in g.get("threads") or []:
            members.extend(th.get("members") or [])
        seen: set[str] = set()
        for m in members:
            if m.get("botId") == bot_id and m.get("sessionId") and m["sessionId"] not in seen:
                seen.add(m["sessionId"])
                sessions.append((f"Group:{gname}", m["sessionId"]))
    return sessions


def cmd_check(args: argparse.Namespace) -> int:
    rpc = OrcaRPC()
    bots = (rpc.call("bots.list").get("result") or {}).get("bots", [])
    groups = (rpc.call("bots.groups.list").get("result") or {}).get("groups", [])
    copilot_models = load_catalog_models("copilot")
    claude_models = load_catalog_models("claude")

    errors: list[str] = []
    warnings: list[str] = []

    if os.path.isfile(COPILOT_SETTINGS):
        with open(COPILOT_SETTINGS, "r", encoding="utf-8") as f:
            cset = json.load(f)
        def_model = cset.get("model")
        if def_model and copilot_models and def_model not in copilot_models:
            errors.append(
                f"[copilot settings] default model {def_model!r} in {COPILOT_SETTINGS} is not in local Copilot catalog"
            )
        else:
            print(f"OK   copilot settings.json default model = {def_model}")
    else:
        print(f"OK   copilot settings.json not present (uses default)")

    for b in bots:
        name = b["name"]
        agent = b.get("agent")
        launch = b.get("launch") or {}
        model = launch.get("model")
        effort = (launch.get("options") or {}).get("effort")
        catalog = copilot_models if agent == "copilot" else (claude_models if agent == "claude" else {})

        if model and catalog and model not in catalog:
            warnings.append(f"[{name}] launch.model={model!r} not in local {agent} catalog")
        if (agent, model) in KNOWN_NO_EFFORT_ACP_MODELS and effort:
            errors.append(f"[{name}] known ACP pitfall: {agent}/{model} rejects reasoning_effort ({effort!r})")

        folder = b.get("folder") or name
        soul_path = os.path.join(BOTS_ROOT, folder, "SOUL.md")
        mem_path = os.path.join(BOTS_ROOT, folder, "MEMORY.md")
        if os.path.isfile(soul_path):
            soul_text = open(soul_path, encoding="utf-8").read()
            for issue in check_soul_hygiene(name, soul_text):
                errors.append(f"[{name}] SOUL.md: {issue}")
        else:
            warnings.append(f"[{name}] missing SOUL.md at {soul_path}")
        if os.path.isfile(mem_path):
            mem_text = open(mem_path, encoding="utf-8").read()
            for label, pat in SECRET_PATTERNS:
                if pat.search(mem_text):
                    errors.append(f"[{name}] MEMORY.md matched disallowed {label}")

        la = (b.get("lookAround") or {}).get("on")
        tu = (b.get("tidyUp") or {}).get("on")
        if la:
            warnings.append(f"[{name}] lookAround=on (recommended off to avoid idle polling)")
        if tu:
            warnings.append(f"[{name}] tidyUp=on (recommended off to prevent MEMORY.md cross-task bleed)")

        sessions = collect_bot_sessions(b["id"], b, groups)
        drift_notes: list[str] = []
        for label, sid in sessions:
            opt = rpc.call("agentSession.options", {"sessionId": sid})
            cur = (opt.get("result") or {}).get("current", {})
            c_model, c_effort = cur.get("model"), cur.get("effort")
            if (agent, c_model) in KNOWN_NO_EFFORT_ACP_MODELS and c_effort:
                errors.append(f"[{name}] {label} ({sid[:20]}...) has {c_model} + effort={c_effort!r} (ACP rejects)")
            if model and c_model and c_model != model:
                drift_notes.append(f"{label}:model={c_model}!=bot:{model}")
            if effort and c_effort and c_effort != effort:
                drift_notes.append(f"{label}:effort={c_effort}!=bot:{effort}")
        if drift_notes:
            warnings.append(f"[{name}] session drift: {', '.join(drift_notes)}")

        sp = b.get("skillProjects") or []
        print(
            f"BOT  {name:20s} agent={str(agent):8s} model={str(model):16s} effort={str(effort):6s} "
            f"lookAround={str(la):5s} tidyUp={str(tu):5s} skills={len(sp)}"
        )

    if not bots:
        print("INFO no bots registered yet.")
    if warnings:
        print("\nWARNINGS:")
        for w in warnings:
            print(f"  WARN: {w}")
    if errors:
        print("\nERRORS:")
        for e in errors:
            print(f"  ERR : {e}")
        return 1
    print("\nCHECK PASSED (0 errors).")
    return 0


def sync_from_config(args: argparse.Namespace) -> int:
    cfg_path = os.path.abspath(args.config)
    cfg_dir = os.path.dirname(cfg_path)
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    rpc = OrcaRPC()
    bots = (rpc.call("bots.list").get("result") or {}).get("bots", [])
    groups = (rpc.call("bots.groups.list").get("result") or {}).get("groups", [])
    by_name = {b["name"]: b for b in bots}

    group_name = cfg["groupName"]
    repo_root = cfg["repoRoot"]
    template_dir = cfg.get("templateDir", "templates")
    if not os.path.isabs(template_dir):
        template_dir = os.path.join(cfg_dir, template_dir)
    cold_read = cfg.get("coldRead") or {}
    cr_model = cold_read.get("model", "gemini-4-neon")
    cr_effort = cold_read.get("effort", "medium")
    repo_id = resolve_repo_id(repo_root)
    ts = time.strftime("%Y%m%d-%H%M%S")

    bot_specs = cfg.get("bots") or []
    if not bot_specs:
        print("ERROR: config contains no bots", file=sys.stderr)
        return 2

    # Pre-flight validation before writing anything
    plan: list[tuple[dict[str, Any], dict[str, Any], str]] = []
    missing: list[str] = []
    for spec in bot_specs:
        name = spec["name"]
        if name not in by_name:
            missing.append(name)
            continue
        b = by_name[name]
        eff_agent = spec.get("agent") or b.get("agent")
        eff_model = spec.get("model") or (b.get("launch") or {}).get("model")
        eff_effort = None if spec.get("effort") == "clear" else spec.get("effort")
        if (eff_agent, eff_model) in KNOWN_NO_EFFORT_ACP_MODELS and eff_effort and not args.force:
            print(f"ERROR: [{name}] blocked by guardrail: {eff_agent}/{eff_model} rejects effort {eff_effort!r}", file=sys.stderr)
            return 1
        soul_content = render_soul_template(
            template_dir,
            name,
            group_name=group_name,
            repo_root=repo_root,
            cold_read_model=cr_model,
            cold_read_effort=cr_effort,
        )
        issues = check_soul_hygiene(name, soul_content)
        if issues and not args.force:
            print(f"ERROR: SOUL pre-flight failed for {name}: {issues}", file=sys.stderr)
            return 1
        plan.append((b, spec, soul_content))

    if missing:
        print(f"ERROR: bots not yet created in Orca UI: {', '.join(missing)}", file=sys.stderr)
        return 2

    for b, spec, soul_content in plan:
        name = b["name"]
        updates: dict[str, Any] = {}
        if spec.get("agent"):
            updates["agent"] = spec["agent"]
        new_launch: dict[str, Any] = {}
        if spec.get("model"):
            new_launch["model"] = spec["model"]
        opts: dict[str, Any] = {}
        if spec.get("effort") and spec["effort"] != "clear":
            opts["effort"] = spec["effort"]
        if opts:
            new_launch["options"] = opts
        if new_launch:
            updates["launch"] = new_launch
        updates["skillProjects"] = [repo_id]
        updates["lookAround"] = {"on": bool(spec.get("lookAround", False))}
        updates["tidyUp"] = {"on": bool(spec.get("tidyUp", False)), "every": spec.get("tidyEvery", "night")}

        if args.dry_run:
            print(f"[DRY-RUN] {name}: updates={updates}, soul={len(soul_content)} chars")
            continue

        res = rpc.call("bots.update", {"botId": b["id"], "updates": updates})
        if not res.get("ok"):
            print(f"ERROR: bots.update failed for {name}: {res.get('error')}", file=sys.stderr)
            return 1
        b = (res.get("result") or {}).get("bot", b)
        print(
            f"UPDATED {name:16s} agent={b.get('agent')} launch={b.get('launch')} "
            f"lookAround={(b.get('lookAround') or {}).get('on')} tidyUp={(b.get('tidyUp') or {}).get('on')}"
        )

        folder = b.get("folder") or name
        dst_dir = os.path.join(BOTS_ROOT, folder)
        os.makedirs(dst_dir, exist_ok=True)
        dst = os.path.join(dst_dir, "SOUL.md")
        if os.path.isfile(dst):
            shutil.copy2(dst, f"{dst}.bak.{ts}")
        with open(dst, "w", encoding="utf-8") as f:
            f.write(soul_content)
        print(f"SOUL    {name:16s} -> {dst} ({len(soul_content)} chars)")

        if args.sync_sessions:
            for label, sid in collect_bot_sessions(b["id"], b, groups):
                ok, detail = set_session_options(rpc, sid, spec.get("model"), spec.get("effort"))
                print(f"SESSION {name:16s} [{label}] {'OK' if ok else 'FAIL'}: {detail}")
                if not ok:
                    return 1
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    if args.config:
        return sync_from_config(args)

    rpc = OrcaRPC()
    bots = (rpc.call("bots.list").get("result") or {}).get("bots", [])
    groups = (rpc.call("bots.groups.list").get("result") or {}).get("groups", [])
    by_name = {b["name"]: b for b in bots}

    targets: list[dict[str, Any]] = []
    if args.bots:
        for n in [x.strip() for x in args.bots.split(",") if x.strip()]:
            if n not in by_name:
                print(f"ERROR: bot not found: {n}", file=sys.stderr)
                return 2
            targets.append(by_name[n])
    elif args.prefix is not None:
        for b in bots:
            if extract_team_prefix(b["name"]) == args.prefix:
                targets.append(b)
    else:
        print("ERROR: specify --config, --bots, or --prefix", file=sys.stderr)
        return 2

    if not targets:
        print("ERROR: no matching bots found", file=sys.stderr)
        return 2

    repo_id = resolve_repo_id(args.skill_repo) if args.skill_repo else None
    ts = time.strftime("%Y%m%d-%H%M%S")
    rendered_souls: dict[str, str] = {}

    for b in targets:
        eff_agent = args.agent or b.get("agent")
        eff_model = args.model or (b.get("launch") or {}).get("model")
        eff_effort = None if args.effort == "clear" else (args.effort or ((b.get("launch") or {}).get("options") or {}).get("effort"))
        if (eff_agent, eff_model) in KNOWN_NO_EFFORT_ACP_MODELS and eff_effort and not args.force:
            print(f"ERROR: [{b['name']}] blocked by guardrail: {eff_agent}/{eff_model} rejects effort", file=sys.stderr)
            return 1
        if args.template_dir:
            if not (args.group_name and args.repo_root):
                print("ERROR: --template-dir requires --group-name and --repo-root", file=sys.stderr)
                return 2
            soul_content = render_soul_template(
                args.template_dir,
                b["name"],
                group_name=args.group_name,
                repo_root=args.repo_root,
            )
            issues = check_soul_hygiene(b["name"], soul_content)
            if issues and not args.force:
                print(f"ERROR: SOUL pre-flight failed for {b['name']}: {issues}", file=sys.stderr)
                return 1
            rendered_souls[b["name"]] = soul_content

    for b in targets:
        name = b["name"]
        updates: dict[str, Any] = {}
        if args.agent:
            updates["agent"] = args.agent
        if args.model or args.effort:
            cur_launch = dict(b.get("launch") or {})
            model_val = args.model or cur_launch.get("model")
            new_launch: dict[str, Any] = {}
            if model_val:
                new_launch["model"] = model_val
            opts = dict(cur_launch.get("options") or {})
            if args.effort == "clear":
                opts.pop("effort", None)
            elif args.effort:
                opts["effort"] = args.effort
            if opts:
                new_launch["options"] = opts
            updates["launch"] = new_launch
        if repo_id:
            updates["skillProjects"] = [repo_id]
        if args.look_around:
            updates["lookAround"] = {"on": args.look_around == "on"}
        if args.tidy_up:
            updates["tidyUp"] = {"on": args.tidy_up == "on", "every": args.tidy_every}

        if args.dry_run:
            print(f"[DRY-RUN] {name}: updates={updates}, sync_sessions={args.sync_sessions}")
            continue

        if updates:
            res = rpc.call("bots.update", {"botId": b["id"], "updates": updates})
            if not res.get("ok"):
                print(f"ERROR: bots.update failed for {name}: {res.get('error')}", file=sys.stderr)
                return 1
            b = (res.get("result") or {}).get("bot", b)
            print(f"UPDATED {name}: launch={b.get('launch')} lookAround={(b.get('lookAround') or {}).get('on')} tidyUp={(b.get('tidyUp') or {}).get('on')}")

        if name in rendered_souls:
            folder = b.get("folder") or name
            dst = os.path.join(BOTS_ROOT, folder, "SOUL.md")
            if os.path.isfile(dst):
                shutil.copy2(dst, f"{dst}.bak.{ts}")
            with open(dst, "w", encoding="utf-8") as f:
                f.write(rendered_souls[name])
            print(f"SOUL    {name}: -> {dst} ({len(rendered_souls[name])} chars)")

        if args.sync_sessions and (args.model or args.effort):
            for label, sid in collect_bot_sessions(b["id"], b, groups):
                ok, detail = set_session_options(rpc, sid, args.model, args.effort)
                print(f"SESSION {name} [{label}] {'OK' if ok else 'FAIL'}: {detail}")
                if not ok:
                    return 1
    return 0


def cmd_diagnose(args: argparse.Namespace) -> int:
    rpc = OrcaRPC()
    bots = (rpc.call("bots.list").get("result") or {}).get("bots", [])
    groups = (rpc.call("bots.groups.list").get("result") or {}).get("groups", [])
    bot = next((b for b in bots if b["name"] == args.bot), None)
    if not bot:
        print(f"ERROR: bot not found: {args.bot}", file=sys.stderr)
        return 2

    print(f"BOT: {bot['name']} (id={bot['id']}, agent={bot.get('agent')}, launch={bot.get('launch')})")
    sconn = sqlite3.connect(f"file:{SESSION_DB}?mode=ro", uri=True)
    try:
        for label, sid in collect_bot_sessions(bot["id"], bot, groups):
            opt = rpc.call("agentSession.options", {"sessionId": sid})
            cur = (opt.get("result") or {}).get("current", {})
            rec_row = sconn.execute("SELECT record_json FROM agent_session_records WHERE session_id=?", (sid,)).fetchone()
            last_turn = (json.loads(rec_row[0]).get("lastTurn") if rec_row else None) or {}
            print(f"\n--- {label} | {sid} ---")
            print(f"  current : model={cur.get('model')} effort={cur.get('effort')} confirmed={cur.get('confirmed')}")
            print(f"  lastTurn: outcome={last_turn.get('outcome')} prompt={str(last_turn.get('prompt'))[:80]!r}")

            rej_rows = sconn.execute(
                "SELECT message_id, dispatch_state, payload_json FROM journal_submission_attempts "
                "WHERE session_id=? AND dispatch_state!='accepted' ORDER BY submitted_at DESC LIMIT 5",
                (sid,),
            ).fetchall()
            for mid, state, pjson in rej_rows:
                try:
                    reason = json.loads(pjson).get("reason")
                except Exception:
                    reason = str(pjson)[:200]
                print(f"  REJECTED ({state}) {mid}: {reason}")

            err_rows = sconn.execute(
                "SELECT ordinal, payload_json FROM journal_items "
                "WHERE session_id=? AND message_role='assistant' AND payload_json LIKE '%Error:%' "
                "ORDER BY ordinal DESC LIMIT 5",
                (sid,),
            ).fetchall()
            for ordinal, pjson in err_rows:
                print(f"  ERR_ITEM #{ordinal}: {pjson[:260]}")
    finally:
        sconn.close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Orca Writing Bot Team sync, guardrail check, and failure diagnostics")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="Run read-only pre-flight health & guardrail checks across all local bots")

    ps = sub.add_parser("sync", help="Batch-update bots via Orca RPC, sync active sessions, and deploy SOUL.md")
    ps.add_argument("--config", help="Path to team.json manifest for heterogeneous multi-bot sync")
    ps.add_argument("--bots", help="Comma-separated exact bot names")
    ps.add_argument("--prefix", help="Select bots matching name prefix (e.g. ed-)")
    ps.add_argument("--agent", choices=["claude", "copilot"])
    ps.add_argument("--model", help="Target model ID")
    ps.add_argument("--effort", help="Target reasoning effort (low|medium|high|xhigh|max|clear)")
    ps.add_argument("--look-around", choices=["on", "off"])
    ps.add_argument("--tidy-up", choices=["on", "off"])
    ps.add_argument("--tidy-every", choices=["night", "week"], default="night")
    ps.add_argument("--skill-repo", help="Absolute repo path to bind into skillProjects")
    ps.add_argument("--template-dir", help="Directory containing canonical <role>.SOUL.md.tmpl templates")
    ps.add_argument("--group-name", help="Group display name for {{GROUP_NAME}}")
    ps.add_argument("--repo-root", help="Target repo root for {{REPO_ROOT}}/{{REPO_NAME}}")
    ps.add_argument("--sync-sessions", action="store_true", help="Also apply model/effort to live Home & Group sessions")
    ps.add_argument("--dry-run", action="store_true")
    ps.add_argument("--force", action="store_true", help="Override pre-flight guardrails")

    pd = sub.add_parser("diagnose", help="Inspect Orca SQLite session journals for a bot's failures")
    pd.add_argument("bot", help="Exact bot name")
    return p


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    args = build_parser().parse_args()
    if args.cmd == "check":
        return cmd_check(args)
    if args.cmd == "sync":
        return cmd_sync(args)
    if args.cmd == "diagnose":
        return cmd_diagnose(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
