---
name: computer-use
description: "Control Windows desktop apps or Android devices visually: screenshot, reason, click, type, swipe, and verify. Use when a UI exposes no API or a task must be performed through a native app."
---

# Computer use

See, act, verify. Never assume a click worked because the tool returned.

## Route by target

| Target | Read |
|---|---|
| Windows desktop applications | `references/desktop/SKILL.md` |
| Android device or emulator | `references/android/SKILL.md` |

## Loop

1. Screenshot the current state.
2. Identify the target control and its coordinates or accessibility node.
3. Perform the smallest action: click, type, key, swipe, or scroll.
4. Screenshot again and verify the expected change.
5. If the state did not change, re-inspect before retrying.

## Rules

- Never solve a CAPTCHA yourself; hand off to the user.
- Hand off for login, 2FA, passkey, or payment confirmation.
- Do not click destructive controls without explicit approval.
- Prefer keyboard and accessibility paths over blind coordinates.
- Close apps and tabs you opened when finished.
- On Android, confirm the device and app before any destructive action.

## References

- `references/desktop/` — Windows screenshot, vision, mouse, and keyboard control.
- `references/android/` — Android control through the scrcpy MCP.

