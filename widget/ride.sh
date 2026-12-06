#!/data/data/com.termux/files/usr/bin/sh
curl -s -X POST "http://127.0.0.1:7700/mode?set=ride" | jq .state
sleep 3
