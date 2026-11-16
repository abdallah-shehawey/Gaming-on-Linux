"""Steam integration tests with synthetic VDF files in a temporary HOME."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'files/steam/add-game.py'
ICON = ROOT / 'games/blur/art/icon.png'


class SteamShortcutsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.games = self.home / 'Games with spaces'
        env = patch.dict(os.environ, HOME=str(self.home), GAMES_DIR=str(self.games))
        env.start()
        self.addCleanup(env.stop)
        spec = importlib.util.spec_from_file_location('steam_tool', TOOL)
        self.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tool)
        for mocker in (patch.object(self.tool, 'steam_running', return_value=False),
                       patch.object(self.tool.shutil, 'which', return_value=None)):
            mocker.start()
            self.addCleanup(mocker.stop)
        self.cfg = self.home / '.local/share/Steam/userdata/42/config'
        self.cfg.mkdir(parents=True)
        (self.cfg / 'localconfig.vdf').write_text(
            '"UserLocalConfigStore" { "Unrelated" "keep me" }\n')
        self.exe = self.games / 'A Game/Game.exe'
        self.exe.parent.mkdir(parents=True)
        self.exe.write_bytes(b'MZ-test-fixture')
        self.launcher = self.games / 'A Game/play-game.sh'
        self.launcher.write_text('#!/bin/sh\nexit 0\n')
        self.launcher.chmod(0o755)

    def run_tool(self, *args):
        output = io.StringIO()
        with patch.object(sys, 'argv', [str(TOOL), *map(str, args)]), contextlib.redirect_stdout(output):
            status = self.tool.main()
        self.assertEqual(status, 0, output.getvalue())
        return output.getvalue()

    def snapshot(self):
        return {str(p.relative_to(self.home)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.home.rglob('*') if p.is_file()}

    def test_generic_add_artwork_and_steam_input(self):
        self.run_tool('add', '--name', 'My Game', '--exe', self.exe,
                      *[v for kind in ('cover', 'wide', 'hero', 'logo', 'icon')
                        for v in ('--' + kind, ICON)])
        lib = self.tool.Library()
        item, = lib.items
        appid = item['appid'][1]
        self.assertGreaterEqual(appid, 0x80000000)
        self.assertEqual(item['Exe'], f'"{self.games}/common/steam-launch.sh"')
        self.assertEqual(item['LaunchOptions'], f'"{self.games}/common/play.sh" "{self.exe}"')
        self.assertEqual(item['AllowOverlay'], ('i32', 0))
        self.assertEqual(self.tool.steam_input_state(lib, appid), 'disabled')
        for suffix in ('p', '', '_hero', '_logo'):
            self.assertEqual((Path(lib.grid) / f'{appid}{suffix}.png').read_bytes(), ICON.read_bytes())
        local = (self.cfg / 'localconfig.vdf').read_text()
        self.assertIn('keep me', local)
        backups = list((self.home / '.cache/wine-games').glob('steam-backup-*/localconfig.vdf'))
        self.assertEqual(len(backups), 1)
        self.assertIn('keep me', backups[0].read_text())
        dock = self.home / '.local/share/applications/steam-game-my-game.desktop'
        self.assertIn(f'Exec=steam steam://rungameid/{(appid << 32) | 0x02000000}', dock.read_text())
        self.assertIn('NoDisplay=true', dock.read_text())

    def test_update_keeps_id_collections_metadata_and_unrelated_shortcut(self):
        old = self.tool.entry(0x81234567, 'My Game', 'old launcher', '/old/icon.png', {'0': 'Favourites'})
        old.update(LastPlayTime=('i32', 123456), CustomField='leave alone')
        other = self.tool.entry(0x87654321, 'Other Game', 'other launcher', '', {'0': 'Other'})
        original = self.tool.bin_dump({'shortcuts': {'0': old, '1': other}})
        (self.cfg / 'shortcuts.vdf').write_bytes(original)
        grid = self.cfg / 'grid'
        grid.mkdir()
        (grid / f'{old["appid"][1]}p.png').write_bytes(b'existing-cover')
        output = self.run_tool('add', '--name', 'My Game', '--exe', self.exe,
                               '--launcher', self.launcher, '--wmclass', 'RealGame.exe',
                               '--desktop-id', 'game-custom', '--icon-name', 'my-game', '--icon', ICON)
        self.assertTrue(output.startswith('UPDATED My Game (2166572391)'))
        lib = self.tool.Library()
        item, = lib.find('My Game')
        self.assertEqual(len(lib.items), 2)
        self.assertEqual(lib.find('Other Game'), [other])
        for key in ('appid', 'LastPlayTime', 'CustomField'):
            self.assertEqual(item[key], old[key])
        self.assertEqual(set(item['tags'].values()), {'Favourites', self.tool.TAG})
        self.assertEqual(item['LaunchOptions'], f'"{self.launcher}"')
        self.assertEqual((grid / f'{old["appid"][1]}p.png').read_bytes(), b'existing-cover')
        self.assertEqual((Path(self.tool.BACKUP) / 'shortcuts.vdf').read_bytes(), original)
        dock = self.home / '.local/share/applications/game-custom.desktop'
        self.assertIn('StartupWMClass=realgame.exe', dock.read_text())
        self.assertIn('Icon=my-game', dock.read_text())
        self.assertEqual((self.home / '.local/share/icons/hicolor/256x256/apps/my-game.png').read_bytes(),
                         ICON.read_bytes())

    def test_show_is_read_only_even_with_steam_running(self):
        self.run_tool('add', '--name', 'My Game', '--exe', self.exe)
        before = self.snapshot()
        with patch.object(self.tool, 'steam_running', return_value=True):
            data = json.loads(self.run_tool('show'))
        self.assertEqual(data['name'], 'My Game')
        self.assertEqual(data['steam_input'], 'disabled')
        self.assertFalse(any(data['art'].values()))
        self.assertEqual(before, self.snapshot())

    def test_mutations_refuse_open_steam_before_writing_any_files(self):
        for args in (('add', '--name', 'My Game', '--exe', self.exe,
                      '--cover', ICON, '--icon', ICON, '--icon-name', 'my-game'),
                     ('controller-settings',)):
            with self.subTest(command=args[0]):
                before = self.snapshot()
                with patch.object(self.tool, 'steam_running', return_value=True):
                    with self.assertRaisesRegex(SystemExit, 'STEAM-RUNNING'):
                        self.run_tool(*args)
                self.assertEqual(before, self.snapshot())

    def test_controller_settings_has_app_id_dock_entry_and_art(self):
        self.run_tool('controller-settings')
        lib = self.tool.Library()
        item, = lib.items
        self.assertEqual(item['appid'][1], self.tool.PAD_APP[0])
        dock = self.home / '.local/share/applications/local.games.PadSettings.desktop'
        self.assertIn('StartupWMClass=local.games.PadSettings', dock.read_text())
        self.assertTrue(all(json.loads(self.run_tool('show'))['art'].values()))

    def test_profile_wrapper_uses_shared_tool_and_profile_default(self):
        env = dict(os.environ)
        env.pop('GAMES_DIR', None)
        result = subprocess.run(
            [sys.executable, '-I', str(ROOT / 'games/tools/steam/steam-shortcut.py'),
             'add', '--name', 'Profile Game', '--exe', str(self.exe)],
            env=env, capture_output=True, text=True, check=True)
        self.assertTrue(result.stdout.startswith('ADDED Profile Game'))
        item, = self.tool.Library().items
        self.assertEqual(item['Exe'], '"/media/Games/common/steam-launch.sh"')
        self.assertEqual(item['LaunchOptions'], f'"/media/Games/common/play.sh" "{self.exe}"')


if __name__ == '__main__':
    unittest.main()
