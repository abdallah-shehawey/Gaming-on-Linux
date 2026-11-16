# Game profiles: Wine, Steam and controllers

Launchers, Steam artwork, settings presets and repair guides for four Windows
games. Imported from the gaming setup in
[dotfiles-linux](https://github.com/abdallah-shehawey/dotfiles-linux/tree/97998c9467342d2d53712ae187293400b1800822/games),
recorded on a Fedora laptop in November 2026. See [SOURCE.md](SOURCE.md) for
provenance and changes made for this repository.

| Game | Included setup | Guide |
|---|---|---|
| eFootball PES 2021 | Launcher, 60 Hz session, controller rumble, screen and graphics settings | [PES 2021](pes-2021/README.md) |
| PES 2019 | DXVK GPU identification, hybrid-CPU loading helper, build-specific stack fix, Arabic commentary settings | [PES 2019](pes-2019/README.md) |
| Blur | 32-bit DXVK setup and per-game Microsoft VC++ 2008 override | [Blur](blur/README.md) |
| WWE 2K Battlegrounds | Bootstrap launcher handling, DXVK and graphics settings | [WWE](wwe-2k-battlegrounds/README.md) |

Shared guides: [controllers and player order](controllers/README.md) ·
[performance and measurements](performance/README.md) ·
[AI setup and repair runbook](AI-PROMPT.md).

## Compatibility

This is a reference setup for **Fedora, GNOME on Wayland, Intel i7-12700H,
NVIDIA RTX 3050 Ti and a 2560×1440 / 165 Hz display**. The launchers pin games
to logical CPUs `0-11`, request NVIDIA offload and temporarily switch GNOME
displays toward 60 Hz. Settings presets use 2560×1440. These values need review
on a different machine; adaptation instructions are in
[the runbook](AI-PROMPT.md#1-the-machine).

For other games or distributions, start with the
[generic numbered setup](../README.md). That workflow detects CPU topology,
uses `~/Games` and one `~/.wine-games` prefix. This profile defaults to
`/media/Games`, uses `~/.wine` for PES 2021 and `~/.wine-games` for the other
three. Existing prefixes can contain other applications.

**Choose one set of launchers for a games folder.** Both workflows install a
`common/` directory and share controller/GameMode configuration. Running the
profile installer over the generic setup in the same games folder replaces
shared launchers with the profile versions; running `3-setup.sh` afterwards
replaces them again. The profile installer backs up files it replaces.

The PES 2019 executable patch only accepts the recorded entry-point bytes;
it refuses unknown builds and supports `revert`. The reported loading times
and controller results are observations from the reference machine. The
per-game guides retain their original verification limits, including gameplay
that was not checked.

## Check and install

Open a terminal in this repository, then:

```bash
cd games
./check.sh                   # read-only; reports missing pieces and repair hints
./install.sh --help          # options, without installing
# After reviewing Compatibility and closing Steam (Steam > Exit):
./install.sh
./check.sh
```

The installer copies launchers, builds the SDL2 rumble helper, creates missing
Wine prefixes, configures controllers, restores missing settings and adds or
updates the Steam shortcuts with artwork. It can apply the known PES 2019
stack patch. It never runs `sudo` or downloads packages or games itself;
missing prerequisites are printed as commands for you to run. A run with
outstanding tasks exits with status 1.

| Option | Effect |
|---|---|
| `--no-steam` | Skip changes to the Steam library |
| `--restore-settings` | Also overwrite existing in-game settings with the supplied presets; back up replaced files |
| `GAMES_DIR=/path/to/Games ./install.sh` | Use another games folder; pass the same variable to `check.sh` |

Backups: `~/.cache/wine-games/install-backup-<date>/` for installed files and
`~/.cache/wine-games/steam-backup-<date>/` for Steam configuration. Steam must
be fully closed while its shortcuts are edited. `check.sh` checks setup state;
press Play and test each game's graphics, controls and vibration separately.

بالعربي: القسم ده فيه إعدادات الألعاب الأربع زي ما اتوثّقت على الجهاز الأصلي.
اقرأ توافق الأجهزة فوق، وبعدها `./check.sh` يوضح الناقص و`./install.sh` يثبّته
بعد ما تقفل Steam. لو جهازك مختلف، ابدأ بالشرح العام في
[README-ar.md](../README-ar.md) وراجع القيم الخاصة بالبروسيسور والكارت والشاشة.

## Use with an AI assistant

Paste this into an assistant that can access the local repository:

```text
Read games/README.md and games/AI-PROMPT.md in my Gaming-on-Linux repository.
Check compatibility with my machine before applying the reference profile.
Read the README for each game I want to set up. Check what is missing first,
then repair it. Ask before privileged commands, downloads, changing saves
or starting games. Report what you verified and what still needs a play test.
```

For one game, add `Only fix <game name>.`

## Repository map

| Path | Purpose |
|---|---|
| [install.sh](install.sh), [check.sh](check.sh), [lib.sh](lib.sh) | Installer, read-only diagnostics and shared game table |
| [common/](common/) | Launchers, controller app/mapping, session management, PES 2019 helpers and rumble-booster source |
| [pes-2021/](pes-2021/) | PES 2021's launcher and session files, installed alongside its executable |
| `<game>/art/` | Cover, wide capsule, hero, logo and icon for each Steam shortcut |
| `<game>/settings/` | Reference screen/graphics settings; PES includes system-settings save containers for commentary and graphics |
| [config/](config/) | GameMode configuration, Twin USB button map and sample hidden dock entries |
| [tools/steam/steam-shortcut.py](tools/steam/steam-shortcut.py) | Profile entry point to the shared [Steam tool](../files/steam/add-game.py), defaulting to `/media/Games` |
| [tools/pes-settings-dat.py](tools/pes-settings-dat.py) | Read/change PES resolution and full-screen flags with a backup |

The games, game executables, installers, language packs and career/progress
saves are not included. You supply your own game files. The system-settings
containers and artwork are the files already published with the source profile.
The `.desktop` files in `config/applications/` are reference examples:
`install.sh` generates entries with the actual shortcut IDs on your machine.
