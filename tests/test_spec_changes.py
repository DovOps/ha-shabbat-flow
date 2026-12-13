import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('specgate',Path(__file__).resolve().parents[1]/'scripts/check_spec_changes.py')
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)

class SpecGateTests(unittest.TestCase):
    def test_code_docs_and_ci_need_spec_delta(self):
        for path in ('src/change.py','README.md','.github/workflows/checks.yml','AGENTS.md'):
            self.assertFalse(gate.changed_specs([('M',path)]))
            self.assertTrue(gate.changed_specs([('M',path),('M','specs/039-onboarding-releases/spec.md')]))
    def test_deletion_and_generated_docs_do_not_count(self):
        for change in [('D','specs/001/spec.md'),('M','website/generated/specs/001/spec.md'),('M','docs/roadmap.md')]:
            self.assertFalse(gate.changed_specs([change]))
        self.assertTrue(gate.changed_specs([('A','specs/new/verification.md')]))
