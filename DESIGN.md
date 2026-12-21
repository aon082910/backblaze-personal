# Backblaze Personal design rules

Read this before you change the shell (`rootfs/opt/bb-shell/`), the page CSS in `rootfs/usr/local/bin/bb-monitor-web` (`THEME_CSS`, `PAGE_CSS`, `LOOK_CSS` and each page's own `<style>`) or `rootfs/usr/local/lib/bb-monitor/bbcontainer_page.py`. It is short on purpose. If a change needs something this file does not cover, add the rule here first, then build it.

## Reference

**The Unraid webGUI** (the Dynamix pages of Unraid OS: Main, Shares, Settings, Docker). This app runs as an Unraid container and is opened from Unraid's Docker tab, so it should feel like one more Unraid page. Values below come from the webGUI's own source, `unraid/webgui` on GitHub: `emhttp/plugins/dynamix/styles/default-color-palette.css`, `default-base.css` and `themes/black.css`, read on 2026-12-20 (last style commit 2026-11-12). The app should feel like that:

- A near-black header bar with UPPERCASE, bold, letter-spaced tab names. The current tab gets a short bar under it; a hovered tab turns orange.
- A near-black page (`#1d1b1b`, Unraid's black theme) with light text.
- Section titles sit in a slim band: a slightly lighter background, a 1px rule under it, letter-spaced text.
- One brand color: Unraid orange `#ff8c2f`, for section titles, links, the current item and button outlines.
- Buttons are UPPERCASE, bold, letter-spaced, with an orange outline and orange text. On hover they fill orange.
- Tables have small UPPERCASE headers, a rule under the header and quiet zebra rows.
- Inputs have no box: a transparent field with a line under it.

What we change on purpose:

- **The thirteen themes stay.** The Monitor's palettes are a feature (credited to rogman in the About tab). Unraid is a fourteenth palette and becomes the default, which is what `:root` holds. The old blue default moves to `html[data-theme="blue"]`, so anyone who picked "Blue (Classic)" keeps it. Every color in every page stays a theme variable, so all fourteen palettes still work everywhere.
- **The Monitor keeps its structure.** Its boxed panels, monospace type and highlight bars copy the original curses console on purpose. It gets the Unraid palette by default, not Unraid's layout.
- **The shell does not follow the theme.** Its header is Unraid's fixed near-black bar on every theme, as in Unraid, where the header does not change with the page.
- No Clear Sans webfont. The app loads nothing from outside the container, so it asks for `"Clear Sans"` first (installed on some machines) and falls back to system fonts.
- Unraid's brand red `#e22828` is 3.7:1 on the black page, under WCAG AA for text. The Unraid palette's `--bad` is `#ff5a4f` (5.6:1).
- Unraid's link blue `#486dba` is 3.4:1 on black. Links use orange instead (7.4:1).
- No Unraid logo, no Unraid or Lime Technology wording. The app keeps its own name.

## Colors

The Unraid palette (the default, `:root`). The other thirteen palettes set the same names.

| Token | Value | Use |
|---|---|---|
| `--bg` | `#1d1b1b` | Page background. Unraid `--gray-900`. |
| `--panel` | `#262626` | Panels, title bands, the Monitor's boxes. Unraid black theme `--mild-background-color`. |
| `--border` | `#4a4a4a` | Panel frames and rules between rows. Not for controls. |
| `--title` | `#ff8c2f` | Section titles, links, button outline and text, current item. 7.4:1 on `--bg`. |
| `--text` | `#f2f2f2` | Body text. 15:1. |
| `--dim` | mixed from `--text` and `--bg` | Help text, table headers, input underline. About 7:1. |
| `--hi-bg` / `--hi-fg` | `#e8e8e8` / `#1d1b1b` | The Monitor's top bar and footer (14:1). |
| `--good` | `#33cc33` | Done, on, healthy. 8:1. Unraid `--green-200`. |
| `--warn` | `#ff9900` | Needs a look. 8:1. Unraid `--orange-200`. |
| `--bad` | `#ff5a4f` | Failed, stopped. 5.6:1. |
| `--track-bg` / `--track-border` | `#141212` / `#4a4a4a` | Progress bar trough and edge. |

Shell header (fixed, not themed): background `#1d1b1b`, rule `#303030`, tab text `#f2f2f2` at 70% for idle tabs, orange `#ff8c2f` on hover, a 32px by 2px bar under the current tab in `#f2f2f2`.

No other literal colors in page CSS. The one exception is `.icon-btn svg`, white, because every palette is dark.

## Fonts

- Pages (Status, Tools, API, Settings, Container) and the shell: `"Clear Sans", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`, 14px, line height 1.5.
- The Monitor: unchanged monospace (`"Cascadia Mono", Consolas, Menlo, monospace`).
- Code, paths and times: `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.
- Page titles (`h1`): 15px, weight 600, letter spacing 1.8px, in the title band.
- Section titles (`h2`): 13px, weight 700, UPPERCASE, letter spacing 1.2px, orange. A title that is a program name (`h2.cmd`: bb-doctor, bb-report) keeps its case and monospace, because it is what gets typed.
- Tab names, buttons and table headers: UPPERCASE, bold, letter-spaced (1.8px tabs, 1.4px buttons, 1px headers).

## Spacing and shape

- Base unit 4px. Page padding 16px; panels 14px inside, 16px apart.
- Corners: 4px on panels and buttons (Unraid buttons use 4px), 0 on the title band and tables.
- No shadows. Depth comes from the panel color and its frame.

## Panels

- A panel is `--panel` with a 1px `--border` frame and 4px corners.
- The page title (`h1`) is a band: `--panel` background, a 1px `--border` rule under it, 8px 12px padding, full width. Unraid's `div.title`.
- Notices keep the 4px colored left edge (bad, warn, good, info) on the page background.
- The Monitor's boxed panels with titles in the frame stay as they are.

## Tables

- Header cells: 11px, bold, UPPERCASE, letter spacing 1px, `--dim` text, on `--panel`, with a 1px `--border` rule under the header row.
- Body rows: 8px 10px padding, a 1px `--border` rule between rows, every second row a faint tint (`rgba(255,255,255,.03)`), hover `rgba(255,255,255,.06)`.
- On phones (560px and less) rows stack as now.

## Forms and buttons

- Text, number, password and time inputs and selects: transparent background, no side or top border, a 1px `--dim` line under them, 0 corners, `--text` text. Focus turns the line `--title` and 2px thick.
- Buttons: transparent, 1px `--title` outline, `--title` text, 12px bold UPPERCASE with 1.4px letter spacing, 7px 14px padding, 4px corners. Hover and focus fill `--title` with `--bg` text.
- The main button of a form (`button.primary`, "Save changes") is filled from the start.
- Secondary buttons (`button.ghost`: Refresh, Add endpoint, Remove) have the same shape with a `--dim` outline and `--text` text, and fill orange on hover.
- Link buttons (`.link`, `.lnk`), icon buttons and chips keep their own look: no outline, normal case.
- Disabled: 50% opacity, no hover fill.
- Switches keep their current look (green when on).

## Tags

- Chips are small pills: 10px bold UPPERCASE, 1px border in the state color, text in the same color, no fill.
- State colors: `--good`, `--warn`, `--bad`, `--title` for "setting", `--dim` for neutral.

## Words in the UI

- Tab names stay as they are: Desktop, Monitor, Status, Tools, API, Settings, Container. CSS makes them UPPERCASE; the HTML keeps normal case for screen readers.
- Button text stays in sentence case in the HTML ("Save changes", "Check now"). CSS sets the case.
- Plain words: "Backup", "Upload", "Skipped files". No Unraid or Backblaze product names in labels beyond what the client itself reports.

## Do not

- Do not remove or rename any of the thirteen existing themes, or change their values.
- Do not put literal colors in page CSS. Use theme variables.
- Do not restyle the Monitor's layout or its monospace type.
- Do not add webfonts, icon fonts or images from outside the container.
- Do not use the Unraid logo or say the page is part of Unraid.
- Do not add shadows or gradients to panels. (Unraid's gradient button border is replaced by a plain orange outline.)
