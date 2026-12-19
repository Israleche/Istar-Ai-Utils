---
name: system-admin
description: "Administer Windows or Linux systems and maintain the machine: services, scheduled tasks, registry, firewall, users and permissions, environment variables, backups, startup items, temp/cache cleanup and disk space. Use when configuring, diagnosing or safely changing an OS setting or maintaining a machine. Not for authoring a script (→shell) or operating a native GUI (→computer-use)."
---

# System administration

Change the machine through a short loop: inspect, back up, change one thing, verify, record. Prefer the smallest privileged action that reaches the goal.

## Route by task

| Task | Read |
|---|---|
| Services, scheduled tasks, registry, firewall, users, permissions, environment | `references/admin/SKILL.md` |
| Backups, startup items, temp/cache cleanup, disk space | `references/maintenance/SKILL.md` |

## Core loop

1. **Inspect and capture** the current state before touching it: `Get-Service`, `sc.exe qc`, `Get-ScheduledTask`, `reg query`, `systemctl status`, `systemctl cat`.
2. **Scope** the smallest change. Prefer a configuration surface (Group Policy, `winget configure`, `systemctl edit`, vendor CLI) over raw registry or file edits.
3. **Back up or dry-run** anything destructive: export the exact key or task XML, write down the rollback command, use `-WhatIf` where the cmdlet supports it.
4. **Change one thing** with the platform's native tool, elevated only for that command.
5. **Verify** the new state and the dependent service, task result or login.
6. **Record** what changed, why, and how to roll back.

## Dangerous commands

Never run these without explicit approval and a named target:

- Windows: `Format-Volume`, `Clear-Disk`, `Initialize-Disk`, `Remove-Partition`, `Clear-RecycleBin`, `reg delete` on a broad key, `sc.exe delete`, `bcdedit`, `vssadmin delete shadows`, `Dism ... /ResetBase`, recursive `takeown`/`icacls` on system paths, `Remove-Item -Recurse` on a root, a profile or an unresolved variable.
- Linux: `rm -rf` with an unresolved variable or `/`, `dd` to a block device, `mkfs.*`, `wipefs`, `chmod -R 777 /`, recursive `chown` on system paths, disabling or masking a boot-critical unit.

`Remove-Item "$dir\*" -Recurse` after `$dir` resolved to `$null` wipes the current drive: print and assert the resolved path first.

## Rules

- Ask before deleting data, disabling a service or changing permissions.
- Least privilege: elevate for the exact operation, then leave the elevated context.
- Back up the exact registry key before editing it, and restore it if the change fails.
- A backup is unproven until a restore has been tested.
- Maintenance removes files only inside the intended cache or temp scope, never from project or user data.
- Shell conventions, path rules and secret handling: follow the global agent rules (AGENTS.md).

## References

- `references/admin/SKILL.md` - Windows/Linux administration patterns.
- `references/maintenance/SKILL.md` - backup, cleanup and disk monitoring.
