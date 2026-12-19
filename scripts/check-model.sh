#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../model"
"${ANTT:-../../rattle/antt/target/release/antt}" check --no-cache src
