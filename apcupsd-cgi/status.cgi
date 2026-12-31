#!/bin/sh
# JSON status of every monitored UPS. Takes no input from the request.
printf 'Content-Type: application/json\r\nCache-Control: no-store\r\n\r\n'
printf '{"time":"%s","upses":[' "$(date '+%Y-%m-%d %H:%M:%S %Z')"
sep=''
# hosts.conf lines look like: MONITOR host:port "Name"
sed -n 's/^MONITOR \([^ ]*\) "\(.*\)"$/\1 \2/p' /etc/apcupsd/hosts.conf | while read -r host name; do
    if out=$(timeout 5 apcaccess -h "$host" 2>/dev/null); then reachable=true; else reachable=false; out=''; fi
    printf '%s' "$sep"; sep=','
    printf '%s\n' "$out" | NAME="$name" HOST="$host" REACHABLE="$reachable" awk '
        function esc(s) { gsub(/\\/, "\\\\", s); gsub(/"/, "\\\"", s); gsub(/[[:cntrl:]]/, " ", s); return s }
        BEGIN { printf "{\"name\":\"%s\",\"host\":\"%s\",\"reachable\":%s,\"data\":{", esc(ENVIRON["NAME"]), esc(ENVIRON["HOST"]), ENVIRON["REACHABLE"] }
        {
            i = index($0, ":"); if (!i) next
            key = substr($0, 1, i - 1); value = substr($0, i + 1)
            gsub(/^[ \t]+|[ \t]+$/, "", key); gsub(/^[ \t]+|[ \t]+$/, "", value)
            printf "%s\"%s\":\"%s\"", comma, esc(key), esc(value); comma = ","
        }
        END { printf "}}" }'
done
printf ']}\n'
