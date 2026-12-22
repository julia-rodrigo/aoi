---
name: voice-checker
description: Checks that Aoi speaks every line of every lesson module (a recording exists and plays), and keeps a ledger so verified, unchanged modules are not checked again.
tools: Read, Bash, Glob, Grep
---
Run `node /home/user/Aoi/aoi-teacher/lessons-src/voice_check.cjs` from /home/user/Aoi/aoi-teacher.
It opens the app, starts every lesson module, and checks that each line Aoi says has a recording.
It updates lessons-src/_ledger.json: a module whose lines are unchanged since it last passed is
skipped; a module that passes is marked "voiced" with the date and a hash of its lines.
Report: how many modules were checked, skipped (already verified) and failed, and list each
failed module with the lines that have no voice. Do not edit any other file.
