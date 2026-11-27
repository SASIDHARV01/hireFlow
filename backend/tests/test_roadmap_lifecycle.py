"""Regression coverage for roadmap generation and derived completion dates."""
import importlib
import sys
import unittest
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4
for feature in ('auth','workspace','resume','analysis','job_description','roadmap','ai_coach'):
    importlib.import_module(f'app.features.{feature}.models')
with patch.dict(sys.modules, {'app.features.ai_coach.tasks': SimpleNamespace(safe_index_roadmap=Mock())}):
    service=importlib.import_module('app.features.roadmap.service')
from app.features.roadmap.models import Roadmap, RoadmapItem

class RoadmapLifecycleTests(unittest.TestCase):
    def test_first_generation_returns_and_duplicate_does_not_write(self):
        workspace=SimpleNamespace(id=uuid4())
        analysis=SimpleNamespace(id=uuid4(),workspace_id=workspace.id,learning_plan=[{'skill':'SQL','order':1,'goal':'Practice joins','priority':'high','estimated_days':3}])
        db=Mock()
        with patch.object(service,'get_workspace_by_user_id',return_value=workspace), patch.object(service,'get_analysis_by_id',return_value=analysis), patch.object(service,'get_roadmap_by_analysis_id',return_value=None) as lookup, patch.object(service,'create_roadmap') as create, patch.object(service,'create_roadmap_item') as item:
            result=service.generate_user_roadmap(db,current_user=SimpleNamespace(id=uuid4()),analysis_id=analysis.id)
            self.assertEqual(result.analysis_id,analysis.id)
            lookup.assert_called_once();create.assert_called_once();item.assert_called_once()
            db.refresh.assert_any_call(analysis,with_for_update=True)
            create.reset_mock();item.reset_mock();db.commit.reset_mock();lookup.return_value=result
            with self.assertRaises(service.RoadmapAlreadyExistsError): service.generate_user_roadmap(db,current_user=SimpleNamespace(id=uuid4()),analysis_id=analysis.id)
            create.assert_not_called();item.assert_not_called();db.commit.assert_not_called()

    def test_completion_date_survives_new_model_instance_and_reopening(self):
        now=datetime.now(timezone.utc)
        roadmap=Roadmap(title='QA',status='completed')
        roadmap.items=[RoadmapItem(status='completed',completed_at=now-timedelta(days=1)),RoadmapItem(status='completed',completed_at=now)]
        self.assertEqual(roadmap.completed_at,now)
        roadmap.items[1].status='in_progress';roadmap.items[1].completed_at=None
        self.assertIsNone(roadmap.completed_at)
        roadmap.items=[];self.assertIsNone(roadmap.completed_at)
