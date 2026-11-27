"""Regression: misplaced relationships must not break auth mapper initialization."""
import unittest
from importlib import import_module

from sqlalchemy.orm import configure_mappers


class WorkspaceMappingTests(unittest.TestCase):
    def test_analysis_relationship_is_attached_to_workspace(self):
        for feature in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
            import_module(f"app.features.{feature}.models")
        configure_mappers()
        from app.features.workspace.models import Workspace
        from app.features.analysis.models import Analysis
        self.assertIs(Workspace.analyses.property.mapper.class_, Analysis)
        self.assertEqual(Analysis.workspace.property.back_populates, "analyses")


if __name__ == "__main__":
    unittest.main()
