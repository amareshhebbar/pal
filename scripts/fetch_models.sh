#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
mkdir -p "$HOME/models"
pip install -q -U huggingface_hub
QUANTS="${QUANTS:-Q5_K_M}"
for q in $QUANTS; do
  hf download unsloth/Qwen3-1.7B-GGUF "Qwen3-1.7B-$q.gguf" --local-dir "$HOME/models"
done
if [ "${EMBED:-0}" = "1" ]; then
  hf download Qwen/Qwen3-Embedding-0.6B-GGUF Qwen3-Embedding-0.6B-Q8_0.gguf --local-dir "$HOME/models"
fi
ls -lh "$HOME/models"
