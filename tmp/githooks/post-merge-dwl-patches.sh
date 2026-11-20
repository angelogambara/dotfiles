#!/usr/bin/env bash

REPO_ROOT=$(git rev-parse --show-toplevel)
cd "$REPO_ROOT" || exit 1

LOG_FILE="patch_updates.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Run tracking script in 'check' mode to compare old vs new hashes
CHANGES=$(python3 scripts/track_patches.py check 2>/dev/null)

if [ $? -eq 0 ] && [ -n "$CHANGES" ]; then
    python3 -c "
import json
data = json.loads('''$CHANGES''')
updated = data.get('updated', [])
added = data.get('added', [])
removed = data.get('removed', [])

if updated or added or removed:
    msg = f'[{'$TIMESTAMP'}] Patch updates detected after pull:\\n'
    if added:
        msg += f'  Added ({len(added)}):\\n' + '\\n'.join(f'    - {p}' for p in added) + '\\n'
    if updated:
        msg += f'  Updated ({len(updated)}):\\n' + '\\n'.join(f'    - {p}' for p in updated) + '\\n'
    if removed:
        msg += f'  Removed ({len(removed)}):\\n' + '\\n'.join(f'    - {p}' for p in removed) + '\\n'
    
    print(msg)
    with open('$LOG_FILE', 'a') as f:
        f.write(msg + '\\n')
"
fi