#!/usr/bin/env bash
# Enterprise Disrespect Engine v3.0.0
# Execute this script; do not source it.

if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
    printf '%s\n' \
        'Execute ede.sh; do not source it.' >&2
    return 2
fi

app_dir=$(
    CDPATH='' cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" &&
    pwd -P
) || {
    printf '%s\n' \
        'Unable to resolve EDE application directory.' >&2
    exit 1
}

entry="$app_dir/ede.py"

if [[ ! -f "$entry" || ! -r "$entry" ]]; then
    printf 'EDE entry point not found: %s\n' "$entry" >&2
    exit 1
fi

python_path=$(command -v python3) || {
    printf '%s\n' \
        'Python 3 is required to run EDE.' >&2
    exit 1
}

PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 \
    exec "$python_path" -B "$entry" "$@"
