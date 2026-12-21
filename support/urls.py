from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path("tickets/create/", views.create_ticket, name="create_ticket"),
    path("tickets/<int:ticket_id>/", views.ticket_detail, name="ticket_detail"),

    path("assistant/", views.ask_assistant, name="ask_assistant"),

    path("agent/dashboard/", views.agent_dashboard, name="agent_dashboard"),
    path("agent/analytics/", views.admin_analytics, name="admin_analytics"),
    path("agent/ticket/<int:ticket_id>/update/", views.update_ticket, name="update_ticket"),
    path("agent/chat/", views.agent_chat, name="agent_chat"),

    path("login/", auth_views.LoginView.as_view(
        template_name="support/login.html"
    ), name="login"),

    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("agent/export/excel/", views.export_tickets_excel, name="export_tickets_excel"),
path("agent/export/pdf/", views.export_tickets_pdf, name="export_tickets_pdf"),
]
