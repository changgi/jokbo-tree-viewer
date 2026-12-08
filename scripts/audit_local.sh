#!/usr/bin/env bash
# 로컬 정적 서버를 띄우고 design-17 감사를 같은 호출에서 돌린다.
# (작업 환경은 호출마다 프로세스가 남지 않으므로 서버와 감사를 한 번에 실행한다)
# 사용법: bash scripts/audit_local.sh [포트] [출력폴더] [--fail-on-gate]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PORT="${1:-8131}"
OUT="${2:-$ROOT/reports/d17}"
shift 2 2>/dev/null || true

python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT" >"$ROOT/reports/server.log" 2>&1 &
SERVER_PID=$!
trap 'kill $SERVER_PID 2>/dev/null || true' EXIT

for _ in $(seq 1 40); do
  if curl -sS -o /dev/null "http://127.0.0.1:$PORT/index.html"; then break; fi
  sleep 0.25
done

python3 /workspace/scripts/design_17_audit.py "http://127.0.0.1:$PORT/index.html" \
  --out-dir "$OUT" --shots "$@"
