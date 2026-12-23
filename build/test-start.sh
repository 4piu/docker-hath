#!/bin/sh
# Runs in a disposable container without networking or real credentials.
set -eu
mkdir -p /tmp/hath-test-bin /hath/data
export PATH="/tmp/hath-test-bin:$PATH"
cat > /tmp/hath-test-bin/java <<'EOF'
#!/bin/sh
if [ "${TEST_SIGNAL:-}" = yes ]; then
    trap 'echo stopped > /tmp/hath-stopped; exit 0' TERM
    echo "$$" > /tmp/hath-java-pid
    while :; do sleep 0.1; done
fi
exit 23
EOF
chmod +x /tmp/hath-test-bin/java
# Missing credentials must fail without invoking the test Java.
status=0
env -u CLIENT_ID -u CLIENT_KEY /root/start.sh || status=$?
test "$status" = 1
# New credentials, literal characters, and exit status.
status=0
CLIENT_ID='123' CLIENT_KEY='test * key' /root/start.sh || status=$?
test "$status" = 23
test "$(cat /hath/data/client_login)" = '123-test * key'
test "$(stat -c '%a' /hath/data/client_login)" = 600
# Partial credentials must not overwrite a previously valid login.
status=0
CLIENT_ID='456' CLIENT_KEY='' /root/start.sh || status=$?
test "$status" = 1
test "$(cat /hath/data/client_login)" = '123-test * key'
# Reuse existing credentials and tighten its permissions.
chmod 644 /hath/data/client_login
status=0
env -u CLIENT_ID -u CLIENT_KEY /root/start.sh || status=$?
test "$status" = 23
test "$(stat -c '%a' /hath/data/client_login)" = 600
# Simulate a volume that rejects chmod; both new and saved logins still work.
cat > /tmp/hath-test-bin/chmod <<'EOF'
#!/bin/sh
if [ "$1" = 600 ]; then
    exit 1
fi
exec /bin/chmod "$@"
EOF
/bin/chmod +x /tmp/hath-test-bin/chmod
status=0
CLIENT_ID='456' CLIENT_KEY='replacement' /root/start.sh || status=$?
test "$status" = 23
test "$(cat /hath/data/client_login)" = '456-replacement'
status=0
env -u CLIENT_ID -u CLIENT_KEY /root/start.sh || status=$?
test "$status" = 23
rm /tmp/hath-test-bin/chmod
# The Java child replaces the shell, so SIGTERM reaches the same PID.
env -u CLIENT_ID -u CLIENT_KEY TEST_SIGNAL=yes /root/start.sh &
pid=$!
trap 'kill "$pid" 2>/dev/null || :; wait "$pid" 2>/dev/null || :' 0
i=0
while [ ! -f /tmp/hath-java-pid ] && [ "$i" -lt 50 ]; do
    sleep 0.1
    i=$((i + 1))
done
test "$(cat /tmp/hath-java-pid)" = "$pid"
kill -TERM "$pid"
wait "$pid"
test "$(cat /tmp/hath-stopped)" = stopped
trap - 0
echo "Entrypoint tests passed."
