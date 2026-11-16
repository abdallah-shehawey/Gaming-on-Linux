"""Exercise resolution edits on copies of the published presets, never live saves."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'games/tools/pes-settings-dat.py'


class PesSettingsTest(unittest.TestCase):
    def test_edit_back_up_and_round_trip_both_presets(self):
        for game in ('pes-2019', 'pes-2021'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as tmp:
                original = (ROOT / 'games' / game / 'settings/settings.dat').read_bytes()
                target = Path(tmp) / 'settings.dat'
                target.write_bytes(original)
                result = subprocess.run(
                    [sys.executable, '-I', str(TOOL), 'set', str(target),
                     '--width', '1280', '--height', '720', '--fullscreen', 'off'],
                    check=True, capture_output=True, text=True)
                backup = Path(result.stdout.splitlines()[0].split(':', 1)[1].strip())
                self.assertEqual(backup.read_bytes(), original)
                edited = target.read_bytes()
                self.assertEqual(struct.unpack_from('<II', edited, 0x0c), (1280, 720))
                self.assertEqual(struct.unpack_from('<I', edited, 8)[0] & 1, 0)
                self.assertEqual(edited[:8], original[:8])
                self.assertEqual(edited[0x14:], original[0x14:])
                flags, width, height = struct.unpack_from('<III', original, 8)
                subprocess.run(
                    [sys.executable, '-I', str(TOOL), 'set', str(target), '--width', str(width),
                     '--height', str(height), '--fullscreen', 'on' if flags & 1 else 'off'],
                    check=True, capture_output=True)
                self.assertEqual(target.read_bytes(), original)

    def test_reject_invalid_settings_without_changing_them(self):
        for content in (b'not-a-pes-file', b'WECF' + bytes(100)):
            with self.subTest(size=len(content)), tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / 'settings.dat'
                target.write_bytes(content)
                result = subprocess.run(
                    [sys.executable, '-I', str(TOOL), 'set', str(target), '--width', '1280'],
                    capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(target.read_bytes(), content)
                self.assertEqual(list(Path(tmp).iterdir()), [target])


if __name__ == '__main__':
    unittest.main()
