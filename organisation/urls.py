from django.urls import path
from . import views

urlpatterns = [
    # Overview
    path('', views.organisation_overview, name='organisation_overview'),

    # Departments
    path('departments/', views.department_list, name='department_list'),
    path('departments/<int:dept_id>/', views.department_detail, name='department_detail'),
    path('departments/add/', views.department_add, name='department_add'),
    path('departments/<int:dept_id>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:dept_id>/delete/', views.department_delete, name='department_delete'),

    # Team Types
    path('team-types/', views.teamtype_list, name='teamtype_list'),
    path('team-types/add/', views.teamtype_add, name='teamtype_add'),
    path('team-types/<int:type_id>/edit/', views.teamtype_edit, name='teamtype_edit'),
    path('team-types/<int:type_id>/delete/', views.teamtype_delete, name='teamtype_delete'),

    # Dependencies
    path('dependencies/', views.dependency_list, name='dependency_list'),
    path('dependencies/add/', views.dependency_add, name='dependency_add'),
    path('dependencies/<int:dep_id>/delete/', views.dependency_delete, name='dependency_delete'),

    # Org Chart
    path('org-chart/', views.org_chart, name='org_chart'),

    # Audit Log
    path('audit-log/', views.audit_log, name='audit_log'),
]
