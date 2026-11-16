# Source and maintenance

Imported on **16 November 2026** from `abdallah-shehawey/dotfiles-linux`:

| Source commit | Contents |
|---|---|
| [bf888978](https://github.com/abdallah-shehawey/dotfiles-linux/commit/bf8889786db96cdb2932e199145bcc3f749b31c0) | Four game launchers, controller tools, rumble-booster source, performance fixes and AI runbook |
| [97998c94](https://github.com/abdallah-shehawey/dotfiles-linux/commit/97998c9467342d2d53712ae187293400b1800822) | Installer/checker, Steam artwork, settings presets, shortcut updates and expanded guides |

The original work was committed by Abdallah Shehawey with Claude Opus 5.5
credited in those commits. This port records the source explicitly; it does
not replay or modify those commits.

## Adaptations for Gaming-on-Linux

- Repository paths and AI prompts point here. The profile's README explains
  hardware assumptions, shared-directory conflicts and historical test results.
- `files/steam/add-game.py` contains the shared shortcut implementation.
  The profile's `tools/steam/steam-shortcut.py` delegates to it with
  `/media/Games` as its default; the generic workflow keeps `~/Games`.
- Shortcut updates keep the existing appid, collections and Steam metadata;
  read-only `show` reports artwork and Steam Input state. Both workflows use
  the same implementation for custom launchers, icons and window classes.
- Steam's running-state check happens before artwork/icon writes as well as
  before VDF saves. Icon-cache refresh is optional if its command is absent.
- The generic Wine setup disables the menu builder on its first invocation,
  before a registry override exists, matching the profile's startup fix.
- Controller JSON inspection does not save guessed maps in either workflow,
  so diagnostics remain read-only even when an unknown controller is connected.
- Sample dock entries use unsigned Steam run IDs and no forced NVIDIA
  environment; generated entries use the machine's actual shortcut IDs.

Other profile launchers and settings retain the original machine defaults.
The generic workflow retains its CPU/GPU detection, SDL3 fallback and opt-in
60 Hz behavior. When porting future changes, compare these differences rather
than replacing `files/common/` wholesale.

## Validation

`python3 -m unittest discover -s tests -v` exercises the Steam helper and
read-only controller inspection in a temporary home, and checks PES settings
edits on copies. CI also checks shell
and Python syntax and compiles the rumble-booster C source. These checks do
not start Steam, Wine or a game, change display/power settings, or establish
gameplay compatibility. Play tests and reported timings in the imported
guides refer to the original laptop.
