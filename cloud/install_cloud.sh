#!/usr/bin/env bash
set -euo pipefail
PN_HOME="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PN_HOME"
sudo apt-get update
sudo apt-get install -y build-essential cmake git python3-pip python3-venv jq curl libcurl4-openssl-dev
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --hostname cloud
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
[ -d "$HOME/llama.cpp" ] || git clone --depth 1 https://github.com/ggml-org/llama.cpp "$HOME/llama.cpp"
cmake -S "$HOME/llama.cpp" -B "$HOME/llama.cpp/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$HOME/llama.cpp/build" -j 2 --target llama-server
mkdir -p "$HOME/models" data
pip install -U huggingface_hub
hf download unsloth/Qwen3-1.7B-GGUF Qwen3-1.7B-Q5_K_M.gguf --local-dir "$HOME/models"
cp cloud/node.cloud.yaml config/node.yaml
cp cloud/failover.cloud.yaml config/failover.yaml
[ -f config/secrets.env ] || cp config/secrets.env.example config/secrets.env
sudo cp cloud/llama.service /etc/systemd/system/llama.service
sudo cp cloud/pnode-router.service /etc/systemd/system/pnode-router.service
sudo sed -i "s#__USER__#$USER#g; s#__HOME__#$HOME#g; s#__PN_HOME__#$PN_HOME#g" /etc/systemd/system/llama.service /etc/systemd/system/pnode-router.service
sudo systemctl daemon-reload
sudo systemctl enable --now llama.service pnode-router.service
echo "Cloud node up. Public IP for Kite static IP registration:"
curl -s https://api.ipify.org; echo
