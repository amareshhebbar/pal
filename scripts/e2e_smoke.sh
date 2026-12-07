#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PN_DATA="${PN_DATA:-$(mktemp -d)}"
LLM_PORT="${LLM_PORT:-18080}"
ROUTER_PORT="${ROUTER_PORT:-18000}"
GUARD_PORT="${GUARD_PORT:-17700}"
TMPC="$(mktemp -d)"
cp config/*.yaml config/*.json config/*.md "$TMPC"/
sed -i "s#http://127.0.0.1:8080#http://127.0.0.1:$LLM_PORT#" "$TMPC/failover.yaml"
sed -i "s#router_port: 8000#router_port: $ROUTER_PORT#; s#http://127.0.0.1:8000#http://127.0.0.1:$ROUTER_PORT#; s#http://127.0.0.1:7700#http://127.0.0.1:$GUARD_PORT#" "$TMPC/node.yaml"
sed -i "s#127.0.0.1:7700#127.0.0.1:$GUARD_PORT#" "$TMPC/guardian.json"
export PN_CONF="$TMPC"
echo '{"battery_c": 33, "percent": 70, "plugged": true}' > "$PN_DATA/fake_sensor.json"
pids=()
cleanup() { for p in "${pids[@]}"; do kill "$p" 2>/dev/null || true; done; }
trap cleanup EXIT
GB="${GUARDIAN_BIN:-./bin/guardian}"
if [ -x "$GB" ]; then
  GUARDIAN_FAKE_SENSOR="$PN_DATA/fake_sensor.json" "$GB" -config "$TMPC/guardian.json" > "$PN_DATA/guardian.log" 2>&1 &
  pids+=($!)
fi
FAKE_LLM_PORT=$LLM_PORT python3 -m pnode.dev.fake_llm > "$PN_DATA/fake_llm.log" 2>&1 &
pids+=($!)
python3 -m pnode.cli router > "$PN_DATA/router.log" 2>&1 &
pids+=($!)
for i in $(seq 1 40); do curl -sf "http://127.0.0.1:$ROUTER_PORT/health" >/dev/null && break; sleep 0.5; done
pass=0; fail=0
check() { if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); fi; }
H=$(curl -s "http://127.0.0.1:$ROUTER_PORT/health")
check "router health" '[[ "$H" == *"\"ok\":true"* ]]'
C=$(curl -s -X POST "http://127.0.0.1:$ROUTER_PORT/v1/chat/completions" -H 'Content-Type: application/json' -d '{"model":"arundhati","messages":[{"role":"user","content":"hi"}]}')
check "chat through router" '[[ "$C" == *"fake reply"* ]]'
R=$(curl -s -X POST "http://127.0.0.1:$ROUTER_PORT/codemode/run" -H 'Content-Type: application/json' -d '{"task":"what time is it"}')
check "codemode time" '[[ "$R" == *"\"ok\":true"* && "$R" == *"weekday"* ]]'
R=$(curl -s -X POST "http://127.0.0.1:$ROUTER_PORT/codemode/run" -H 'Content-Type: application/json' -d '{"task":"remember this fact"}')
check "codemode memory write" '[[ "$R" == *"\"ok\":true"* ]]'
if [ -x "$GB" ]; then
  echo '{"battery_c": 47, "percent": 70, "plugged": true}' > "$PN_DATA/fake_sensor.json"
  sleep 7
  S=$(curl -s "http://127.0.0.1:$GUARD_PORT/status")
  check "guardian critical" '[[ "$S" == *"CRITICAL"* ]]'
  C=$(curl -s -X POST "http://127.0.0.1:$ROUTER_PORT/v1/chat/completions" -H 'Content-Type: application/json' -d '{"model":"x","messages":[]}')
  check "router refuses local in CRITICAL" '[[ "$C" == *"error"* ]]'
fi
echo "passed $pass failed $fail (logs in $PN_DATA)"
[ "$fail" -eq 0 ]
