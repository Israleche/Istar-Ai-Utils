---
name: system-admin
description: "Administer Windows or Linux systems and maintain the machine: services, scheduled tasks, registry, firewall, users, backups, temporary files, startup items, and disk usage. Use for system configuration or maintenance. Not for authoring a script (→shell) or operating a native GUI (→computer-use)."
---

# System administration

Inspect before changing, change one thing at a time, and verify the resulting state.

## Route by task

| Task | Read |
|---|---|
| Services, tasks, registry, firewall, users, permissions | `references/admin/SKILL.md` |
| Backups, temp cleanup, startup items, disk usage | `references/maintenance/SKILL.md` |

## Workflow

1. Inspect the current state and capture it.
2. Identify the smallest change that achieves the goal.
3. Dry-run or back up when the change is destructive.
4. Apply with the platform's native tool or cmdlet.
5. Verify the new state and the affected service or login.
6. Record the change and the rollback.

## Rules

- Ask before deleting data, disabling a service, or changing permissions.
- Never run `Format-Volume`, `Clear-Disk`, `Initialize-Disk`, or `Remove-Partition` without explicit approval.
- Do not edit the registry without a backup and a targeted key.
- Global path/security rules (absolute paths, no `Invoke-Expression` on external input): follow the global agent rules (AGENTS.md §6, §8).
- Keep logs of what changed.
- Maintenance must not remove files outside the intended cache or temp scope.

## References

- `references/admin/` — Windows/Linux administration patterns.
- `references/maintenance/` — backup, cleanup, and disk monitoring.

