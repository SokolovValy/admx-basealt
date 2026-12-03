#
# GPOA - GPO Applier for Linux
#
# Copyright (C) 2026 BaseALT Ltd.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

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
            for setting in ('Plugins=1', 'PluginsList', 'CertificatesApplier'):
                self.assertIn(setting, help_text, locale)

    def test_help_explains_that_user_packages_does_not_check_machine_trust(self):
        for locale, phrase in (
                ('en-US', 'neither applied nor checked automatically'),
                ('ru-RU', 'не применяется и автоматически не проверяется')):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtcertificates.adml')
                help_text = resources.find('.//p:string[@id="TrustedCA_Help"]', NS).text
                self.assertIn(phrase, help_text)

    def test_help_limits_the_combined_machine_configuration(self):
        for locale, phrase in (
                ('en-US', 'at most 32 distinct certificates in total'),
                ('ru-RU', 'суммарно до 32 различных сертификатов')):
            with self.subTest(locale=locale):
                resources = ET.parse(REPO / locale / 'basealtcertificates.adml')
                help_text = resources.find('.//p:string[@id="TrustedCA_Help"]', NS).text
                for text in (phrase, 'GPO', 'Windows Root', '4096'):
                    self.assertIn(text, help_text)
