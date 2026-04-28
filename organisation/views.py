from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import Department, Team, TeamDependency
from .models import TeamType, AuditLog
from .forms import DepartmentForm, TeamTypeForm, DependencyForm


# ──────────────────────────────────────────────
#  ORGANISATION OVERVIEW
# ──────────────────────────────────────────────

@login_required
def organisation_overview(request):
    """Main organisation page: summary cards + department list."""
    departments = Department.objects.all().order_by('department_name')
    teams = Team.objects.all()
    team_types = TeamType.objects.all()
    dependencies = TeamDependency.objects.all()

    # Build per-department team counts for the summary cards
    dept_data = []
    for dept in departments:
        dept_teams = teams.filter(department=dept)
        dept_data.append({
            'dept': dept,
            'team_count': dept_teams.count(),
            'teams': dept_teams,
        })

    return render(request, 'organisation/overview.html', {
        'dept_data': dept_data,
        'total_departments': departments.count(),
        'total_teams': teams.count(),
        'total_types': team_types.count(),
        'total_dependencies': dependencies.count(),
    })


# ──────────────────────────────────────────────
#  DEPARTMENT CRUD
# ──────────────────────────────────────────────

@login_required
def department_list(request):
    query = request.GET.get('q', '').strip()
    departments = Department.objects.all().order_by('department_name')
    if query:
        departments = departments.filter(department_name__icontains=query)
    return render(request, 'organisation/department_list.html', {
        'departments': departments,
        'query': query,
    })


@login_required
def department_detail(request, dept_id):
    dept = get_object_or_404(Department, pk=dept_id)
    teams = Team.objects.filter(department=dept).order_by('team_name')
    return render(request, 'organisation/department_detail.html', {
        'dept': dept,
        'teams': teams,
    })


