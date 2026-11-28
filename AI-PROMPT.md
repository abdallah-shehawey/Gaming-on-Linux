# AI instructions: Windows games on any Linux computer, from Steam

> **For the human.** Open any AI assistant that can run commands on your computer
> (Claude Code, Cursor, Copilot agent, Gemini CLI, ...) and paste this:
>
> ```text
> Read AI-PROMPT.md in the Gaming-on-Linux repository and follow it exactly
> (https://github.com/abdallah-shehawey/Gaming-on-Linux; clone it if it is not
> on this computer yet). Goal: my Windows games start from the Steam library
> with Play, run smoothly, and all my controllers work. Ask me before anything
> that needs my password, downloads something, or deletes something.
> ```
>
> For one game, add: `Only set up <game name>; its folder is <path>.`

---

## 0. Read this first (for the AI)

This repository has two parts. Pick the right instructions before you do anything:

| Situation | Follow |
|---|---|
| The owner's own laptop: `/media/Games/common/play-pes2019.sh` exists, or the person talks about PES 2021, PES 2019, Blur or WWE 2K Battlegrounds set up in `/media/Games` | [games/README.md](games/README.md) (read its Compatibility part first), [games/AI-PROMPT.md](games/AI-PROMPT.md) and the README of each game in `games/` |
| Anyone else, any game, any distro | **This file**, with the scripts at the top of this repository |

