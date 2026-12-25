#!/usr/bin/env bash
# 流丹子代理模型家族判定与角色模型解析函数库（供 run_subagent.sh source 与单元测试使用）。

model_family() {
  local spec="$1"
  local name="${spec##*/}"
  name="${name%%:*}"
  printf '%s\n' "${name%%-*}"
}

is_allowed_model() {
  local target="$1"
  local allowed="$2"
  local m
  [[ -n "$target" ]] || return 1
  for m in $allowed; do
    if [[ "$m" == "$target" ]]; then
      return 0
    fi
  done
  return 1
}

resolve_subagent_model() {
  local role="$1"
  local outdir="${2:-}"
  local conf_path="${3:-}"
  if [[ -z "$conf_path" ]]; then
    local lib_dir
    lib_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
    conf_path="${SUBAGENT_MODELS_CONF:-$lib_dir/subagent_models.conf}"
  fi

  if [[ ! -f "$conf_path" ]]; then
    echo "缺少模型配置文件：$conf_path" >&2
    return 2
  fi

  # 同名环境变量优先于配置文件。
  local env_allowed="${ALLOWED_MODELS-}"
  local env_writer="${WRITER_MODEL-}"
  local env_factcheck="${FACTCHECK_MODEL-}"
  local env_coldread="${COLDREAD_MODEL-}"
  local env_stylecheck_set="${STYLECHECK_MODEL+1}"
  local env_stylecheck="${STYLECHECK_MODEL-}"

  local ALLOWED_MODELS="" WRITER_MODEL="" FACTCHECK_MODEL="" COLDREAD_MODEL="" STYLECHECK_MODEL=""
  # shellcheck disable=SC1090
  source "$conf_path"

  [[ -n "$env_allowed" ]] && ALLOWED_MODELS="$env_allowed"
  [[ -n "$env_writer" ]] && WRITER_MODEL="$env_writer"
  [[ -n "$env_factcheck" ]] && FACTCHECK_MODEL="$env_factcheck"
  [[ -n "$env_coldread" ]] && COLDREAD_MODEL="$env_coldread"
  [[ -n "$env_stylecheck_set" ]] && STYLECHECK_MODEL="$env_stylecheck"

  local spec=""
  case "$role" in
    writer)
      spec="$WRITER_MODEL"
      if ! is_allowed_model "$spec" "$ALLOWED_MODELS"; then
        echo "WRITER_MODEL 不在白名单内：$spec（允许：$ALLOWED_MODELS）" >&2
        return 2
      fi
      ;;
    factcheck)
      spec="$FACTCHECK_MODEL"
      if ! is_allowed_model "$spec" "$ALLOWED_MODELS"; then
        echo "FACTCHECK_MODEL 不在白名单内：$spec（允许：$ALLOWED_MODELS）" >&2
        return 2
      fi
      ;;
    coldread)
      spec="$COLDREAD_MODEL"
      if ! is_allowed_model "$spec" "$ALLOWED_MODELS"; then
        echo "COLDREAD_MODEL 不在白名单内：$spec（允许：$ALLOWED_MODELS）" >&2
        return 2
      fi
      ;;
    stylecheck)
      local last_writer_spec=""
      if [[ -n "$outdir" && -f "$outdir/runs.tsv" ]]; then
        last_writer_spec=$(awk -F'\t' 'NR > 1 && $1 == "writer" && $2 != "" { s = $2 } END { print s }' "$outdir/runs.tsv")
      fi
      local ref_writer_spec="${last_writer_spec:-$WRITER_MODEL}"
      if [[ -z "$ref_writer_spec" ]]; then
        echo "无法确定参照写手模型（runs.tsv 无 writer 记录且 WRITER_MODEL 为空）" >&2
        return 2
      fi
      local writer_fam
      writer_fam=$(model_family "$ref_writer_spec")

      if [[ -z "$STYLECHECK_MODEL" ]]; then
        local m fam
        for m in $ALLOWED_MODELS; do
          fam=$(model_family "$m")
          if [[ "$fam" != "$writer_fam" ]]; then
            spec="$m"
            break
          fi
        done
        if [[ -z "$spec" ]]; then
          echo "ALLOWED_MODELS 中没有与写手（$ref_writer_spec，家族 $writer_fam）不同家族的可用模型" >&2
          return 2
        fi
      else
        spec="$STYLECHECK_MODEL"
        if ! is_allowed_model "$spec" "$ALLOWED_MODELS"; then
          echo "STYLECHECK_MODEL 不在白名单内：$spec（允许：$ALLOWED_MODELS）" >&2
          return 2
        fi
        local sc_fam
        sc_fam=$(model_family "$spec")
        if [[ "$sc_fam" == "$writer_fam" ]]; then
          echo "STYLECHECK_MODEL（$spec，家族 $sc_fam）与写手模型（$ref_writer_spec，家族 $writer_fam）同家族，风格盲评必须跨模型家族" >&2
          return 2
        fi
      fi
      ;;
    *)
      echo "未知角色：$role（可用：writer factcheck coldread stylecheck）" >&2
      return 2
      ;;
  esac

  printf '%s\n' "$spec"
}
