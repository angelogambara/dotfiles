#!/usr/bin/env python3
import os
import sys
import json
import hashlib

PATCH_DIRS = ["patches", "stale-patches"]
HASH_FILE = ".patch_hashes.json"

def calculate_hash(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None

def get_target_patches(input_file=None):
    """If input_file is provided, read list of patches from it.
       Otherwise, scan PATCH_DIRS recursively."""
    patch_paths = []
    if input_file and os.path.exists(input_file):
        with open(input_file, "r") as f:
            for line in f:
                path = line.strip()
                if path:
                    patch_paths.append(path)
    else:
        for d in PATCH_DIRS:
            if os.path.exists(d):
                for root, _, files in os.walk(d):
                    for file in files:
                        patch_paths.append(os.path.join(root, file))
    return patch_paths

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "update"
    input_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    target_paths = get_target_patches(input_file)
    current_patches = {}
    for path in target_paths:
        if os.path.exists(path):
            h = calculate_hash(path)
            if h:
                current_patches[path] = h
                
    if mode == "check":
        old_patches = {}
        if os.path.exists(HASH_FILE):
            with open(HASH_FILE, "r") as f:
                old_patches = json.load(f)
                
        updated, added, removed = [], [], []
        if not input_file:
            all_keys = set(current_patches.keys()).union(set(old_patches.keys()))
            for k in sorted(all_keys):
                if k not in old_patches:
                    added.append(k)
                elif k not in current_patches:
                    removed.append(k)
                elif current_patches[k] != old_patches[k]:
                    updated.append(k)
            with open(HASH_FILE, "w") as f:
                json.dump(current_patches, f, indent=2)
        else:
            for k, h in current_patches.items():
                if k not in old_patches:
                    added.append(k)
                elif old_patches[k] != h:
                    updated.append(k)
                old_patches[k] = h
            with open(HASH_FILE, "w") as f:
                json.dump(old_patches, f, indent=2)
                
        print(json.dumps({"updated": updated, "added": added, "removed": removed}))
        
    else:
        old_patches = {}
        if input_file and os.path.exists(HASH_FILE):
            with open(HASH_FILE, "r") as f:
                old_patches = json.load(f)
        old_patches.update(current_patches)
        with open(HASH_FILE, "w") as f:
            json.dump(old_patches, f, indent=2)
        print(f"Stored hashes for {len(current_patches)} patches into {HASH_FILE}")

if __name__ == "__main__":
    main()