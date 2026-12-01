# Security policy

**English** | [Русский](SECURITY.ru.md)

## Reporting a vulnerability

Report it **privately**: [Security → Report a vulnerability](https://github.com/DoShyRaGg/prominence2-ru-addon/security/advisories/new) (GitHub private vulnerability reporting). Please **do not** open a public issue, pull request or discussion about it.

Include what you can: the affected file or release, steps to reproduce, and what an attacker could do. You will get an answer in the private report. A fix is released as a new version, and the advisory is published once players can update.

## Supported versions

Only the **latest release** is supported. Installs update themselves from `main` on the next start, so a fix reaches everyone by a new release. Older releases get no fixes.

## Scope

In scope: code and data from this repository.

- The launcher `prominence-addon.jar`: the Prism pre-launch command, which runs packwiz and the core.
- The addon core `addon-core.jar`: the changes it makes in the player's game folder, its backups and rollback.
- Auto-update from `main`: `pack/pack.toml` → `index.toml` → files, and the release links in the metafiles.
- packwiz hashes: a file whose hash is wrong, missing or not checked, or a download that bypasses the hash check.
- Our mods built from `mods-src/` (anvil, iris-dh-fix, perf-fixes, seasonal-unlock, smooth, tacz-scaling, tooltips, trims), our datapacks and the resource pack.
- The scripts in `scripts/` and `resourcepack/tools/`, and the CI workflows in `.github/workflows/`.

Out of scope:

- Bugs and vulnerabilities in Prominence II itself, in Minecraft, Fabric, Prism Launcher or packwiz, and in other people's mods. Report them to their authors.
- Translation mistakes and gameplay bugs. They are ordinary issues: open them [here](https://github.com/DoShyRaGg/prominence2-ru-addon/issues).
