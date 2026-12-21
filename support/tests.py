
from django.test import TestCase
from django.contrib.auth.models import User

from support.models import SupportTicket
from support.priority import predict_ticket_priority
from support.ml.predict import predict_ticket_category


class ResolveAITests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testemployee",
            password="testpassword123"
        )

    def test_ticket_creation(self):
        ticket = SupportTicket.objects.create(
            employee=self.user,
            title="Outlook email not working",
            description="My Outlook email is not sending messages.",
            category="O365",
            priority="High"
        )

        self.assertEqual(ticket.title, "Outlook email not working")
        self.assertEqual(ticket.status, "Open")
        self.assertEqual(ticket.employee.username, "testemployee")

    def test_critical_priority_prediction(self):
        priority = predict_ticket_priority(
            "Our production server is down and all users are unable to access the system"
        )

        self.assertEqual(priority, "Critical")

    def test_high_priority_prediction(self):
        priority = predict_ticket_priority(
            "I cannot access my work system"
        )

        self.assertEqual(priority, "High")

    def test_ml_ticket_classification(self):
        category = predict_ticket_category(
            "My Outlook email is not working"
        )

        self.assertEqual(category, "O365")

    def test_employee_dashboard_access(self):
        self.client.login(
            username="testemployee",
            password="testpassword123"
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
