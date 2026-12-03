# Copyright (C) 2026 BaseALT Ltd.
# SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


REPO = Path(__file__).resolve().parents[1]
NS = {'p': 'http://schemas.microsoft.com/GroupPolicy/2006/07/PolicyDefinitions'}
POLICY = 'IniFilesWriteEmptyValues'


class IniTemplatesTest(unittest.TestCase):
    def test_empty_values_policy_is_opt_in_machine_setting(self):
        definition = ET.parse(REPO / 'BaseALTGroupPolicies.admx')
        policy, = definition.findall(f'p:policies/p:policy[@name="{POLICY}"]', NS)
        self.assertEqual(policy.get('class'), 'Machine')
        self.assertEqual(policy.get('key').replace('\\', '/'),
                         'Software/BaseALT/Policies/GPUpdate')
        self.assertEqual(policy.get('valueName'), POLICY)
        self.assertEqual(policy.find('p:parentCategory', NS).get('ref'), 'ALT_IniFiles')
        self.assertEqual(policy.find('p:enabledValue/p:decimal', NS).get('value'), '1')
        self.assertEqual(policy.find('p:disabledValue/p:decimal', NS).get('value'), '0')

    def test_empty_values_policy_has_english_and_russian_resources(self):
        definition = ET.parse(REPO / 'BaseALTGroupPolicies.admx')
        policy, = definition.findall(f'p:policies/p:policy[@name="{POLICY}"]', NS)
        self.assertEqual(policy.get('displayName'), f'$(string.{POLICY})')
        self.assertEqual(policy.get('explainText'), f'$(string.{POLICY}_help)')
        for locale in ('en-US', 'ru-RU'):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtgrouppolicies.adml')
                for resource_id in (POLICY, POLICY + '_help'):
                    resource, = resources.findall(f'.//p:string[@id="{resource_id}"]', NS)
                    self.assertTrue(resource.text.strip())
                help_text = resources.find(f'.//p:string[@id="{POLICY}_help"]', NS).text
                self.assertIn('(param=)', help_text)
                self.assertIn('param = ""', help_text)
                self.assertNotIn('(param = )', help_text)

    def test_empty_values_help_describes_normalization_and_apply_once(self):
        for locale, phrases in (
                ('en-US', ('even if the setting has not changed',
                           'Apply once and do not reapply',
                           'without quotation marks or spaces around the equals sign')),
                ('ru-RU', ('даже если настройка не менялась',
                           'Применить один раз и не применять повторно',
                           'без кавычек и пробелов вокруг знака равенства'))):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtgrouppolicies.adml')
                help_text = resources.find(f'.//p:string[@id="{POLICY}_help"]', NS).text
                for phrase in phrases:
                    self.assertIn(phrase, help_text)
