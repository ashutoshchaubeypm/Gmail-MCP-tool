#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/.." && pwd)"

if [[ ! -x "${repo_root}/.venv/bin/python" ]]; then
  echo "Missing .venv. Run ./scripts/setup.sh from the repository root." >&2
  exit 1
fi

cd "${repo_root}"
export PYTHONPATH="${repo_root}"
export GOOGLE_TOKEN_FILE="${GOOGLE_TOKEN_FILE:-${repo_root}/work/google-token.json}"
exec "${repo_root}/.venv/bin/python" -m app.mcp_server
