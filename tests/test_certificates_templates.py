# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

REPO = Path(__file__).resolve().parents[1]
BRANCH = 'Software/BaseALT/Policies/Certificates/TrustedCA'
NS = {'p': 'http://schemas.microsoft.com/GroupPolicy/2006/07/PolicyDefinitions'}


class CertificatesTemplatesTest(unittest.TestCase):
    def test_editor_and_sdk_use_the_same_machine_branch(self):
        definition = ET.parse(REPO / 'BaseALTCertificates.admx')
        policy, = definition.findall('p:policies/p:policy', NS)
        rows, = policy.findall('p:elements/p:list', NS)
        self.assertEqual((policy.get('class'), policy.get('key').replace('\\', '/')),
                         ('Machine', BRANCH))
        self.assertEqual(rows.get('key').replace('\\', '/'), BRANCH)
        self.assertEqual(rows.get('explicitValue'), 'true')
        self.assertEqual(rows.get('additive'), 'true')
        self.assertIsNone(rows.get('valuePrefix'))
        for locale in ('en-US', 'ru-RU'):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtcertificates.adml')
                presentation, = resources.findall('.//p:presentation', NS)
                self.assertEqual(policy.get('presentation'), '$(presentation.' + presentation.get('id') + ')')
                self.assertEqual(presentation.find('p:listBox', NS).get('refId'), rows.get('id'))
                refs = set(re.findall(r'\$\(string\.([^)]+)\)',
                                      ET.tostring(definition.getroot(), encoding='unicode')))
                self.assertEqual(refs, {item.get('id') for item in resources.findall('.//p:string', NS)})

    def test_help_requires_explicit_enablement_of_the_packaged_handler(self):
        for locale in ('en-US', 'ru-RU'):
            resources = ET.parse(REPO / locale / 'basealtcertificates.adml')
            help_text = resources.find('.//p:string[@id="TrustedCA_Help"]', NS).text
            for setting in ('Plugins=1', 'PluginsList', 'CertificatesApplier',
                            'RequiredPluginsBeforePackages', 'certificates_applier'):
                self.assertIn(setting, help_text, locale)