Never run both setups on the same games folder: `games/install.sh` and
`3-setup.sh` each install their own `common/` launchers and replace the other's
(see [games/README.md](games/README.md#compatibility)). The generic setup uses
`~/Games`, the four-game profile `/media/Games`.

This file drives the generic package: numbered scripts that install the
programs, apply the performance fix, make one shared Wine setup with DXVK and
controllers, and put each game in the Steam library. The scripts do the work;
your job is to run them in order, answer their questions the right way, read
their output, and fix what is left. [README.md](README.md) explains every step
for a human, with the manual way of doing each one: read it when a script fails.

[games/](games/) is a worked example: four real games set up and debugged in
depth on one Fedora laptop, with every fix measured. When a game here behaves
like one of them (white screen, very slow start, crash inside a Wine DLL,
launcher that exits at once), read that game's README for the cause and the fix.

### 0.1 Rules you must follow

1. **Never run anything as root yourself.** Steps 1 and 2 use `sudo`, which
   needs the person's password. Ask them to run those scripts themselves in a
   Terminal opened in this folder, or give them the exact command in a code
   block, say in one line what it does, and wait until they say it is done.
   Then check the result yourself.
2. **Never delete.** Move things to the Trash with `gio trash <path>`. The
   person empties the Trash.
3. **Back up a file before you edit it**: `cp -a FILE FILE.bak-$(date +%Y%m%d-%H%M%S)`.
4. **Steam must be fully closed** before anything edits Steam's files (steps 3
   and 4 do). Steam rewrites them when it exits and the change is lost. Check
   with `pgrep -x steam || pgrep -x steamwebhelper` (no output = closed). To
   close it: `steam -shutdown`, then wait until the check prints nothing.
5. **Ask before** downloading anything (winetricks downloads from Microsoft and
   NVIDIA; game pictures come from steamgriddb.com), installing packages,
   touching game saves, or starting a game.
6. **Do not download games, cracks or game files.** The person provides the
   game folders. Do not look for a game online.
7. **Killing a game:** `WINEPREFIX=~/.wine-games wineserver -k`. Never
   `pkill -f <name>`: it can match and kill your own shell.
8. **Never claim something works without checking it.** Say what you checked
   and what you could not check (for example "did not play a full match").
9. Reply in the person's language.

### 0.2 The scripts

Run them from this folder (`./name.sh`). They print `✓` for done, `!` for
worth a look, `✗` for a stop with the reason, and log everything to
`~/.cache/wine-games/setup.log`.

| Script | What it does | Needs the password | Questions it asks (it reads the answer from the keyboard) |
|---|---|---|---|
| `1-install-programs.sh` | Steam, Wine, winetricks, GameMode, GTK 4 + libadwaita, SDL3; offers the NVIDIA driver. Fedora, Debian/Ubuntu/Mint, Arch families | yes: the person runs it | the password; whether to install the NVIDIA driver |
| `2-performance-fix.sh` | Puts the user in the `gamemode` group, writes `~/.config/gamemode.ini`. Needs a restart after | yes: the person runs it | the password |
| `3-setup.sh` | `~/Games` and `~/Games/common` (launchers), `~/.wine-games` with DXVK, the controller setup, Controller Settings in Steam | no | "Start clean?" if `~/.wine-games` already exists (yes = old one to the Trash); "Close Steam now?" if Steam is open |
| `4-add-game.sh "<exe>" "<name>" [cover] [hero] [logo] [icon]` | Puts one game in the Steam library (Steam Input off, overlay off, pictures, dock icon) | no | "Close Steam now?"; "Add it from where it is anyway?" if the exe is outside `~/Games` |
| `fix-game.sh [winetricks item]` | A menu of extra pieces (Visual C++, DirectX extras, PhysX, .NET, install a setup.exe, use Microsoft's copy of one DLL), or one winetricks item directly | no | the menu number; downloads: ask first |
| `check.sh` | Shows what is ready and what is missing. Changes nothing | no | none |
| `uninstall.sh` | Undoes steps 3 and 4 (games out of Steam, `~/.wine-games` to the Trash) | no | ask the person before you run it |

To answer a script's question without a keyboard, pipe the answer in, for
example `printf 'n\n' | ./3-setup.sh`. Decide the answer with the person when
it moves something to the Trash.

---

## 1. Look before you change anything

```bash
. /etc/os-release; echo "$PRETTY_NAME"      # which Linux
lspci | grep -iE 'vga|3d|display'           # which graphics cards
./check.sh                                   # what is already done
```

`check.sh` has one part per step. Start at the first step that has a `✗`.

If the person tried running Windows games before (old `~/.wine-games`, games
added to Steam by hand, Lutris / Bottles / Heroic installs), go through
README → [Start clean](README.md#start-clean) with them first. Ask before you
trash anything; `~/.wine` may hold their other Windows programs.

## 2. Step 1: programs

Ask the person to run `./1-install-programs.sh` in a Terminal opened in this
folder (it asks for their password; nothing shows while they type it). On a
distro the script does not know, use README → [Doing it by hand](README.md#doing-it-by-hand).

If it installed the NVIDIA driver, the computer needs a restart after a few
minutes (the driver builds first; the script says so).

**Check:** `./check.sh` → every line under "Step 1" is `✓`.

## 3. Step 2: performance fix

Ask the person to run `./2-performance-fix.sh`, then **restart the computer**
(log out is not always enough).

Why: many games do "split locks" all the time and the kernel slows them down
for it, which shows up as stutter. GameMode switches that slowdown off only
while a game runs, but only for users in the `gamemode` group.

**Check:** `./check.sh` → both lines under "Step 2" are `✓`. During a game,
`cat /proc/sys/kernel/split_lock_mitigate` prints `0` (it prints `1` with no game).

## 4. Step 3: shared setup (once)

1. Close Steam (rule 4).
2. If `~/.wine-games` exists, ask the person whether to start clean. Then run
   `printf 'y\n' | ./3-setup.sh` (start clean) or `printf 'n\n' | ./3-setup.sh`
   (keep it). If it does not exist, just `./3-setup.sh`.
3. If Steam was never opened on this computer, the script opens it and waits:
   tell the person to sign in, wait until Steam is fully open, then close it
   from **Steam → Exit**. The script goes on by itself.

**Check:** `./check.sh` → every line under "Step 3" is `✓`, and Controller
Settings shows in the Steam library.

## 5. Step 4: each game

1. Ask the person where the game is. A ready folder (it has the game's `.exe`)
   goes into `~/Games/<folder>` on the computer's own drive (not a USB stick).
   A `setup.exe` gets installed with `./fix-game.sh` → **6**, then the game is
   under `~/.wine-games/drive_c/...`.
2. Find the exe that starts the game (not `setup.exe`, not an uninstaller).
   If the game has a launcher that starts the real exe and exits, using the
   launcher is fine: `play.sh` waits for the real game.
3. Close Steam (rule 4), then add it. Empty quotes mean "no picture":
   ```bash
   ./4-add-game.sh "$HOME/Games/<folder>/<Game>.exe" "<Name in Steam>" "" "" "" ""
   ```
   With pictures, give their paths in the order cover (600x900), hero
   (1920x620), logo, icon. They come from steamgriddb.com: ask the person
   before you download any, or let them pick and download the ones they like.
4. Ask the person to press **Play** in Steam and tell you what happens. Then
   read the game's log: `~/.cache/wine-games/<exe name without .exe>.log`.

**Check:** `./check.sh` → the game is listed under "Step 4", and the person
says it starts and runs.

## 6. When a game needs more

Most games need nothing. Otherwise, from the log and what the person sees:

| Symptom | Fix |
|---|---|
| Closes at once, or `MSVCP140` / `VCRUNTIME140` / `concrt140` missing | `./fix-game.sh vcrun2022` (download: ask first) |
| An older game: `MSVCR100` / `MSVCR120` / `MSVCP90` missing | `./fix-game.sh vcrun2008 vcrun2010 vcrun2013` |
| `d3dx9_43` / `d3dcompiler_47` / `xinput` missing | `./fix-game.sh d3dx9 d3dcompiler_47 d3dx11_43` |
| Asks for PhysX | `./fix-game.sh physx` |
| A launcher asks for .NET Framework | `./fix-game.sh dotnet48` (about 15 minutes) |
| Crashes inside one of Wine's own DLLs (the log names it, e.g. `msvcr90`) | `./fix-game.sh` → **7** (Microsoft's copy of that DLL for this game only). Example: [games/blur](games/blur/README.md) |
| Stutters every few seconds | Step 2 not active: `./check.sh`, then restart |
| Locked at 60 fps and moves unevenly on a 120 / 144 / 165 Hz screen | `GAME_60HZ=1` in a `game-options.sh` next to the exe (below) |
| Slow, or runs on the Intel / AMD built-in GPU | Laptop plugged in? With NVIDIA, `cat /proc/driver/nvidia/version` must work. `export DXVK_HUD=fps,devinfo` in `game-options.sh` shows which GPU is used |
| White or black window forever, NVIDIA card | DXVK tells some games the NVIDIA card is an AMD one. `export DXVK_CONFIG="dxgi.hideNvidiaGpu = False"` in `game-options.sh`. The full story: [games/pes-2019](games/pes-2019/README.md) |
| The game ships its own DLL (e.g. `d3d9.dll`) that must be used | `export WINEDLLOVERRIDES="d3d9=n,b"` in `game-options.sh` |
| The game's own settings tool opens empty | Set screen and graphics inside the game. PES example: [games/tools/pes-settings-dat.py](games/tools/pes-settings-dat.py) |
| Online play with anti-cheat | Many anti-cheat games do not run on Linux at all. Say so; do not try to get around it |

**`game-options.sh`** (settings for one game): copy
`~/Games/common/game-options-example.sh` next to the game's exe as
`game-options.sh` and remove the `#` in front of the lines needed: `GAME_60HZ=1`,
`export DXVK_HUD=fps`, `export WINEDLLOVERRIDES="..."`, `GAME_ARGS="..."`.

If none of this fits: look up the game on <https://www.protondb.com> and the
Wine AppDB for known fixes (ask before downloading anything they mention), try
one change at a time, and read the log after each try.

## 7. Controllers

- Every game gets the same buttons and the same player order, set in the
  **Controller Settings** app (it is in the Steam library). Drag a pad in the
  PLAYERS strip to change who is Player 1. Details: README →
  [Controller Settings](README.md#controller-settings) and
  [games/controllers/README.md](games/controllers/README.md).
- Steam Input must stay **off** for these games (`4-add-game.sh` turns it off).
- A pad does nothing: unplug it and plug it back, open Controller Settings,
  try another port. `python3 -I ~/Games/common/pad_maps.py --json` lists the
  pads with their maps; `~/.cache/wine-games/pads.log` shows what each pad got
  at the last game start.

## 8. Final check and report

```bash
./check.sh
```

Everything you set up must be `✓`. Show its output to the person. Then tell
them, per game: what you changed, what you checked, and what is still **not**
checked. Ask them to press Play on each game once and tell you what happens.

If you found a fix for a game that is not in this file, tell the person
exactly what it was (symptom, cause, fix, how you checked), so they can pass
it on to whoever sent them this package.
