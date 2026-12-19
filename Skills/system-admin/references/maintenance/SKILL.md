---
name: windows-maintenance
description: Review Windows maintenance options such as backups, temporary files, startup items, and disk use; use when the user asks for those tasks.
---

> Hub-distilled summary — kept deliberately short; full version lives outside this hub.

Inspect the requested scope before proposing or making changes. Preserve original projects and user data. Prefer reports and reversible cleanup. Do not delete files, change registry or scheduled tasks, stop processes, alter security settings, or remove backups without an explicit request for that exact operation. Use narrowly scoped paths, explain meaningful risks, and verify only the requested result.

- Backups: 3 copies, 2 media, 1 offsite or immutable. VSS snapshots are not backups (same disk); check `vssadmin list writers` first and test a restore, not just a backup.
- Disk space, in order: measure (`Get-Volume`) → Storage Sense and cleanup recommendations → `Dism /Online /Cleanup-Image /AnalyzeComponentstore` before `/StartComponentCleanup` (never delete WinSxS by hand) → shadow storage and Windows.old → scoped user/package caches → uninstall or move data.
- Startup items: list first (`Get-CimInstance Win32_StartupCommand`, Task Manager > Startup apps), disable instead of delete, and note what was disabled.
- Temp cleanup: only the intended cache or temp scope; never a wildcard path with an unresolved variable.
