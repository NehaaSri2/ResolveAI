from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import SupportTicket
from .ml.predict import predict_ticket_category
from .priority import predict_ticket_priority
from knowledge_base.generate_answer import generate_answer
from support.agent import run_support_agent
from django.db.models import Count
from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import timedelta
from django.utils import timezone

@login_required
def create_ticket(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()

        if not title or not description:
            messages.error(request, "Please fill in all required fields.")
            return redirect("create_ticket")

        predicted_category = predict_ticket_category(description)

        ticket = SupportTicket.objects.create(
            employee=request.user,
            title=title,
            description=description,
            category=predicted_category,
            priority=predict_ticket_priority(description)
        )

        messages.success(
            request,
            f"Ticket #{ticket.id} created successfully. "
            f"Predicted category: {predicted_category}"
        )
        return redirect("dashboard")

    return render(request, "support/create_ticket.html")



@login_required
def dashboard(request):
    tickets = SupportTicket.objects.filter(
        employee=request.user
    ).order_by("-created_at")

    total_tickets = tickets.count()
    open_tickets = tickets.filter(status="Open").count()
    resolved_tickets = tickets.filter(status="Resolved").count()

    return render(
        request,
        "support/dashboard.html",
        {
            "tickets": tickets,
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "resolved_tickets": resolved_tickets,
        }
    )


@login_required
def ticket_detail(request, ticket_id):
    ticket = SupportTicket.objects.get(
        id=ticket_id,
        employee=request.user
    )

    return render(
        request,
        "support/ticket_detail.html",
        {"ticket": ticket}
    )


from django.contrib.auth.decorators import user_passes_test

def is_support_agent(user):
    return user.is_staff

@login_required
@user_passes_test(is_support_agent)
def agent_dashboard(request):
    tickets = SupportTicket.objects.select_related("employee").all()

    selected_priority = request.GET.get("priority", "")
    selected_status = request.GET.get("status", "")
    selected_sort = request.GET.get("sort", "newest")

    valid_priorities = {
        value for value, label in SupportTicket.PRIORITY_CHOICES
    }
    valid_statuses = {
        value for value, label in SupportTicket.STATUS_CHOICES
    }

    if selected_priority in valid_priorities:
        tickets = tickets.filter(priority=selected_priority)
    else:
        selected_priority = ""

    if selected_status in valid_statuses:
        tickets = tickets.filter(status=selected_status)
    else:
        selected_status = ""

    if selected_sort == "oldest":
        tickets = tickets.order_by("created_at")
    else:
        selected_sort = "newest"
        tickets = tickets.order_by("-created_at")

    aging_threshold = timezone.now() - timedelta(days=3)

    for ticket in tickets:
        ticket.is_aging = (
            ticket.status not in ["Resolved", "Closed"]
            and ticket.created_at <= aging_threshold
        )

    return render(
        request,
        "support/agent_dashboard.html",
        {
            "tickets": tickets,
            "priority_choices": SupportTicket.PRIORITY_CHOICES,
            "status_choices": SupportTicket.STATUS_CHOICES,
            "selected_priority": selected_priority,
            "selected_status": selected_status,
            "selected_sort": selected_sort,
            "aging_days": 3,
        }
    )

@login_required
@user_passes_test(is_support_agent)
def update_ticket(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, id=ticket_id)

    if request.method == "POST":
        status = request.POST.get("status")
        priority = request.POST.get("priority")

        valid_statuses = [value for value, label in SupportTicket.STATUS_CHOICES]
        valid_priorities = [value for value, label in SupportTicket.PRIORITY_CHOICES]

        if status in valid_statuses and priority in valid_priorities:
            ticket.status = status
            ticket.priority = priority
            ticket.save()
            messages.success(request, f"Ticket #{ticket.id} updated successfully.")
        else:
            messages.error(request, "Invalid status or priority.")

    return redirect("agent_dashboard")

@login_required
def ask_assistant(request):
    answer = None
    sources = []
    question = ""

    if request.method == "POST":
        question = request.POST.get("question", "").strip()

        if question:
            try:
                result = generate_answer(question)
                answer = result["answer"]
                sources = result["sources"]
            except Exception as e:
                messages.error(request, f"Assistant error: {e}")

    return render(
        request,
        "support/assistant.html",
        {
            "answer": answer,
            "sources": sources,
            "question": question,
        }
    )

@login_required
def agent_chat(request):
    answer = None
    question = ""

    if request.method == "POST":
        question = request.POST.get("question", "").strip()

        if question:
            try:
                answer = run_support_agent(request.user, question)
            except Exception as e:
                messages.error(request, f"Agent error: {e}")

    return render(
        request,
        "support/agent_chat.html",
        {
            "answer": answer,
            "question": question,
        }
    )


@login_required
@user_passes_test(is_support_agent)
def admin_analytics(request):
    from django.db.models import Count
    from django.db.models.functions import TruncDate

    tickets = SupportTicket.objects.all()

    category_stats = tickets.values("category").annotate(
        total=Count("id")
    ).order_by("-total")

    priority_stats = tickets.values("priority").annotate(
        total=Count("id")
    )

    daily_stats = tickets.annotate(
        day=TruncDate("created_at")
    ).values("day").annotate(
        total=Count("id")
    ).order_by("day")

    context = {
        "total_tickets": tickets.count(),
        "open_tickets": tickets.filter(status="Open").count(),
        "progress_tickets": tickets.filter(status="In Progress").count(),
        "resolved_tickets": tickets.filter(status="Resolved").count(),
        "closed_tickets": tickets.filter(status="Closed").count(),

        "critical_tickets": tickets.filter(priority="Critical").count(),
        "high_tickets": tickets.filter(priority="High").count(),
        "medium_tickets": tickets.filter(priority="Medium").count(),
        "low_tickets": tickets.filter(priority="Low").count(),

        "category_stats": category_stats,
        "priority_stats": priority_stats,
        "daily_stats": daily_stats,
        "recent_tickets": tickets.order_by("-created_at")[:10],
    }

    return render(request, "support/admin_analytics.html", context)


@login_required
@user_passes_test(is_support_agent)
def export_tickets_excel(request):
    tickets = SupportTicket.objects.all().order_by("id")

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "ResolveAI Tickets"

    sheet.append([
        "Ticket ID", "Title", "Employee", "Category",
        "Priority", "Status", "Created At"
    ])

    for ticket in tickets:
        sheet.append([
            ticket.id,
            ticket.title,
            ticket.employee.username,
            ticket.category,
            ticket.priority,
            ticket.status,
            ticket.created_at.strftime("%Y-%m-%d %H:%M")
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="ResolveAI_Tickets.xlsx"'

    workbook.save(response)
    return response

@login_required
@user_passes_test(is_support_agent)
def export_tickets_pdf(request):
    tickets = SupportTicket.objects.all().order_by("id")

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    elements = [
        Paragraph("ResolveAI - Support Ticket Report", styles["Title"]),
        Spacer(1, 20)
    ]

    data = [[
        "ID", "Title", "Employee", "Category",
        "Priority", "Status"
    ]]

    for ticket in tickets:
        data.append([
            str(ticket.id),
            Paragraph(ticket.title[:60], styles["Normal"]),
            ticket.employee.username,
            ticket.category,
            ticket.priority,
            ticket.status
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[35, 180, 85, 100, 65, 75]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#eff6ff")]),
    ]))

    elements.append(table)
    document.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="ResolveAI_Tickets.pdf"'

    return response