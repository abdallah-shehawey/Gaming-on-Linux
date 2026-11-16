"""An unknown controller must not make a diagnostic command save settings."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class UnknownController:
    lib = SimpleNamespace(SDL_Quit=lambda: None)

    def joysticks(self):
        return [1]

    def info(self, jid):
        return {'guid': '0123456789abcdef0123456789abcdef', 'name': 'Unknown Pad',
                'mapping': None, 'path': '/dev/input/unknown-fixture'}

    def shape(self, jid):
        return (4, 1, 12)


class PadInspectionTest(unittest.TestCase):
    def test_unknown_pad_json_is_read_only_but_normal_resolution_remembers_it(self):
        for relative in ('files/common/pad_maps.py', 'games/common/pad_maps.py'):
            with self.subTest(module=relative), tempfile.TemporaryDirectory() as tmp:
                with patch.dict(os.environ, HOME=tmp):
                    spec = importlib.util.spec_from_file_location('pad_maps', ROOT / relative)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    output = io.StringIO()
                    with patch.object(module, 'SDL', UnknownController), \
                            patch.object(sys, 'argv', ['pad_maps.py', '--json']), \
                            contextlib.redirect_stdout(output):
                        module.main()
                    pad, = json.loads(output.getvalue())
                    self.assertTrue(pad['source'].startswith('guessed'))
                    self.assertIn('a:', pad['mapping'])
                    self.assertEqual(list(Path(tmp).rglob('*')), [])
                    module.resolve(UnknownController())
                    self.assertIn(pad['mapping'], Path(module.AUTO).read_text())
                    self.assertTrue(Path(module.SESSION_DB).is_file())
                    self.assertTrue(Path(module.ENVIRONMENT_D).is_file())


if __name__ == '__main__':
    unittest.main()
