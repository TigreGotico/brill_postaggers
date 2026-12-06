#!/usr/bin/env bash
# Print SEED= and VARIANT= for the train workflow.
# Usage: train_args.sh <branch name> <seed input> <variant input>
# A train-run/ branch must be named train-run/brill-<seed>[-full]; any other name exits 1.
set -eu
branch="$1"; seed="${2:-13}"; variant="${3:-clean}"
if [[ "$branch" == train-run/* ]]; then
  if [[ "$branch" =~ ^train-run/brill-([0-9]+)(-full)?$ ]]; then
    seed="${BASH_REMATCH[1]}"
    variant=$([[ -n "${BASH_REMATCH[2]}" ]] && echo full || echo clean)
  else
    echo "::error::The branch '$branch' must be named train-run/brill-<seed>, with an optional -full suffix and a whole-number seed." >&2
    exit 1
  fi
fi
if [[ ! "$seed" =~ ^[0-9]+$ ]]; then
  echo "::error::The seed '$seed' must be a whole number." >&2
  exit 1
fi
echo "SEED=$seed"
echo "VARIANT=$variant"
