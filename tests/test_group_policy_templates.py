# Copyright (C) 2026 BaseALT Ltd.
# SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


REPO = Path(__file__).resolve().parents[1]
NS = {'p': 'http://schemas.microsoft.com/GroupPolicy/2006/07/PolicyDefinitions'}
SETTINGS = 'Software/BaseALT/Policies/GPUpdate'
REQUIRED = 'RequiredPluginsBeforePackages'


class PluginPrerequisiteTemplatesTest(unittest.TestCase):
    def test_required_plugins_list_matches_both_runtime_contexts(self):
        definition = ET.parse(REPO / 'BaseALTGroupPolicies.admx')
        policy, = definition.findall(f'p:policies/p:policy[@name="{REQUIRED}"]', NS)
        self.assertEqual(policy.get('class'), 'Both')
        self.assertEqual(policy.get('key').replace('\\', '/'), SETTINGS)
        self.assertEqual(policy.find('p:parentCategory', NS).get('ref'), 'ALT_GroupPolicies')
        self.assertEqual(policy.find('p:supportedOn', NS).get('ref'),
                         'system:SUPPORTED_AltP11')
        rows, = policy.findall('p:elements/p:list', NS)
        self.assertEqual(rows.get('key').replace('\\', '/'), SETTINGS + '/' + REQUIRED)
        self.assertEqual(rows.get('additive'), 'true')
        # With neither option, each module name is also its REG_SZ value name.
        self.assertIsNone(rows.get('valuePrefix'))
        self.assertIsNone(rows.get('explicitValue'))

    def test_required_plugins_resources_explain_module_names_and_activation(self):
        definition = ET.parse(REPO / 'BaseALTGroupPolicies.admx')
        policy, = definition.findall(f'p:policies/p:policy[@name="{REQUIRED}"]', NS)
        rows, = policy.findall('p:elements/p:list', NS)
        self.assertEqual(policy.get('displayName'), f'$(string.{REQUIRED})')
        self.assertEqual(policy.get('explainText'), f'$(string.{REQUIRED}_Help)')
        self.assertEqual(policy.get('presentation'), f'$(presentation.{REQUIRED})')
        for locale in ('en-US', 'ru-RU'):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtgrouppolicies.adml')
                for resource_id in (REQUIRED, REQUIRED + '_Help'):
                    resource, = resources.findall(f'.//p:string[@id="{resource_id}"]', NS)
                    self.assertTrue(resource.text.strip())
                presentation, = resources.findall(f'.//p:presentation[@id="{REQUIRED}"]', NS)
                control, = presentation.findall('p:listBox', NS)
                self.assertEqual(control.get('refId'), rows.get('id'))
                help_text = resources.find(f'.//p:string[@id="{REQUIRED}_Help"]', NS).text
                for text in ('0.16.5', '256', 'certificates_applier', 'source_applier',
                             'CertificatesApplier', 'Plugins=1', 'PluginsList',
                             'Machine', 'User', 'APT'):
                    self.assertIn(text, help_text)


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
