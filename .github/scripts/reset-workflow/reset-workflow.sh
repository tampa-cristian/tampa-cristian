#!/usr/bin/env bash

set -euo pipefail

: "${CURRENT_RUN:?CURRENT_RUN must be set to the id of the run to keep}"

RUNS=repos/{owner}/{repo}/actions/runs
CACHES=repos/{owner}/{repo}/actions/caches

list_active() {
    for status in queued in_progress waiting requested pending; do
        gh api "$RUNS?status=$status&per_page=100" --jq '.workflow_runs[].id' || exit 1
    done | sort -u | { grep -vx "$CURRENT_RUN" || true; }
}

wait_for_rate_limit() {
    local remaining reset
    read -r remaining reset < <(gh api rate_limit --jq '.resources.core | "\(.remaining) \(.reset)"')
    if ((remaining < 50)); then
        local pause=$((reset - $(date +%s) + 5))
        echo "::notice::API rate limit nearly used up, waiting ${pause}s for it to reset"
        sleep "$((pause > 0 ? pause : 5))"
    fi
}

cancel_runs() {
    local active requested=""
    for _ in {1..60}; do
        wait_for_rate_limit
        active=$(list_active)
        [[ -z $active ]] && return
        for id in $active; do
            grep -qx "$id" <<< "$requested" && continue
            requested+="$id"$'\n'
            echo "Cancelling run $id"
            gh api -X POST "$RUNS/$id/cancel" > /dev/null \
                || gh api -X POST "$RUNS/$id/force-cancel" > /dev/null \
                || echo "::warning::Run $id could not be cancelled"
        done
        sleep 10
    done
    echo "::error::Runs are still active after 10 minutes: $(tr '\n' ' ' <<< "$active")"
    exit 1
}

delete_runs() {
    local deleted=0 ids removed
    while true; do
        wait_for_rate_limit
        ids=$(gh api "$RUNS?per_page=25" --jq '.workflow_runs[].id' | { grep -vx "$CURRENT_RUN" || true; })
        [[ -z $ids ]] && break
        removed=0
        for id in $ids; do
            if gh api -X DELETE "$RUNS/$id" > /dev/null; then
                removed=$((removed + 1))
            else
                echo "::warning::Run $id could not be deleted"
            fi
        done
        if ((removed == 0)); then
            echo "::error::No run on the latest page could be deleted, so the reset stops here"
            exit 1
        fi
        deleted=$((deleted + removed))
        echo "Deleted $deleted runs"
    done
    echo "Deleted $deleted runs in total"
}

delete_caches() {
    local deleted=0 ids
    while true; do
        wait_for_rate_limit
        ids=$(gh api "$CACHES?per_page=25" --jq '.actions_caches[].id')
        [[ -z $ids ]] && break
        for id in $ids; do
            gh api -X DELETE "$CACHES/$id" > /dev/null
            deleted=$((deleted + 1))
        done
    done
    echo "Deleted $deleted caches"
}

echo "::group::Cancel active runs"
cancel_runs
echo "::endgroup::"
echo "::group::Delete workflow runs"
delete_runs
echo "::endgroup::"
echo "::group::Delete stored cache"
delete_caches
echo "::endgroup::"
