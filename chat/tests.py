import json
from unittest.mock import patch
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import AIModel, Conversation, Message


class ChatTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='demo', password='pass12345', first_name='دمو')
        self.model = AIModel.objects.create(
            name='Test Model',
            provider_model_id='test-model',
            slug='test-model',
            is_active=True,
        )
        self.client.login(username='demo', password='pass12345')

    def test_chat_home_loads(self):
        response = self.client.get(reverse('chat:chat_home'))
        self.assertEqual(response.status_code, 200)

    @patch('chat.views.generate_assistant_reply')
    def test_send_message_creates_conversation(self, mock_generate):
        def fake_reply(conversation):
            return Message.objects.create(conversation=conversation, role='assistant', content='پاسخ تست')
        mock_generate.side_effect = fake_reply

        response = self.client.post(
            reverse('chat:send_message'),
            data=json.dumps({'content': 'سلام', 'model_id': self.model.id}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Conversation.objects.count(), 1)
        self.assertEqual(Message.objects.count(), 2)

    def test_rename_conversation(self):
        conversation = Conversation.objects.create(user=self.user, model=self.model, title='قدیمی')
        response = self.client.post(
            reverse('chat:rename_conversation', args=[conversation.id]),
            data=json.dumps({'title': 'جدید'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, 'جدید')
