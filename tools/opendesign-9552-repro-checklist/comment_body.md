# Comment for nexu-io/open-design issue #9552

Source issue: https://github.com/nexu-io/open-design/issues/9552

Rendered from unchanged data/checklist.csv by checklist_rows.render_comment(). Each row is labelled FACT or UNKNOWN; UNKNOWN cells are empty in the CSV and their wording is in notes.

## Checklist

| Step | Action | Observed | Observed label | Expected | Expected label | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Install and launch OpenDesign v0.27.1 on Windows. | Reporter installed and launched OpenDesign v0.27.1 on Windows. | FACT | Desktop application runs with a visible window. | FACT |  |
| 2 | Configure the local OpenDesign MCP server in Claude Code. |  | UNKNOWN | Local OpenDesign MCP server is configured for Claude Code. | FACT | The issue does not record the MCP server configuration details. |
| 3 | Ensure the OpenDesign desktop application is running and its window is visible. | Desktop application was running with a visible window. | FACT | Desktop window remains visible. | FACT |  |
| 4 | Start Claude Code. | Claude Code was started. | FACT | Starting Claude Code does not affect the desktop application. | FACT |  |
| 5 | Allow Claude Code to connect to the local OpenDesign MCP server. | The MCP connection succeeds and the problem occurs at connection initialization, not during tool execution. | FACT | Connecting Claude Code should not affect the desktop window's visibility or lifecycle. | FACT |  |
| 6 | Observe the desktop window after the MCP connection is established. | The desktop window disappears immediately after the connection is established. | FACT | The window stays open. | FACT |  |
| 7 | Check the taskbar. | Taskbar entry disappears. | FACT | Taskbar entry remains available. | FACT |  |
| 8 | Check the menu bar or tray icon. | Menu bar/tray icon disappears. | FACT | Menu bar/tray icon remains available. | FACT |  |
| 9 | Check whether OpenDesign background processes are still running. | OpenDesign-related background processes are still running. | FACT |  | UNKNOWN | The issue states no expected background-process state. |
| 10 | Invoke OpenDesign MCP tools from Claude Code. | MCP connection succeeds and Claude Code can still discover and invoke OpenDesign MCP tools normally. | FACT | MCP tools remain functional. | FACT |  |
| 11 | Record the window process exit code. |  | UNKNOWN |  | UNKNOWN | The issue records no window-process exit code and states no expected exit code. |
| 12 | Check whether the window process died or was only hidden. |  | UNKNOWN |  | UNKNOWN | The issue does not say whether the window process died or was merely hidden. |
| 13 | Check whether related issues share the same cause. |  | UNKNOWN |  | UNKNOWN | The sources do not say whether related issues #9237 or #7154 share the same cause. |

## UNKNOWN items (plain list)

- step 2 observed: The issue does not record the MCP server configuration details.
- step 9 expected: The issue states no expected background-process state.
- step 11 observed and expected: The issue records no window-process exit code and states no expected exit code.
- step 12 observed and expected: The issue does not say whether the window process died or was merely hidden.
- step 13 observed and expected: The sources do not say whether related issues #9237 or #7154 share the same cause.

## What could not be checked

- No window-process exit code is recorded (step 11).
- Whether the window process died or was only hidden is not stated (step 12).
- Whether related issues #9237 and #7154 share the same cause is not stated (step 13).

Related issues: #9237 and #7154.

## Explainer image

![Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.](explainer.jpeg)

Alt text: Explainer diagram for issue 9552 showing the desktop window disappearing when Claude Code connects over the local OpenDesign MCP server, with background processes and MCP tools still working.

Format: explainer.jpeg is a JPEG, not a PNG. Image cost: about $0.0032 (already paid).

The bug was not reproduced on Windows; nothing here is independent confirmation.
