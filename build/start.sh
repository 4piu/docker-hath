#!/bin/sh
set -eu

login_file=/hath/data/client_login

if [ -n "${CLIENT_ID:-}" ] || [ -n "${CLIENT_KEY:-}" ]; then
    if [ -z "${CLIENT_ID:-}" ] || [ -z "${CLIENT_KEY:-}" ]; then
        echo "CLIENT_ID and CLIENT_KEY must both be set." >&2
        exit 1
    fi
    mkdir -p /hath/data
    # Limit permissions on credentials without changing the client's umask.
    (
        umask 077
        tmp="$(mktemp /hath/data/.client_login.XXXXXX)"
        trap 'rm -f "$tmp"' 0
        trap 'exit 1' HUP INT TERM
        printf '%s-%s' "$CLIENT_ID" "$CLIENT_KEY" > "$tmp"
        if ! chmod 600 "$tmp"; then
            echo "Warning: could not restrict client_login permissions; protect it on the host." >&2
        fi
        mv -f "$tmp" "$login_file"
    )
elif [ ! -s "$login_file" ]; then
    echo "Please specify CLIENT_ID and CLIENT_KEY, or provide a saved client_login." >&2
    exit 1
else
    # Existing installations may use a filesystem that does not support chmod.
    if ! chmod 600 "$login_file"; then
        echo "Warning: could not restrict client_login permissions; protect it on the host." >&2
    fi
fi

exec java -jar HentaiAtHome.jar --cache-dir=/hath/cache --data-dir=/hath/data --download-dir=/hath/download --log-dir=/hath/log --temp-dir=/hath/temp