@login_required
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            dept = form.save()
            AuditLog.objects.create(
                user=request.user,
                action='created',
                target_model='Department',
                target_name=dept.department_name,
                details=f"Created by {request.user.username}",
            )
            messages.success(request, f'Department "{dept.department_name}" created successfully.')
            return redirect('department_list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = DepartmentForm()
    return render(request, 'organisation/department_form.html', {
        'form': form,
        'title': 'Add Department',
        'button': 'Create Department',
    })


@login_required
def department_edit(request, dept_id):
    dept = get_object_or_404(Department, pk=dept_id)
    # Only admin can edit departments
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can edit departments.')
        return redirect('department_list')
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=dept)
        if form.is_valid():
            dept = form.save()
            AuditLog.objects.create(
                user=request.user,
                action='updated',
                target_model='Department',
                target_name=dept.department_name,
                details=f"Updated by {request.user.username}",
            )
            messages.success(request, f'Department "{dept.department_name}" updated.')
            return redirect('department_list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = DepartmentForm(instance=dept)
    return render(request, 'organisation/department_form.html', {
        'form': form,
        'title': 'Edit Department',
        'button': 'Save Changes',
        'dept': dept,
    })


@login_required
def department_delete(request, dept_id):
    dept = get_object_or_404(Department, pk=dept_id)
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can delete departments.')
        return redirect('department_list')
    if request.method == 'POST':
        name = dept.department_name
        dept.delete()
        AuditLog.objects.create(
            user=request.user,
            action='deleted',
            target_model='Department',
            target_name=name,
            details=f"Deleted by {request.user.username}",
        )
        messages.success(request, f'Department "{name}" deleted.')
        return redirect('department_list')
    return render(request, 'organisation/confirm_delete.html', {
        'object_name': dept.department_name,
        'cancel_url': 'department_list',
    })


# ──────────────────────────────────────────────
#  TEAM TYPE CRUD
# ──────────────────────────────────────────────

@login_required
def teamtype_list(request):
    types = TeamType.objects.all().order_by('name')
    return render(request, 'organisation/teamtype_list.html', {'types': types})


@login_required
def teamtype_add(request):
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can add team types.')
        return redirect('teamtype_list')
    if request.method == 'POST':
        form = TeamTypeForm(request.POST)
        if form.is_valid():
            tt = form.save()
            AuditLog.objects.create(
                user=request.user, action='created',
                target_model='TeamType', target_name=tt.name,
            )
            messages.success(request, f'Team type "{tt.name}" created.')
            return redirect('teamtype_list')
    else:
        form = TeamTypeForm()
    return render(request, 'organisation/teamtype_form.html', {
        'form': form, 'title': 'Add Team Type', 'button': 'Create',
    })


@login_required
def teamtype_edit(request, type_id):
    tt = get_object_or_404(TeamType, pk=type_id)
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can edit team types.')
        return redirect('teamtype_list')
    if request.method == 'POST':
        form = TeamTypeForm(request.POST, instance=tt)
        if form.is_valid():
            tt = form.save()
            AuditLog.objects.create(
                user=request.user, action='updated',
                target_model='TeamType', target_name=tt.name,
            )
            messages.success(request, f'Team type "{tt.name}" updated.')
            return redirect('teamtype_list')
    else:
        form = TeamTypeForm(instance=tt)
    return render(request, 'organisation/teamtype_form.html', {
        'form': form, 'title': 'Edit Team Type', 'button': 'Save Changes',
    })


@login_required
def teamtype_delete(request, type_id):
    tt = get_object_or_404(TeamType, pk=type_id)
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can delete team types.')
        return redirect('teamtype_list')
    if request.method == 'POST':
        name = tt.name
        tt.delete()
        AuditLog.objects.create(
            user=request.user, action='deleted',
            target_model='TeamType', target_name=name,
        )
        messages.success(request, f'Team type "{name}" deleted.')
        return redirect('teamtype_list')
    return render(request, 'organisation/confirm_delete.html', {
        'object_name': tt.name,
        'cancel_url': 'teamtype_list',
    })


# ──────────────────────────────────────────────
#  DEPENDENCIES
# ──────────────────────────────────────────────

@login_required
def dependency_list(request):
    deps = TeamDependency.objects.select_related('team', 'depends_on_team').all()
    return render(request, 'organisation/dependency_list.html', {'deps': deps})


@login_required
def dependency_add(request):
    if request.method == 'POST':
        form = DependencyForm(request.POST)
        if form.is_valid():
            dep = form.save()
            AuditLog.objects.create(
                user=request.user, action='created',
                target_model='TeamDependency',
                target_name=str(dep),
            )
            messages.success(request, 'Dependency added.')
            return redirect('dependency_list')
    else:
        form = DependencyForm()
    return render(request, 'organisation/dependency_form.html', {
        'form': form, 'title': 'Add Dependency', 'button': 'Add Dependency',
    })


@login_required
def dependency_delete(request, dep_id):
    dep = get_object_or_404(TeamDependency, pk=dep_id)
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can delete dependencies.')
        return redirect('dependency_list')
    if request.method == 'POST':
        name = str(dep)
        dep.delete()
        AuditLog.objects.create(
            user=request.user, action='deleted',
            target_model='TeamDependency', target_name=name,
        )
        messages.success(request, 'Dependency removed.')
        return redirect('dependency_list')
    return render(request, 'organisation/confirm_delete.html', {
        'object_name': str(dep),
        'cancel_url': 'dependency_list',
    })


# ──────────────────────────────────────────────
#  ORG CHART  (visual tree of departments → teams)
# ──────────────────────────────────────────────

@login_required
def org_chart(request):
    departments = Department.objects.all().order_by('department_name')
    teams = Team.objects.select_related('department').all()
    deps = TeamDependency.objects.select_related('team', 'depends_on_team').all()

    # Build chart data as a simple dict for the template
    chart_data = []
    for dept in departments:
        dept_teams = [t for t in teams if t.department_id == dept.pk]
        chart_data.append({'dept': dept, 'teams': dept_teams})

    # Also build dependency arrows for display
    dep_pairs = [{'from': d.team.team_name, 'to': d.depends_on_team.team_name,
                  'type': d.dependency_type} for d in deps]

    return render(request, 'organisation/org_chart.html', {
        'chart_data': chart_data,
        'dep_pairs': dep_pairs,
    })


# ──────────────────────────────────────────────
#  AUDIT LOG
# ──────────────────────────────────────────────

@login_required
def audit_log(request):
    if not request.user.is_staff:
        messages.error(request, 'Only administrators can view the audit log.')
        return redirect('organisation_overview')
    logs = AuditLog.objects.all()[:100]
    return render(request, 'organisation/audit_log.html', {'logs': logs})
