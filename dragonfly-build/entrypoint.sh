#!/bin/sh
ulimit -l 65000 2>/dev/null || true
set -e

if [ "${1#-}" != "$1" ]; then
    set -- dragonfly --logtostderr "$@"
fi

exec "$@"
