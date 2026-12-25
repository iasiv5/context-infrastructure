#!/usr/bin/env bash
# 给流丹派一个独立上下文的子代理：没有工具，只看得到显式传入的文件。
# 用法：run_subagent.sh <角色> <结果目录> <指令文件> [材料文件...]
# 角色：writer（起草）、factcheck（事实核查）、coldread（盲冷读）、stylecheck（风格保真盲评）
# 模型配置集中放在同目录 subagent_models.conf（以后换主写手或接入新模型只需改该文件）。
# 同名环境变量（WRITER_MODEL / FACTCHECK_MODEL / COLDREAD_MODEL / STYLECHECK_MODEL / ALLOWED_MODELS）
# 优先于配置文件，所有角色解析出的模型均须在 ALLOWED_MODELS 白名单内。
# stylecheck 强制跨模型家族：参照结果目录 runs.tsv 最后一条 writer 记录（无则取解析出的 WRITER_MODEL），
# STYLECHECK_MODEL 留空时自动选白名单里第一个不同家族的模型，显式指定同家族则退出码 2。
# 每次调用在结果目录的 runs.tsv 里加一行：模型、退出码、耗时、峰值内存、token、费用。
set -uo pipefail

role=${1:?用法: run_subagent.sh <角色> <结果目录> <指令文件> [材料文件...]}
outdir=${2:?缺结果目录}
prompt=${3:?缺指令文件}
shift 3

readonly GATE=${HOME}/workspace/01_docs/agent-ops/tools/resource-gate.sh
readonly TIME_BIN=/usr/bin/time
readonly TIMEOUT_S=${ROLE_TIMEOUT:-540}

readonly SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=subagent_model_lib.sh
source "$SCRIPT_DIR/subagent_model_lib.sh"

spec=$(resolve_subagent_model "$role" "$outdir") || exit $?

if [[ ! -x "$TIME_BIN" ]]; then
  echo "缺少 $TIME_BIN，没法计时，未执行：$role" >&2
  exit 2
fi

# pi 会静默跳过空文件，所以这里先拦住。文件名会记进 runs.tsv，不能带制表符或逗号。
inputs=("$prompt" "$@")
names=()
for f in "${inputs[@]}"; do
  if [[ ! -s "$f" ]]; then
    echo "文件不存在或为空：$f" >&2
    exit 2
  fi
  name=$(basename "$f")
  if [[ "$name" == *$'\t'* || "$name" == *,* ]]; then
    echo "文件名里不能有制表符或逗号：$f" >&2
    exit 2
  fi
  names+=("$name")
done
inputs_col=$(IFS=,; echo "${names[*]}")

if [[ -f "$GATE" ]]; then
  if ! bash "$GATE" >/dev/null 2>&1; then
    bash "$GATE" >&2 || true
    echo "资源门禁未过，未执行：$role" >&2
    exit 3
  fi
else
  echo "提示：没找到资源门禁脚本，跳过：$GATE" >&2
fi

mkdir -p "$outdir"
outdir=$(cd "$outdir" && pwd)
n=$(find "$outdir" -maxdepth 1 -name "${role}-[0-9]*.jsonl" | wc -l)
base="$outdir/$role-$((n + 1))"

# 指令文件排第一，材料文件按给定顺序排在后面。
args=()
for f in "${inputs[@]}"; do
  args+=("@$(cd "$(dirname "$f")" && pwd)/$(basename "$f")")
done

# stdin 必须接到 /dev/null：pi 见到不是终端的 stdin 会一直等它结束。
cd "$outdir" || exit 1
"$TIME_BIN" -f '%e %M' -o "$base.time" timeout "$TIMEOUT_S" \
  pi -p --no-session -ne -ns -nc --no-mcp --no-tools --mode json \
  --model "$spec" "${args[@]}" < /dev/null > "$base.jsonl" 2> "$base.err"
code=$?

parse=$(python3 - "$base.jsonl" "$base.md" <<'PY'
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
text = model = thinking = stop = ""
aborted = False
usage = {"input": 0, "output": 0, "cacheRead": 0, "reasoning": 0}
cost = 0.0
try:
    with open(src, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "agent_settled":
                aborted = bool(ev.get("aborted"))
            if ev.get("type") != "message_end":
                continue
            msg = ev.get("message") or {}
            if msg.get("role") != "assistant":
                continue
            u = msg.get("usage") or {}
            for k in usage:
                usage[k] += u.get(k) or 0
            cost += (u.get("cost") or {}).get("total") or 0
            model = msg.get("model") or ""
            thinking = msg.get("thinkingLevel") or ""
            stop = msg.get("stopReason") or ""
            if stop == "stop":
                text = "".join(
                    b.get("text", "")
                    for b in (msg.get("content") or [])
                    if isinstance(b, dict) and b.get("type") == "text"
                )
except OSError:
    pass
with open(dst, "w", encoding="utf-8") as f:
    f.write(text)
cells = [model, thinking, stop, "1" if aborted else "0"]
cells += [str(usage[k]) for k in ("input", "output", "cacheRead", "reasoning")]
cells += [f"{cost:.6f}", str(len(text))]
print("|".join(cells))
PY
)
IFS='|' read -r model thinking stop aborted in_tok out_tok cache_tok reason_tok cost out_chars <<< "$parse"

read -r elapsed peak_kb < <(tail -n 1 "$base.time" 2>/dev/null)
peak_mb=$(( ${peak_kb:-0} / 1024 ))

tsv="$outdir/runs.tsv"
if [[ ! -s "$tsv" ]]; then
  printf 'role\tmodel_spec\tmodel\tthinking\texit\telapsed_s\tpeak_mb\tin_tok\tout_tok\tcache_tok\treason_tok\tcost_usd\tout_chars\tstop\taborted\tfile\tinputs\n' > "$tsv"
fi
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
  "$role" "$spec" "$model" "$thinking" "$code" "$elapsed" "$peak_mb" \
  "$in_tok" "$out_tok" "$cache_tok" "$reason_tok" "$cost" "$out_chars" "$stop" "$aborted" "$base.md" "$inputs_col" \
  | tee -a "$tsv"

if [[ "$code" -eq 0 && -s "$base.md" && "$stop" == "stop" ]]; then
  exit 0
fi
echo "子任务没有正常结束：$role（退出码 $code，stop=$stop，输出 $out_chars 字）。原始输出和报错见 $base.jsonl、$base.err" >&2
exit 1
