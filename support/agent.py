
import os
from dotenv import load_dotenv
from google import genai

from support.models import SupportTicket
from support.ml.predict import predict_ticket_category
from support.priority import predict_ticket_priority

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

client = genai.Client(api_key=api_key)


def run_support_agent(user, question):

    def create_support_ticket(title: str, description: str) -> str:
        """Create a support ticket for the logged-in employee."""

        if not title.strip() or not description.strip():
            return "Ticket creation failed. Title and description are required."

        category = predict_ticket_category(description)
        priority = predict_ticket_priority(description)

        ticket = SupportTicket.objects.create(
            employee=user,
            title=title.strip(),
            description=description.strip(),
            category=category,
            priority=priority
        )

        return (
            f"Ticket #{ticket.id} created successfully. "
            f"Category: {category}. Priority: {priority}. "
            f"Status: {ticket.status}."
        )

    def check_ticket_status(ticket_id: int) -> str:
        """Check the employee's own support ticket."""

        try:
            ticket = SupportTicket.objects.get(
                id=ticket_id,
                employee=user
            )
        except SupportTicket.DoesNotExist:
            return "Ticket not found."

        return (
            f"Ticket #{ticket.id}: {ticket.title}. "
            f"Category: {ticket.category}. "
            f"Priority: {ticket.priority}. "
            f"Status: {ticket.status}."
        )

    def update_ticket_priority(ticket_id: int, new_priority: str) -> str:
        """Update the priority of the employee's own ticket."""

        valid_priorities = ["Low", "Medium", "High", "Critical"]

        if new_priority not in valid_priorities:
            return "Invalid priority."

        try:
            ticket = SupportTicket.objects.get(
                id=ticket_id,
                employee=user
            )
        except SupportTicket.DoesNotExist:
            return "Ticket not found."

        old_priority = ticket.priority
        ticket.priority = new_priority
        ticket.save(update_fields=["priority", "updated_at"])

        return (
            f"Ticket #{ticket.id} priority updated "
            f"from {old_priority} to {new_priority}."
        )

    def escalate_ticket(ticket_id: int) -> str:
        """Escalate the employee's ticket to Critical priority."""

        try:
            ticket = SupportTicket.objects.get(
                id=ticket_id,
                employee=user
            )
        except SupportTicket.DoesNotExist:
            return "Ticket not found."

        ticket.priority = "Critical"
        ticket.status = "In Progress"
        ticket.save(update_fields=["priority", "status", "updated_at"])

        return (
            f"Ticket #{ticket.id} successfully escalated. "
            f"Priority: Critical. Status: In Progress."
        )

    prompt = f"""
You are ResolveAI, an intelligent IT support agent.

Available tools:

1. create_support_ticket:
   Create a ticket only when explicitly requested.

2. check_ticket_status:
   Check the employee's own ticket.

3. update_ticket_priority:
   Update priority when explicitly requested.

4. escalate_ticket:
   Use when the employee explicitly requests escalation
   of an existing ticket.

Rules:
- Never invent ticket information.
- Only access tickets belonging to the logged-in employee.
- Never claim an action succeeded unless the tool confirms it.
- Ask for the ticket number if it is missing.
- Do not create duplicate tickets.
- Escalation sets priority to Critical and status to In Progress.

Employee request:
{question}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "tools": [
                create_support_ticket,
                check_ticket_status,
                update_ticket_priority,
                escalate_ticket
            ]
        }
    )

    return response.text
