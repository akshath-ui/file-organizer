#!/usr/bin/env python3
"""
File Organizer
---------------
Sorts files in a target folder into subfolders based on file type
(e.g. Images, Documents, Videos, Music, Archives, Code, Others).

Usage:
    python file_organizer.py                     # organizes the current folder
    python file_organizer.py "C:/Users/you/Downloads"
    python file_organizer.py --dry-run            # preview only, no files moved
    python file_organizer.py --undo               # undo the last organize run
"""

import os
import sys
import json
import shutil
import argparse
from datetime import datetime

# Map of category -> list of file extensions
CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".heic", ".tiff"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx",
                  ".ppt", ".pptx", ".csv"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi", ".wmv", ".flv", ".webm"],
    "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".json",
             ".xml", ".sh", ".ipynb", ".ts", ".jsx"],
    "Installers": [".exe", ".msi", ".dmg", ".apk", ".deb"],
}

LOG_FILE = ".file_organizer_log.json"


def get_category(extension):
    """Return the category name for a given file extension."""
    extension = extension.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def organize(target_dir, dry_run=False):
    target_dir = os.path.abspath(target_dir)
    if not os.path.isdir(target_dir):
        print(f"Error: '{target_dir}' is not a valid directory.")
        sys.exit(1)

    moves = []  # track (original_path, new_path) for undo/logging
    skipped = 0

    for entry in os.listdir(target_dir):
        full_path = os.path.join(target_dir, entry)

        # Skip folders, hidden files, this script, and the log file itself
        if os.path.isdir(full_path):
            continue
        if entry.startswith(".") or entry == LOG_FILE or entry == os.path.basename(__file__):
            continue

        _, ext = os.path.splitext(entry)

        # Skip Windows system files and shortcuts — moving these breaks the desktop
        if ext.lower() in (".ini", ".lnk"):
            continue
        if not ext:
            category = "Others"
        else:
            category = get_category(ext)

        dest_folder = os.path.join(target_dir, category)
        dest_path = os.path.join(dest_folder, entry)

        # Avoid overwriting existing files with the same name
        counter = 1
        base, extn = os.path.splitext(entry)
        while os.path.exists(dest_path):
            dest_path = os.path.join(dest_folder, f"{base}_{counter}{extn}")
            counter += 1

        if dry_run:
            print(f"[DRY RUN] {entry}  ->  {category}/{os.path.basename(dest_path)}")
        else:
            os.makedirs(dest_folder, exist_ok=True)
            shutil.move(full_path, dest_path)
            print(f"Moved: {entry}  ->  {category}/{os.path.basename(dest_path)}")
            moves.append({"from": full_path, "to": dest_path})

    if not dry_run:
        if moves:
            log_path = os.path.join(target_dir, LOG_FILE)
            with open(log_path, "w") as f:
                json.dump({"timestamp": datetime.now().isoformat(), "moves": moves}, f, indent=2)
            print(f"\nDone! Organized {len(moves)} file(s). Run with --undo to reverse this.")
        else:
            print("No files to organize (folder already tidy, or only subfolders present).")
    else:
        print("\nDry run complete. No files were actually moved.")


def undo(target_dir):
    target_dir = os.path.abspath(target_dir)
    log_path = os.path.join(target_dir, LOG_FILE)

    if not os.path.exists(log_path):
        print("No previous organize run found to undo.")
        return

    with open(log_path, "r") as f:
        data = json.load(f)

    restored = 0
    for move in reversed(data["moves"]):
        src, dst = move["to"], move["from"]
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(src, dst)
            restored += 1
            print(f"Restored: {os.path.basename(src)}")

    os.remove(log_path)
    print(f"\nUndo complete. Restored {restored} file(s).")


def main():
    parser = argparse.ArgumentParser(description="Organize files into folders by type.")
    parser.add_argument("directory", nargs="?", default=".",
                         help="Target directory to organize (default: current folder)")
    parser.add_argument("--dry-run", action="store_true",
                         help="Preview changes without moving any files")
    parser.add_argument("--undo", action="store_true",
                         help="Undo the last organize run in this directory")
    args = parser.parse_args()

    if args.undo:
        undo(args.directory)
    else:
        organize(args.directory, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
