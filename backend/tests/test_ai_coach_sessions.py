"""Regression coverage for grounded coach sessions and message persistence."""
import importlib
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4

service = importlib.import_module("app.features.ai_coach.service")
from app.features.ai_coach.schemas import CareerCoachChatRequest


class CareerCoachSessionTests(unittest.TestCase):
    def setUp(self):
        self.workspace = SimpleNamespace(id=uuid4())
        self.user = SimpleNamespace(id=uuid4())
        self.session = SimpleNamespace(
            id=uuid4(),
            workspace_id=self.workspace.id,
            updated_at=None,
        )
        self.db = Mock()

    def run_chat(self, *, session_id=None, previous_messages=None):
        contexts = [{"document_id": str(uuid4()), "document_type": "resume", "score": 0.8, "text": "Python evidence"}]
        patches = (
            patch.object(service, "get_workspace_by_user_id", return_value=self.workspace),
            patch.object(service, "create_chat_session", return_value=self.session),
            patch.object(service, "get_chat_session_by_id", return_value=self.session),
            patch.object(service, "get_session_messages", return_value=previous_messages or []),
            patch.object(service, "create_chat_message"),
            patch.object(service, "retrieve_context", return_value=contexts),
            patch.object(service, "build_career_coach_prompt", return_value="grounded prompt"),
            patch.object(service, "generate_coach_response", return_value="Practice SQL next."),
        )
        with patches[0] as workspace_lookup, patches[1] as create_session, patches[2] as get_session, patches[3] as get_messages, patches[4] as create_message, patches[5] as retrieve, patches[6] as build_prompt, patches[7] as generate:
            result = service.chat_with_career_coach(
                self.db,
                current_user=self.user,
                message="What should I learn next?",
                session_id=session_id,
            )
        return result, SimpleNamespace(
            workspace_lookup=workspace_lookup,
            create_session=create_session,
            get_session=get_session,
            get_messages=get_messages,
            create_message=create_message,
            retrieve=retrieve,
            build_prompt=build_prompt,
            generate=generate,
        )

    def test_new_chat_saves_ordered_pair_and_returns_sources(self):
        result, calls = self.run_chat()
        self.assertEqual(result["session_id"], self.session.id)
        self.assertEqual(result["response"], "Practice SQL next.")
        self.assertEqual(result["sources"][0]["document_type"], "resume")
        calls.create_session.assert_called_once_with(
            self.db,
            workspace_id=self.workspace.id,
            title="What should I learn next?",
        )
        self.assertEqual([call.kwargs["role"] for call in calls.create_message.call_args_list], ["user", "assistant"])
        self.assertIsNotNone(self.session.updated_at)
        self.db.add.assert_called_once_with(self.session)
        self.db.commit.assert_called_once()

    def test_reused_chat_passes_only_last_ten_supported_messages(self):
        previous = [SimpleNamespace(role="system", content="ignore")]
        previous.extend(SimpleNamespace(role="user" if index % 2 == 0 else "assistant", content=str(index)) for index in range(12))
        _, calls = self.run_chat(session_id=self.session.id, previous_messages=previous)
        calls.create_session.assert_not_called()
        calls.get_messages.assert_called_once_with(self.db, self.session.id)
        history = calls.build_prompt.call_args.kwargs["conversation_history"]
        self.assertEqual([item["content"] for item in history], [str(index) for index in range(2, 12)])

    def test_cross_workspace_session_is_hidden(self):
        foreign = SimpleNamespace(id=uuid4(), workspace_id=uuid4())
        with patch.object(service, "get_workspace_by_user_id", return_value=self.workspace), patch.object(service, "get_chat_session_by_id", return_value=foreign), patch.object(service, "create_chat_message") as create_message:
            with self.assertRaises(service.CoachSessionNotFoundError):
                service.chat_with_career_coach(
                    self.db,
                    current_user=self.user,
                    message="Can I access this?",
                    session_id=foreign.id,
                )
            create_message.assert_not_called()
            self.db.commit.assert_not_called()

    def test_provider_failure_rolls_back_uncommitted_messages(self):
        with patch.object(service, "get_workspace_by_user_id", return_value=self.workspace), patch.object(service, "create_chat_session", return_value=self.session), patch.object(service, "create_chat_message"), patch.object(service, "retrieve_context", return_value=[]), patch.object(service, "build_career_coach_prompt", return_value="prompt"), patch.object(service, "generate_coach_response", side_effect=RuntimeError("provider unavailable")):
            with self.assertRaisesRegex(RuntimeError, "provider unavailable"):
                service.chat_with_career_coach(
                    self.db,
                    current_user=self.user,
                    message="Help me plan",
                    session_id=None,
                )
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()

    def test_request_rejects_whitespace_after_trimming(self):
        with self.assertRaises(ValueError):
            CareerCoachChatRequest(message="   ", session_id=None)
        self.assertEqual(CareerCoachChatRequest(message="  Help me  ", session_id=None).message, "Help me")


if __name__ == "__main__":
    unittest.main()
