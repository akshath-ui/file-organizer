# File Organizer

A simple Python script that automatically sorts files in a folder into subfolders based on file type — no external libraries required.

## What it does

Scans a target folder and moves each file into a category subfolder based on its extension:

| Category | Examples |
|---|---|
| Images | .jpg, .png, .gif, .svg, .webp |
| Documents | .pdf, .docx, .txt, .xlsx, .pptx, .csv |
| Videos | .mp4, .mkv, .mov, .avi |
| Music | .mp3, .wav, .flac |
| Archives | .zip, .rar, .7z |
| Code | .py, .js, .html, .css, .json |
| Installers | .exe, .msi, .dmg, .apk |
| Others | anything unrecognized |

Windows system files (`desktop.ini`) and shortcuts (`.lnk`) are automatically skipped so it won't break your desktop.

## Usage
