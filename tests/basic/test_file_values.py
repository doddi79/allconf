import os
import unittest

from allconf import quickloader
from allconf.loaders import raw_load, render_load
from allconf.structs.errors import *

_HERE = os.path.dirname(__file__)
_RES = os.path.join(_HERE, '../res/file_values')

with open(os.path.join(_RES, 'prompts/system.md'), 'r', encoding='utf-8') as _fin:
    _SYSTEM = _fin.read()


class TestFileValues(unittest.TestCase):
    def setUp(self):
        self.data = raw_load(os.path.join(_RES, 'main.yaml'))

    def test_whole_value_is_file_text(self):
        self.assertEqual(_SYSTEM, self.data['prompts']['system'])

    def test_file_text_is_not_resolved(self):
        # ${name} and ${__ENV__:HOME} in the file stay as they are
        self.assertIn('${name}', self.data['prompts']['system'])
        self.assertIn('${__ENV__:HOME}', self.data['prompts']['system'])

    def test_mixed_with_reference(self):
        self.assertEqual('Hello Acme! Short and sweet', self.data['prompts']['greeting'])

    def test_default_when_missing(self):
        self.assertEqual('No prompt', self.data['prompts']['missing'])

    def test_reference_to_file_value(self):
        self.assertEqual(_SYSTEM, self.data['prompts']['copy'])

    def test_dotted_key(self):
        self.assertEqual(_SYSTEM, self.data['dotted']['prompt'])

    def test_relative_to_included_file(self):
        self.assertEqual('Sub text with ${not.a.ref}\n', self.data['from_sub']['text'])
        self.assertEqual('Acme says Sub text with ${not.a.ref}\n', self.data['from_sub']['mixed'])

    def test_missing_file_raises(self):
        with self.assertRaises(AllConfFileNotFoundError):
            raw_load(os.path.join(_RES, 'missing.yaml'))

    def test_json(self):
        self.assertEqual('Short and sweet', raw_load(os.path.join(_RES, 'main.json'))['prompt'])

    def test_autoload(self):
        config = quickloader.autoload(os.path.join(_RES, 'main.yaml'))
        self.assertEqual(_SYSTEM, config.prompts.system)

    def test_render(self):
        rendered = render_load(os.path.join(_RES, 'main.yaml'))
        self.assertNotIn('__FILE__', rendered)
        self.assertIn('Short and sweet', rendered)

    def test_unresolved_reference_next_to_file(self):
        # The file goes in anyway and its text isn't checked for required tags
        data = raw_load(os.path.join(_RES, 'unresolved_mix.yaml'))
        self.assertEqual('${no.such.ref} Needs ${__ENV__:NOT_SET_ANYWHERE!=}', data['a'])

    def test_required_tag_next_to_file_raises(self):
        with self.assertRaises(AllConfSyntaxError):
            raw_load(os.path.join(_RES, 'required_mix.yaml'))
