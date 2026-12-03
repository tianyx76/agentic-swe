#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' '{"name":"demo","scripts":{"test":"vitest","lint":"eslint ."}}' > package.json