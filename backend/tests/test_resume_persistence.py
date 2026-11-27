"""Focused regression tests; vector indexing is isolated from persistence."""
import importlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4

for feature in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
    importlib.import_module(f"app.features.{feature}.models")
with patch.dict(sys.modules, {"app.features.ai_coach.tasks": SimpleNamespace(safe_index_resume=Mock(), safe_delete_document_vectors=Mock())}):
    service = importlib.import_module("app.features.resume.service")


class ResumePersistenceTests(unittest.TestCase):
    def test_create_adds_flushes_and_returns_record(self):
        db = Mock()
        resume = service.create_resume(db, workspace_id=uuid4(), original_filename="qa.pdf", stored_filename="qa.pdf", file_path="qa.pdf", content_type="application/pdf", file_size_bytes=10, version=1)
        self.assertIsNotNone(resume)
        db.add.assert_called_once_with(resume)
        db.flush.assert_called_once()

    def test_generation_persists_new_record(self):
        db = Mock()
        workspace = SimpleNamespace(id=uuid4())
        resume = SimpleNamespace(id=uuid4(), workspace_id=workspace.id, original_filename="qa.pdf", extracted_text="EXPERIENCE\n- worked on Python tools")
        job = SimpleNamespace(id=uuid4(), workspace_id=workspace.id, normalized_text="Python SQL", raw_text=None)
        with patch.object(service, "get_workspace_by_user_id", return_value=workspace), patch.object(service, "get_resume_by_id", return_value=resume), patch.object(service, "get_job_description_by_id", return_value=job), patch.object(service, "get_next_resume_version", return_value=2), patch.object(service, "analyze_resume_improvements", return_value={}):
            generated = service.generate_improved_resume_version(db, current_user=SimpleNamespace(id=uuid4()), resume_id=resume.id, job_description_id=job.id)
        db.add.assert_called_once_with(generated)
        db.commit.assert_called_once()
        self.assertFalse(generated.is_active)
        self.assertEqual(generated.content_type, "text/plain")

    def test_generated_record_without_file_deletes_without_unlinking_directory(self):
        db = Mock()
        workspace = SimpleNamespace(id=uuid4())
        resume = SimpleNamespace(id=uuid4(), workspace_id=workspace.id, file_path="", is_active=False)
        with patch.object(service, "get_workspace_by_user_id", return_value=workspace), patch.object(service, "get_resume_by_id", return_value=resume), patch.object(service, "delete_resume") as delete:
            service.remove_user_resume(db, current_user=SimpleNamespace(id=uuid4()), resume_id=resume.id)
        delete.assert_called_once_with(db, resume)
        db.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
