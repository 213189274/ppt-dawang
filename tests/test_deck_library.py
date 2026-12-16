"""Check the public catalog and local download routes without a model or account."""
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import Mock
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import workbench


class DeckLibraryTests(unittest.TestCase):
    def test_catalog_and_downloads(self):
        source = (ROOT / 'docs/collection.js').read_text(encoding='utf-8')
        catalog, _ = json.JSONDecoder().raw_decode(source.split('const publicExamples=', 1)[1])
        decks = [entry for entry in catalog if entry.get('pptx')]
        self.assertEqual(len(catalog), 33)
        self.assertEqual(sum(len(entry['pages']) for entry in catalog), 105)
        self.assertEqual(sorted(e['pptx'] for e in decks), [f'decks/{n:02}.pptx' for n in range(1, 31)])
        for lane in ('contest', 'research', 'design'):
            self.assertEqual(sum(e['lane'] == lane for e in decks), 10)
        intro = (ROOT / 'README.md').read_text(encoding='utf-8')
        for entry in decks:
            file = ROOT / 'docs' / entry['pptx']
            self.assertIn('/ppt-dawang/' + entry['pptx'], intro)
            self.assertEqual(file.stat().st_size, entry['bytes'])
            self.assertEqual(len(entry['pages']), 3)
            for p in entry['pages']:
                self.assertTrue((ROOT / 'docs' / p['url']).is_file())
            with ZipFile(file) as z:
                self.assertEqual(len([n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)]), 3)
            request = Mock(path='/' + entry['pptx'])
            workbench.Handler.do_GET(request)
            request.send.assert_called_once()
            self.assertEqual(len(request.send.call_args.args[0]), entry['bytes'])

    def test_only_numbered_public_pptx_routes(self):
        for path in ('/decks/00.pptx', '/decks/31.pptx', '/decks/private.pptx', '/user.pptx'):
            request = Mock(path=path)
            workbench.Handler.do_GET(request)
            request.send_error.assert_called_once_with(404)
