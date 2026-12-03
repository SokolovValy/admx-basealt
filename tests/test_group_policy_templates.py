# Copyright (C) 2026 BaseALT Ltd.
# SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


REPO = Path(__file__).resolve().parents[1]
NS = {'p': 'http://schemas.microsoft.com/GroupPolicy/2006/07/PolicyDefinitions'}
SETTINGS = 'Software/BaseALT/Policies/GPUpdate'
RETIRED_POLICY = 'RequiredPluginsBeforePackages'


class PluginPhaseTemplatesTest(unittest.TestCase):
    def test_retired_required_plugins_policy_is_not_exposed(self):
        self.assertNotIn(RETIRED_POLICY, (REPO / 'BaseALTGroupPolicies.admx').read_text())
        for locale in ('en-US', 'ru-RU'):
            for name in ('basealtgrouppolicies.adml', 'basealtcertificates.adml'):
                with self.subTest(locale=locale, name=name):
                    self.assertNotIn(RETIRED_POLICY, (REPO / locale / name).read_text())


class BranchFilterTemplatesTest(unittest.TestCase):
    def test_filter_uses_separate_hives_and_numbered_string_rows(self):
        definition = ET.parse(REPO / 'BaseALTGroupPolicies.admx')
        policy, = definition.findall('p:policies/p:policy[@name="GPOBranchFilter"]', NS)
        branch = SETTINGS + '/GPOBranchFilter'
        self.assertEqual(policy.get('class'), 'Both')
        self.assertEqual(policy.get('key').replace('\\', '/'), branch)
        self.assertEqual(policy.get('valueName'), 'Enabled')
        self.assertEqual(policy.find('p:enabledValue/p:decimal', NS).get('value'), '1')
        self.assertEqual(policy.find('p:disabledValue/p:decimal', NS).get('value'), '0')
        rows, = policy.findall('p:elements/p:list', NS)
        self.assertEqual(rows.get('key').replace('\\', '/'), branch + '/Branches')
        self.assertEqual(rows.get('valuePrefix'), 'Branch')
        self.assertIsNone(rows.get('explicitValue'))

    def test_filter_help_explains_the_runtime_list_limit(self):
        for locale, phrase in (('en-US', '1 to 64'), ('ru-RU', 'от 1 до 64')):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtgrouppolicies.adml')
                help_text = resources.find('.//p:string[@id="GPOBranchFilter_Help"]', NS).text
                self.assertIn(phrase, help_text)
