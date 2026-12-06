#!/data/data/com.termux/files/usr/bin/sh
termux-wake-lock
sshd
. $PREFIX/etc/profile
sleep 5
for s in guardian llamaswap router kitestream trader; do sv up $s; done
