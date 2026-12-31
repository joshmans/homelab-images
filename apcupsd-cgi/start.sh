#!/bin/sh
set -eu
# Write hosts.conf from the space-separated UPSHOSTS and UPSNAMES pairs.
set -f
names="${UPSNAMES:-}"
: > /etc/apcupsd/hosts.conf
i=0
for host in ${UPSHOSTS:-}; do
    i=$((i + 1))
    name=$(echo "$names" | awk -v n="$i" '{ print $n }')
    echo "MONITOR $host \"$name\"" | tee -a /etc/apcupsd/hosts.conf
done

# /config holds the files you may edit; anything missing is filled in from the defaults.
mkdir -p /config
for f in settings.json custom.css multimon.conf apcupsd.css; do
    [ -f "/config/$f" ] || cp "/usr/share/ups-defaults/$f" "/config/$f"
done
cp /config/multimon.conf /config/apcupsd.css /etc/apcupsd/

rm -f /tmp/fcgiwrap.sock
su nginx -s /bin/sh -c 'exec fcgiwrap -s unix:/tmp/fcgiwrap.sock' &
exec nginx -g 'daemon off;'
