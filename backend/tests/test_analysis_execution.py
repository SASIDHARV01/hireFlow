"""Creation must execute the existing scorer and persist terminal failure status."""
import importlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4
for feature in ('auth','workspace','resume','analysis','job_description','roadmap','ai_coach'):
    importlib.import_module(f'app.features.{feature}.models')
with patch.dict(sys.modules, {
    'app.features.ai_coach.tasks': SimpleNamespace(safe_index_analysis=Mock()),
    'app.features.analysis.semantic_scorer': SimpleNamespace(calculate_semantic_similarity=Mock(return_value=50)),
}):
    service = importlib.import_module('app.features.analysis.service')

class AnalysisExecutionTests(unittest.TestCase):
    def run_creation(self, fail=False, active=False):
        workspace=SimpleNamespace(id=uuid4())
        resume=SimpleNamespace(id=uuid4(),workspace_id=workspace.id,extracted_text='Python experience')
        job=SimpleNamespace(id=uuid4(),workspace_id=workspace.id,normalized_text=None,raw_text='Python SQL Docker role')
        record=SimpleNamespace(status='pending')
        db=Mock()
        with patch.object(service,'get_workspace_by_user_id',return_value=workspace), patch.object(service,'get_job_description_by_id',return_value=job), patch.object(service,'get_resume_by_id',return_value=resume), patch.object(service,'get_active_resume',return_value=resume), patch.object(service,'create_analysis',return_value=record), patch.object(service,'run_skill_analysis',return_value=record,side_effect=RuntimeError('scorer unavailable') if fail else None) as execute:
            data=SimpleNamespace(job_description_id=job.id,resume_id=None if active else resume.id)
            if fail:
                with self.assertRaises(RuntimeError): service.create_user_analysis(db,current_user=SimpleNamespace(id=uuid4()),data=data)
                self.assertEqual(record.status,'failed');db.rollback.assert_called_once();db.add.assert_called_with(record)
            else:
                self.assertIs(service.create_user_analysis(db,current_user=SimpleNamespace(id=uuid4()),data=data),record)
                execute.assert_called_once_with(db,analysis=record,resume_text=resume.extracted_text,job_description_text=job.raw_text)
    def test_selected_resume_runs_analysis_with_raw_job_text(self): self.run_creation()
    def test_active_resume_fallback_runs_analysis(self): self.run_creation(active=True)
    def test_failed_scoring_marks_record_failed(self): self.run_creation(fail=True)
