[![Build](https://github.com/DoShyRaGg/prominence2-ru-addon/actions/workflows/Build.yml/badge.svg?branch=main)](https://github.com/DoShyRaGg/prominence2-ru-addon/actions/workflows/Build.yml) [![CodeFactor](https://www.codefactor.io/repository/github/doshyragg/prominence2-ru-addon/badge/main?style=flat-square)](https://www.codefactor.io/repository/github/doshyragg/prominence2-ru-addon) [![CurseForge](https://img.shields.io/curseforge/dt/1862110?logo=curseforge&label=CurseForge&color=f16436)](https://www.curseforge.com/minecraft/mc-mods/prominence-ii-ru-russian-translation)

# Prominence II: Hasturian Era — Russian translation and improvements (unofficial addon)

**English** | [Русский](README.ru.md)

An addon for the **Prominence II: Hasturian Era 4.3.1** modpack
([CurseForge](https://www.curseforge.com/minecraft/modpacks/prominence-2-hasturian-era), [Modrinth](https://modrinth.com/modpack/prominence-2-fabric))
in [Prism Launcher](https://prismlauncher.org/). It translates **the whole pack** into Russian — every mod, not only the quests and the interface —
and adds performance fixes, about a hundred mods and new content.

## Install in 2 steps

1. In [Prism Launcher](https://prismlauncher.org/) 9.0+, install **Prominence II: Hasturian Era 4.3.1** (Add Instance → Modrinth; the addon is checked against the Modrinth build, the CurseForge archive of the same version differs), start it once to the main menu, then **close Prism**.
2. Download `prominence-addon.jar` from [Releases](../../releases) and open it with a double click in Explorer (not through Prism's Import): pick the instance and press **Install**.

Then start the game. The first start downloads about 100 mods (1–2 GB) and takes longer. For Russian: Options → Language, then restart the game once.

Nothing opens on a double click? Put `install-prominence-addon.bat` from the same release next to the jar and run it: it opens the same window with the Java that Prism uses. The window also removes the addon and has buttons for the optional World War I gun pack [Gunpowder Revolution](https://www.curseforge.com/minecraft/customization/tacz-gunpowder-revolution-great-war-gunpack/files/9078257), which is downloaded by hand into `tacz/`. Details and the manual way: [Installation](#installation).

## Lite: for ordinary servers

The full addon changes the game (its own mods, content and balance), so a server without the addon does not let such a player in. For servers there is the **Lite** profile: pick it in the installer window (Profile → Lite). Lite is the translation and client-side mods only:
- the Russian translation of the whole pack, including quests and skill trees that the server sends in English (they are translated by a hash of the English text, so a server needs nothing);
- our client fixes (performance, tooltips), menu tips, key bindings;
- about 30 client mods that register nothing (sound, particles, Inventory Profiles Next, Controlling…) and FTB in the versions of the official server pack.

With Lite you join an ordinary Prominence II 4.3.1 server (the official CurseForge server pack) as is. Not in Lite: the mods and content the addon adds, gameplay changes, Distant Horizons, our quest chapters. In single player Lite is the original Prominence II with the translation and client fixes. The profile can be switched later in the same window; the change applies on the next start (do not open worlds made with the full profile's content in Lite).

A server-side part is not planned; if you need one, open an issue ([#29](https://github.com/DoShyRaGg/prominence2-ru-addon/issues/29)).

## What the addon does

**Russian for every mod in the pack, including the ones that had no Russian at all.**
With the addon the pack has 366 mods that show text in the game:

| Mods | Before the addon | What the addon did |
|---|---|---|
| 154 | no Russian at all | translated from scratch |
| 132 | Russian with gaps | missing strings added |
| 86 | full Russian of their own | kept |

After the addon 99.9% of the mods' 85,615 strings show in Russian. Mod names stay in English. (Counted by `resourcepack/tools/count_mods.py`: mod jars with an English lang file, compared with their own Russian and the addon's.)

<p><img src="docs/images/quest_ru.jpg" width="32%" alt="A quest in Russian"> <img src="docs/images/skills_ru.jpg" width="32%" alt="Firearms skill tree in Russian"> <img src="docs/images/guide_ru.jpg" width="32%" alt="AE2 guide page in Russian"></p>

The same goes for everything else the pack shows:
- quests: every chapter of the original pack and 11 chapters of our own (4,489 strings);
- skill trees, the main menu and the welcome screen, loading-screen tips;
- 13 Patchouli books and about 180 pages of the AE2, ExtendedAE and Lavender guides;
- advancements, books found in structures, NPC dialogue and mini-boss names.

**Mods the addon adds.** About a hundred mods that are **not in the original Prominence II** ([MODS.md](MODS.md) lists each one, where it comes from and why): Distant Horizons (distant terrain), TaCZ with gun packs (firearms), Serene Seasons, Deeper and Darker, Spectrum, Create add-ons, ships and planes, sound and particle mods… 9 mods of the original are removed or replaced.
On top of them: 7 firearms skill trees, TaCZ recipes fitted to the pack's economy, more ores for the Alloy Forgery, QoL recipes.
A few settings changed where needed (AE2 channels ×4, experience kept on death, conflicting key bindings and others).

**Performance and fixes.** 8 mods of our own, written for this pack after profiling it. Every fix with its measured cost is in [docs/FIXES.md](docs/FIXES.md), in two groups:
- **for mods of the original Prominence II** (they help even without the added mods): the crafting grid no longer lags (Polymorph), shader packs no longer pay for a useless depth copy (Satin inside Blur, 15–17 % of the frame), no 2-second save on every pause, inventories open without 0.1–0.9 s hitches (ModernFix), a faster world join (EMI search), no 12 minutes of lag after a mod change (Just Enough Structures), fewer stutters overall (thread priorities, class warm-up, memory after a long pause) and a few crashes (AdventureZ, sound);
- **for the mods the addon adds:** Distant Horizons no longer shows through walls with TaCZ and shaders, Serene Seasons, Particle Rain and Ore Harvester stutters;
- **our own features:** TaCZ firearms damage grows with the ranged damage attribute and guns and ammo turn up in structure chests (for the added TaCZ); armor trim effects and exact enchantment numbers in tooltips, a cap on the anvil's prior-work penalty, Scarred Night all year round; a log of long frames.

Details: [docs/CHANGES.md](docs/CHANGES.md) — what changes; [MODS.md](MODS.md) — every added and removed mod, where it comes from and why; [docs/FIXES.md](docs/FIXES.md) — every performance fix and what it cost; [docs/CONTROLS.md](docs/CONTROLS.md) — all key bindings, grouped by mechanic.

## Language and translation quality

**Language.** The addon works in English and in Russian: the game language (Options → Language) decides. Most texts follow it by themselves; the rest are switched by the addon when the game starts: loading-screen tips, books in structures and chests, NPC dialogue and mini-boss names, the AE2 / ExtendedAE guide pages. In English you get the mods' original texts, and our own content in English: quests, the firearms skill trees and the lore books placed in structures (the last two translated from our Russian with AI assistance). **A language change takes effect on the next start:** change the language, quit the game, start it again.

<details>
<summary><b>Language switch: <code>config/prominence-addon.json</code></b></summary>

The file is created on the first start with the defaults:

```json
{
  "russian": "auto",
  "profile": "full"
}
```

- `russian` — the Russian-only parts (tips, books, NPC texts, AE2 guides): `auto` (default) follow the game language; `on` — always, e.g. an English interface with Russian books; `off` — never. The game language itself is never changed by the addon.
- `profile` — `full` (default, the whole addon) or `lite` (translation and client mods, for ordinary servers: [Lite](#lite-for-ordinary-servers)). The installer window sets it; takes effect on the next start.

Every start writes the mode and the reason to `logs/prominence-addon.log` (`language: Russian-only parts ON/OFF …`). Switching back and forth is safe: the Russian parts are switched on or rolled back from the addon's backups, and a start without a change does nothing.

</details>

**How the translation was made.** Machine translation and translation with AI assistance. There was no full proofreading: mistakes were fixed while playing the pack, so what the game shows often (quests, interface, the main mods) is checked better than rarely seen mods. Found a broken line? Open an [issue](../../issues). Of the 36,818 lang strings about 18,900 are machine translation (Google Translate via `resourcepack/tools/mt.py`, with automatic fixes), about 16,300 are translation with AI assistance (`cl_*.json`), and about 1,700 are either of them after automatic fixes.

<!-- slides:start (scripts/gen_slides.py) -->
<details open>
<summary><b>How the translation and the addon are made — 8 slides</b> (open one by one; click a slide to see it full size)</summary>

<details open><summary>1. How the translation is made</summary>

<a href="docs/images/method/en_1.png"><img src="docs/images/method/en_1.svg" width="100%" alt="How the translation is made"></a>

</details>
<details><summary>2. How the data is generated</summary>

<a href="docs/images/method/en_2.png"><img src="docs/images/method/en_2.svg" width="100%" alt="How the data is generated"></a>

</details>
<details><summary>3. Where the strings come from</summary>

<a href="docs/images/method/en_3.png"><img src="docs/images/method/en_3.svg" width="100%" alt="Where the strings come from"></a>

</details>
<details><summary>4. Not only lang files</summary>

<a href="docs/images/method/en_4.png"><img src="docs/images/method/en_4.svg" width="100%" alt="Not only lang files"></a>

</details>
<details><summary>5. Quality checks</summary>

<a href="docs/images/method/en_5.png"><img src="docs/images/method/en_5.svg" width="100%" alt="Quality checks"></a>

</details>
<details><summary>6. Careful with the player's install</summary>

<a href="docs/images/method/en_6.png"><img src="docs/images/method/en_6.svg" width="100%" alt="Careful with the player's install"></a>

</details>
<details><summary>7. Reproducible builds</summary>

<a href="docs/images/method/en_7.png"><img src="docs/images/method/en_7.svg" width="100%" alt="Reproducible builds"></a>

</details>
<details><summary>8. Found a broken line?</summary>

<a href="docs/images/method/en_8.png"><img src="docs/images/method/en_8.svg" width="100%" alt="Found a broken line?"></a>

</details>

</details>
<!-- slides:end -->

This is an unofficial project; the authors of Prominence II have nothing to do with it. **The translations are unofficial: if you are the author of a mod and object to its translation, open an [issue](../../issues) and it will be removed.**

## Known issues

- Two firearms quests about the optional **Gunpowder Revolution** gun pack (Colt M1873, Madsen) can only be done with that pack installed by hand; without it they show a gunpowder icon and a note ([#8](../../issues/8)).
- The "hold W" enchantment tooltip is drawn on top of the whole screen since tooltips 1.0.1 ([#7](../../issues/7)), but its semi-transparent background lets the normal tooltip underneath show through ([#15](../../issues/15)).
- On a normal hover the Accessories slot-group tabs are drawn over long item tooltips. This is a problem of the original pack, not of the addon ([#16](../../issues/16)).
- Some mods write English text right in their code. The Prominent and Eldritch End item tooltips are translated since 1.5.5 ([#2](../../issues/2)); server command messages and a few names stay English.
- The language-dependent parts switch on the next start after a language change (see [Language](#language-and-translation-quality)).

## Requirements

- Prism Launcher **9.0 or newer** (since 9.0 Prism downloads the right Java by itself; tested on 11.1).
- Prominence II: Hasturian Era **4.3.1** (Minecraft 1.20.1, Fabric Loader 0.19.5).
- Addon and pack versions: the pack version is `<addon>+<Prominence II>`, e.g. `1.5.1+4.1.11`: the part after `+` is the Prominence version it is for. The addon number goes up only when the translation or the addon itself changes; a new Prominence version alone changes only the part after `+`. To stay on an older base, pin its last release in the pre-launch command (Prism → Edit Instance → Settings → Custom commands): `--pack=https://raw.githubusercontent.com/DoShyRaGg/prominence2-ru-addon/<release>/pack/pack.toml` (v1.2.2 for 4.1.9, v1.3.1 for 4.1.10, v1.5.1 for 4.1.11, v1.5.2+4.1.12 for 4.1.12, v1.5.3+4.2.0 for 4.2.0, v1.5.5+4.3.0 for 4.3.0).
- **Java:** everything works on Java 17, which Prism installs by itself; Java 21 with the ZGC garbage collector gives fewer stutters — how to switch is below.
- **Shaders:** the addon downloads Solas, Photon and Bliss from their Modrinth pages and adds our settings files for them; the shaders themselves are not in this repository.
- Memory for the game (Prism → Edit Instance → Settings → Java → Memory), the same minimum and maximum:

  | Computer RAM | Give the game |
  |---|---|
  | 8 GB | not recommended |
  | 16 GB | 8 GB, without shaders, Distant Horizons off or short |
  | 24 GB | 12 GB |
  | 32 GB or more | 16 GB |

  With 8 GB the game runs, but without headroom: on the test computer the heap stayed 85–91% full the whole time (details in the hardware guide below).

<details>
<summary><b>How to switch to Java 21 with ZGC</b></summary>

Edit Instance → Settings → Java:
1. Java installation: pick Java 21. If you don't have it, use Prism's Java download button (Temurin or Microsoft OpenJDK 21).
2. Tick *Skip Java compatibility checks*: Prism thinks 1.20.1 needs Java 17.
3. JVM arguments: `-XX:+UseZGC -XX:+ZGenerational`. Optionally add `-XX:ReservedCodeCacheSize=1024M -XX:NmethodSweepActivity=1` so the game doesn't spend a minute "warming up" after a long pause.
4. Memory: the same minimum and maximum, from the table above.

</details>

<details>
<summary><b>Hardware guide: what to expect and which settings to use</b></summary>

> **Honestly:** everything was tested on one computer — the author's laptop: Intel Core i7-13700H, NVIDIA GeForce RTX 4060 Laptop (8 GB), 32 GB RAM, Windows 11. Only the "Mid" column was measured; "Budget" and "High-end" are estimates, not measurements.
> Playing on other hardware? Share your specs, settings and FPS in an [issue](../../issues) — it will help fill in the table.

**The first start and the first 15–20 minutes in a new world are slow for everyone. That's normal.**
Java loads thousands of classes for the first time; the world is generated as you move (nothing is pregenerated); Distant Horizons builds its distant terrain (LODs) from scratch; some mods build their indexes once. It settles after that, and most of it can be done in advance with Chunky (below).

| | Budget (estimate, not measured) | Mid — tested | High-end (estimate, not measured) |
|---|---|---|---|
| Example hardware | 6-core CPU, GTX 1660 / RX 6600 class, 16 GB RAM | i7-13700H, RTX 4060 Laptop 8 GB, 32 GB RAM | 8+ core desktop CPU, RTX 4070 class or better, 32 GB+ RAM |
| Memory for the game (Min = Max) | 8 GB | 16 GB | 16 GB |
| Java | 21 + ZGC | 21 + ZGC | 21 + ZGC |
| Shader | none | Solas 3.9 | Solas or Bliss |
| Distant Horizons | off, or 64 chunks | on, 192 chunks, quality High | on, 256 chunks |
| GGTU render scale | 0.6–0.7 | 0.8 | 1.0 (or upscaling off) |
| Render / simulation distance | 6 / 6 | 8 / 8 | 10 / 8 |
| Graphics, particles | Fast, Minimal | Fast, Decreased | Fancy, All |
| FPS limit | 60 | 70 | to taste |

Where: memory — Prism → Edit Instance → Settings → Java; shader — Options → Video Settings → Shader Packs; Distant Horizons — the DH button in Video Settings → LOD distance; GGTU — Mod Menu → GGTU → Render scale.

**What was measured on the test laptop** (from the addon's freeze log; "long frame" = over 70 ms, "server stall" = a game tick over 0.25 s):
- **16 GB, Java 21 + ZGC, Solas + Distant Horizons 192, the author's explored world, two sessions of 2 and 4.4 hours:**
  - the first 5 minutes after entering the world: 244–361 long frames and 8–13 server stalls (Java loading classes, chunks and LODs loading, the heap filling up) — this repeats a little on every start;
  - after that: 2.6–4.4 long frames a minute, mostly single 0.1–0.8 s hitches; 14–21 server stalls in the whole session, the longest 0.8 s; garbage collection behind about 5 s of long frames in 4 hours.
- **8 GB, Java 17 as Prism sets it (G1, no flags), Solas + Distant Horizons 192, a fresh install, a brand-new world, flying over new land in creative, 28 minutes.** This is a first run, not steady play, so it can't be compared one-to-one with the line above:
  - memory: the heap stayed 85–91% full and the garbage collector ran about once a second (70 pauses a minute, the longest 0.34 s) — a constant small stutter, but garbage collection was behind only about 3 s of the long freezes;
  - the big freezes were first-run work and flying: chunk generation 35 s of server stalls (one of them 19 s), first-time class loading 24 s, mob pathfinding 82 s (68 stalls, up to 7 s) and mob spawning 22 s over freshly generated land;
  - the computer had only 2–4 GB of RAM left: with an 8 GB heap the game took 14–16 GB in total (shaders, Distant Horizons and mods also use memory outside the heap) and other programs were open;
  - 37–48 FPS in the overworld and 16–24 FPS in the Nether's Kingdom of Vaaz (on the screenshots).

So: 8 GB works but leaves no room; give the game 16 GB if the computer has 32 GB, and keep enough RAM free for Windows and other programs.

**Pregenerate the world with Chunky** (optional, once, 15–30 minutes). Chunky generates the terrain around spawn in advance, so the game doesn't do it while you play, and Distant Horizons then builds its LODs from real terrain.
Chunky together with Distant Horizons and C2ME crashes the world on load, so Distant Horizons has to be out of the game while Chunky runs:
1. Turn the addon's pre-launch command off for this time (Edit Instance → Settings → Custom commands → untick), otherwise packwiz puts Distant Horizons back at start.
2. Move `distanthorizons-*.jar` from `mods/` to any folder outside `mods/`. Download [Chunky](https://modrinth.com/plugin/chunky) for Fabric 1.20.1 into `mods/`.
3. Enter the world, stand at spawn and run `/chunky center`, `/chunky radius 1000`, `/chunky start`. On the test laptop about 17,000 chunks took 17 minutes.
   - The commands need cheats. If the world doesn't have them: Esc → Open to LAN → Allow Cheats: ON (until you quit). With the world open to LAN the game also doesn't pause in the Esc menu, so generation keeps going.
4. When Chunky says it's done, quit the game, delete Chunky, put the Distant Horizons jar back into `mods/` and turn the pre-launch command on again.

</details>

## Installation

<details>
<summary><b>Step by step</b> (the same 2 steps as at the top, with details)</summary>

1. **Install Prominence II 4.3.1** in Prism: Add Instance → Modrinth (the addon is checked against the Modrinth build) → "Prominence II: Hasturian Era", version **4.3.1**. Start it once to the main menu, then close the game and **Prism**.
   - With the Modrinth version you don't need to install the FTB mods (Quests, Library, Teams, XMod) by hand: the addon installs them.
2. **Run the installer:** download `prominence-addon.jar` from the [Releases](../../releases) of this repository and open it with a double click.
   - The window finds Prism: the installed one (`%APPDATA%\PrismLauncher`), a portable one at the top of a drive (`D:\PrismLauncher`, `D:\Games\PrismLauncher`) or the one the jar lies in. Otherwise press **Choose the Prism folder…** and pick the folder with `prismlauncher.cfg`.
   - Pick the Prominence II instance and press **Install**. The installer copies itself into the instance's game folder and sets the pre-launch command (Edit Instance → Settings → Custom commands). The instance's settings before that are saved as `instance.cfg.prominence-backup`.
   - Prism must be closed: it keeps the instance settings in memory and would write the old ones back. The window checks it.
   - An instance that is not 4.3.1, or one with its own pre-launch command, gets a warning first; an own command comes back when the addon is removed.
   - Open the jar from Explorer, not through Prism: Prism's Import takes only modpacks. The window is dark, English or Russian by the system language, with an RU / EN switch.
   - **An old Java opens jars** (often Java 8): the installer finds a Java 17 or newer on its own (Prism's, `JAVA_HOME`, the usual install folders) and restarts with it. If there is none at all, a window says where to get one (Prism: Settings → Java → Download Java, or adoptium.net).
   - **A double click opens nothing** (or opens an archive program): no Java is registered for `.jar` files. Put `install-prominence-addon.bat` from the same release next to the jar and run it: it finds Java 17 or newer (the one Prism downloaded or is set to use, then `JAVA_HOME`, then `PATH`) and opens the window with it. Windows may warn about an unknown publisher: More info → Run anyway. The file is short and readable in Notepad.
3. **Download by hand (optional):** the gun pack **[TacZ] Gunpowder Revolution: Great War** — [file page on CurseForge](https://www.curseforge.com/minecraft/customization/tacz-gunpowder-revolution-great-war-gunpack/files/9078257), file `GunpowderRevolution_gunpack v1.5.4hf1_1.zip`. Its author forbids downloads by third-party programs, so packwiz cannot fetch it. Put the zip as is into the `tacz/` folder inside the game folder; the installer's buttons open the page and that folder. The game works without it, there are just no World War I guns (their recipes and loot are already in the addon).
4. **Start the game.** The first start takes longer than usual: about 100 mods (1–2 GB) are downloaded and the script translates the quests and settings. Report: `logs/prominence-addon.log`.
5. **Pick the language in the game:** Options → Language (English or Russian). The addon's language-dependent parts follow it from the next start.

If anything goes wrong (no internet, a failed download, a script error), the game still starts — without updating the addon this time; the reason is in the log.

</details>

<details>
<summary><b>By hand, without the installer</b></summary>

1. Open the game folder: right-click the instance → Folder (the `minecraft` or `.minecraft` folder inside the instance).
2. Put `prominence-addon.jar` from [Releases](../../releases) there. `packwiz-installer-bootstrap.jar` is no longer needed: since launcher 1.1.0 the official one (MIT, unchanged) is inside `prominence-addon.jar`.
3. Edit Instance → Settings → Custom commands → tick the box and enter in **Pre-launch command**:

   ```
   "$INST_JAVA" -jar "$INST_MC_DIR/prominence-addon.jar"
   ```

</details>

<details>
<summary><b>What the script changes on your computer</b></summary>

Before every start `prominence-addon.jar`:
1. Updates the addon files with packwiz.
2. Moves the mods the addon replaces or removes into `mods-disabled/` (list and reasons in [MODS.md](MODS.md)). It deletes nothing and touches only the mods on the list.
3. Translates quests, skill trees and menus: an English string is replaced with a reference to its translation. The English text stays: for quests and menus in the local resource pack `Prominence_RU_local`, for skill trees right in the file as the fallback.
4. Changes single setting values, not whole files: AE2 channels, entity model LOD distance and so on. **If you changed such a value yourself, the script leaves it alone** and writes that to the log.
5. Builds local datapacks from your own mod files: books in structures and loot tables in the current language mode (`Prominence_RU_local`; Russian, or our lore books in English plus translation keys for Patchouli book titles) and the TaCZ gun smith recipe balance (`Prominence_tacz_balance_local`). The repository holds only our numbers, not other people's recipes.
6. Draws the pictures that cannot be shared ready-made because they are made from other people's textures: the firearms skill tree icons (from TaCZ) and the forge picture for a quest. They go into the local resource pack `Prominence_RU_local`.
7. Follows the language switch (`config/prominence-addon.json`): loading-screen tips, the books datapack and the Russian AE2 guides pack (`Prominence_RU_guides`) are switched on or rolled back when the mode changes.
8. Sets key bindings once (the layout and the conflict fixes are in [docs/CONTROLS.md](docs/CONTROLS.md)), only where you still have the pack default. **Keys you rebound yourself are left alone**; every change is written to the log.

Every file it changes is copied to `prominence-addon/backup/` before the first change. Nothing is applied twice; the state is kept in `prominence-addon/state.json`.

</details>

<details>
<summary><b>Updating and rolling back</b></summary>

**Updating**
- **The addon** updates itself when the game starts.
- **Don't press Update in Prism for this pack.** Updating Prominence overwrites settings and quests, and the addon may no longer match the new version. New Prominence versions get their own addon release.
- If you did update or reinstall Prominence, apply the addon once more: start with the command
  `"$INST_JAVA" -jar "$INST_MC_DIR/prominence-addon.jar" --reapply`, then put the normal command back.

**Removing.** Close Prism, open `prominence-addon.jar` with a double click again, pick the instance → **Remove the addon**. It rolls the addon back (`--uninstall` below), puts the instance's previous pre-launch command back and deletes the launcher.

**Rolling back by hand.** Put one of these into the Pre-launch command, start the game once, then remove the command.

| Command | What it does |
|---|---|
| `"$INST_JAVA" -jar "$INST_MC_DIR/prominence-addon.jar" --rollback` | restores files from `prominence-addon/backup/` and mods from `mods-disabled/`, deletes the local packs; the addon stays off until `--enable` |
| `... --uninstall` | the same + moves every file packwiz installed into `prominence-addon/uninstalled/` |
| `... --enable` | turns the addon on again after a rollback |
| `... --status` | writes the state to the log |

You can also run them from a terminal in the game folder: `java -jar prominence-addon.jar --rollback`.

</details>

<details>
<summary><b>Recommended settings (the script doesn't change these)</b></summary>

| What | Where | Advice |
|---|---|---|
| Language | Options → Language | Russian; Language Reload keeps English as the fallback |
| Shader | Options → Video → Shader Packs | Solas 3.9 (Solas, Photon and Bliss come from Modrinth, with our settings files) |
| Memory | Prism → Settings → Java | see the table in Requirements |
| FPS counter | Sodium Extra → Extra Settings → Show FPS | to taste |
| Simply Swords hit volume | `config/simplyswords/general.toml`, `weaponImpactSoundsVolume` | 0.8 instead of 0.3 |
| AE2 terminal | in game, terminal size button | medium |
| Chunk updates | Sodium → Performance → Defer chunk updates | turn off on a fast CPU if chunks appear late |

</details>

<details>
<summary><b>For developers</b></summary>

- `mods-src/` — sources of our mods. Build: `set PROMINENCE_MC=<minecraft folder of an instance with the pack and the addon>` and `python build.py` in the mod's folder (JDK 21; the `JAVAC` variable points to its `javac`). The jars land in `build/libs/` (reproducible: same sources, same bytes).
- `scripts/addon-tool/` — the launcher (entry `launcher/boot/Boot.java` built for Java 8: finds a Java 17+ and restarts with it; also the installer window on a double click: `Installer.java`, `InstallerWindow.java` on FlatLaf, `Prism.java`; without a window `--list`, `--install=<instance>`, `--remove=<instance>`), `install-prominence-addon.bat` and the core of the install script (Java 17, no dependencies). Build: `python scripts/build_tools.py`; the core takes its version from `pack/pack.toml`.
- `scripts/gen_addon_data.py` — builds the core's data from a translated instance and the original `.mrpack`: setting patches, book dictionaries, skill tree and menu keys. No Prominence text in the output, only hashes of English strings.
- `scripts/gen_tacz_balance_patches.py` — the TaCZ recipe balance as numbers; `scripts/release_entries.py --tag vX.Y.Z` — packwiz entries for the jars in Releases; `scripts/gen_mods_md.py` — MODS.md and MODS.ru.md.
- `resourcepack/tools/` — translation tools (`modnames.py` and `propernames.py` check mod and proper names); `datapacks/tools/` — datapack and TaCZ balance generators.
- `pack/` — the packwiz pack; the built translation is in `pack/resourcepacks/Prominence_RU/`, datapacks in `pack/config/paxi/datapacks/`.
- `scripts/gen_keys.py` — the key preset (`pack/prominence-addon/keys.json`): the author's layout plus conflict fixes; `scripts/gen_controls.py` — docs/CONTROLS.md and CONTROLS.ru.md from it.
- `docs/CHANGES.md` — what the addon changes compared to the original.

**Security**

- Found a vulnerability in the launcher, the core, auto-update, packwiz hashes or our mods? Report it privately, not in a public issue: see [SECURITY.md](SECURITY.md).

**Branches, CI and releases**

- All work goes to `dev`. `main` is protected: no direct pushes (admins too), no force pushes or deletion; changes come only through a pull request from `dev` (the CI fails a PR from any other branch), and the PR can be merged only when the **Build** check is green and the branch is up to date with `main`.
- CI (`.github/workflows/Build.yml`, on every push to `dev`/`main` and on PRs): `resourcepack/tools/lint_ru.py` without an instance, Python syntax of all scripts, `python scripts/build_tools.py`, and `python scripts/check_pack.py` (packwiz: `pack.toml` → `index.toml` → every file, files missing from the index, metafiles; the built core against the released one as a warning). `mods-src/` is not built in CI: it needs the remapped Minecraft jar and mod jars from an instance; build it locally (see above).
- Run the same locally before pushing: `python -X utf8 resourcepack/tools/lint_ru.py` and `python scripts/check_pack.py` (after any change in `pack/`: `packwiz refresh` in `pack/`).
- Release: on `dev` set the version in `pack/pack.toml`, build the jars, `python scripts/release_entries.py --tag vX.Y.Z`, publish a **pre-release** `vX.Y.Z` with the jars and the CurseForge edition (`python editions/curseforge/build.py`, see [CONTRIBUTING](CONTRIBUTING.md)), test the menu in both languages → open a PR `dev` → `main`, wait for green CI, merge → move the tag to the merged commit and remove the pre-release mark → `git checkout dev && git merge --ff-only origin/main` so `dev` contains the merge commit.

</details>

## Also on CurseForge: a translation-only edition

For players who install Prominence II from CurseForge and want only the Russian translation, without the addon's changes: the mod `prominence_ru`, one client-side jar built from this addon's translation and released with it ([editions/curseforge](editions/curseforge)). It turns itself off when the addon is installed. Bugs and mistakes go here, to [issues](https://github.com/DoShyRaGg/prominence2-ru-addon/issues).

<details>
<summary><b>How this is developed and tested</b></summary>

- **Who does what.** I write the plan and the requirements and decide what gets released. The code and the smoke tests are written by AI agents (Claude Code).
- **Review.** New code is reviewed by several agents on different models; Opus brings their findings together. The final decision is mine.
- **Branches.** Work goes to `dev`. `main` is protected and changes only through a pull request from `dev` with green CI.
- **CI** (`.github/workflows/`): translation linter, Python and JSON syntax, translation overrides check, build of the core and the launcher, packwiz hashes, the CurseForge edition made from the base; on a release, the edition jar is checked against its sha256 and the release's commit.
- **Tests.** Launch to the main menu in English and Russian through a wrapper with timeouts that stops at the first crash; a player update test (old version to new, the way Prism does it); joining the official server with Lite. These scripts are local tools, not in the repository. The hands-on UX check in the game is mine, before every release that changes the pack.
- **Releases.** Pre-release, then the downloaded files are checked against sha256/sha512, then the release. Moves to a new Prominence II version follow [docs/PORTING.md](docs/PORTING.md).
- **Freeze logger.** Smooth Frames (`mods-src/smooth`, `FreezeRecorder`) writes every frame or server tick over the threshold from its config to `logs/prominence_freezes.log`, with what the game was doing at that moment. It only observes and changes nothing in the game; it is a diagnostic tool and changes only on my decision.

</details>

## License

See [LICENSE](LICENSE). It has two parts:
- **MIT** — only our code and our own content: the mods in `mods-src/` and `editions/`, the install script, scripts and generators, documentation, our quest chapters and skill trees, lore books, pictures.
- **Translations** (lang files, book pages, advancements, texts in datapacks and in the addon's dictionaries) — **not MIT**: our contribution, the translation itself, is under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). © 2026 DoShyRaGg — translation; the rights to the original texts belong to their authors (Prominence II and the mods). The translations are unofficial. A translation is removed at its author's request.

Prominence II, the mods, gun packs and shaders belong to their authors and are downloaded from their own pages under their own licenses.

`prominence-addon.jar` carries, unchanged, the official [packwiz-installer-bootstrap](https://github.com/packwiz/packwiz-installer-bootstrap) 0.0.3 (MIT; inside it minimal-json, MIT, and Apache Commons CLI, Apache 2.0) and the classes of [FlatLaf](https://www.formdev.com/flatlaf/) 3.8 (Apache 2.0, the installer window's look); the notices and the Apache license text are in the jar, `META-INF/THIRD_PARTY_NOTICES.txt` and `META-INF/licenses/`.
