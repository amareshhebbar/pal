#!/data/data/com.termux/files/usr/bin/sh
curl -s http://127.0.0.1:7700/status | jq '{state, battery_c, cpu_c, percent, plugged, paused}'
curl -s http://127.0.0.1:8000/health | jq '{queue, upstreams}'
sleep 8
