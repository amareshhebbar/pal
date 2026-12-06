#!/data/data/com.termux/files/usr/bin/sh
for s in guardian llamaswap router kitestream trader; do sv restart $s; done
sleep 3
sv status guardian llamaswap router kitestream trader
sleep 8
