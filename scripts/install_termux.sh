#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
PN_HOME="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PN_HOME"
echo "[1/9] packages"
pkg update -y
pkg install -y git cmake clang make python golang openssh termux-api termux-services tmux jq curl wget libcurl rust binutils sqlite libxml2 libxslt
echo "[2/9] python deps (pydantic core builds from source, this can take 10 to 20 minutes)"
export ANDROID_API_LEVEL="$(getprop ro.build.version.sdk)"
export CARGO_BUILD_TARGET="aarch64-linux-android"
pip install -U pip wheel
pip install -r requirements.txt || { echo "full install failed, retrying without quickjs and kiteconnect"; pip install fastapi uvicorn httpx pyyaml psutil mcp pytest; }
echo "[3/9] guardian"
mkdir -p bin data
(cd guardian && go build -o ../bin/guardian .)
echo "[4/9] llama.cpp"
if [ ! -x "$HOME/llama.cpp/build/bin/llama-server" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp "$HOME/llama.cpp"
  cmake -S "$HOME/llama.cpp" -B "$HOME/llama.cpp/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$HOME/llama.cpp/build" --config Release -j 4 --target llama-server llama-bench llama-cli
fi
echo "[5/9] llama-swap"
if [ ! -x bin/llama-swap ]; then
  URL=$(curl -s https://api.github.com/repos/mostlygeek/llama-swap/releases/latest | jq -r '.assets[].browser_download_url' | grep -i 'linux_arm64' | grep -E 'tar.gz$' | head -1)
  if [ -n "$URL" ]; then
    curl -L "$URL" -o /tmp/ls.tgz && tar -xzf /tmp/ls.tgz -C bin llama-swap && chmod +x bin/llama-swap
  fi
  if ! ./bin/llama-swap --version >/dev/null 2>&1; then
    echo "llama-swap release binary did not run, building from source"
    rm -f bin/llama-swap
    git clone --depth 1 https://github.com/mostlygeek/llama-swap /tmp/llama-swap-src
    (cd /tmp/llama-swap-src && mkdir -p proxy/ui_dist && touch proxy/ui_dist/placeholder.txt && go build -o "$PN_HOME/bin/llama-swap" .) || echo "llama-swap build failed. Router can talk to llama-server directly, see docs/IMPLEMENT.md step 7b"
  fi
fi
sed "s#\${HOME}#$HOME#g" config/llama-swap.yaml > data/llama-swap.yaml
echo "[6/9] secrets"
[ -f config/secrets.env ] || cp config/secrets.env.example config/secrets.env
chmod 600 config/secrets.env
echo "[7/9] services"
SVC="$PREFIX/var/service"
mkdir -p "$SVC"
for s in services/*; do
  n=$(basename "$s")
  rm -rf "$SVC/$n"
  cp -r "$s" "$SVC/$n"
  sed -i "s#PN_HOME:-\$HOME/Arundhati/phone_node#PN_HOME:-$PN_HOME#" "$SVC/$n/run"
  touch "$SVC/$n/down"
done
echo "[8/9] boot and widgets"
mkdir -p "$HOME/.termux/boot" "$HOME/.shortcuts"
cp boot/start.sh "$HOME/.termux/boot/start.sh"
cp widget/*.sh "$HOME/.shortcuts/"
chmod +x "$HOME/.termux/boot/start.sh" "$HOME/.shortcuts/"*.sh
echo "[9/9] check"
python -m pnode.cli check || true
echo
echo "Done. Next:"
echo "1. Edit config/secrets.env"
echo "2. Run scripts/fetch_models.sh"
echo "3. Close Termux fully and open it again so termux-services starts"
echo "4. Run: sv up guardian; sv up llamaswap; sv up router"
