#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
B="$HOME/llama.cpp/build/bin/llama-bench"
OUT="${1:-$HOME/bench_$(date +%Y%m%d_%H%M).txt}"
grep -o -E 'i8mm|asimddp|sve2|bf16' /proc/cpuinfo | sort -u | tee "$OUT"
for m in "$HOME"/models/Qwen3-1.7B-*.gguf; do
  echo "== $m" | tee -a "$OUT"
  termux-battery-status | jq -c '{temperature, percentage}' | tee -a "$OUT"
  "$B" -m "$m" -t 2,3,4,6 -p 512 -n 128 -r 2 | tee -a "$OUT"
  sleep 60
done
echo "saved $OUT"
