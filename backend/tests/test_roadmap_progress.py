import unittest
from importlib import import_module

for feature in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
    import_module(f"app.features.{feature}.models")

from app.features.roadmap.models import Roadmap, RoadmapItem


class RoadmapProgressTests(unittest.TestCase):
    def test_empty_and_partial_and_completed(self):
        roadmap = Roadmap(title="QA", status="active")
        self.assertEqual(roadmap.progress_percentage, 0)
        roadmap.items = [RoadmapItem(status=value) for value in ["completed", "in_progress", "not_started"]]
        self.assertEqual(roadmap.progress_percentage, 33.33)
        for item in roadmap.items:
            item.status = "completed"
        self.assertEqual(roadmap.progress_percentage, 100)


if __name__ == "__main__":
    unittest.main()
