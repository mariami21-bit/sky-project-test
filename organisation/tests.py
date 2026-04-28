from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import Department, Team, TeamDependency
from .models import TeamType, AuditLog


class OrganisationViewTests(TestCase):
    """Tests for the Organisation app - Student 2 (CWK2)"""

    def setUp(self):
        # Create a regular user and an admin user
        self.user = User.objects.create_user(username='testuser', password='pass1234')
        self.admin = User.objects.create_user(username='adminuser', password='pass1234', is_staff=True)

        # Create sample data
        self.dept = Department.objects.create(
            department_name='Engineering',
            specialisation='Backend systems',
            department_head=self.admin,
        )
        self.team = Team.objects.create(
            team_name='Backend Team',
            department=self.dept,
        )
        self.team2 = Team.objects.create(
            team_name='Frontend Team',
            department=self.dept,
        )
        self.team_type = TeamType.objects.create(
            name='Platform',
            description='Platform engineering teams',
        )
        self.dep = TeamDependency.objects.create(
            team=self.team,
            depends_on_team=self.team2,
            dependency_type='upstream',
        )
        self.client = Client()

    # ── Authentication tests ───────────────────────────────────────────────

    def test_overview_redirects_if_not_logged_in(self):
        """Unauthenticated users should be redirected away from overview."""
        response = self.client.get('/organisation/')
        self.assertNotEqual(response.status_code, 200)

    def test_overview_loads_for_logged_in_user(self):
        """Logged-in users should see the overview page."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Organisation')

    # ── Department tests ──────────────────────────────────────────────────

    def test_department_list_loads(self):
        """Department list page should load and show the test department."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/departments/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Engineering')

    def test_department_detail_loads(self):
        """Department detail page should show department name and teams."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get(f'/organisation/departments/{self.dept.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Engineering')
        self.assertContains(response, 'Backend Team')

    def test_department_search(self):
        """Search should filter departments by name."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/departments/?q=Engineering')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Engineering')

    def test_department_add_by_user(self):
        """Any logged-in user should be able to create a department."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.post('/organisation/departments/add/', {
            'department_name': 'Cloud',
            'specialisation': 'Cloud infrastructure',
            'department_head': '',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Department.objects.filter(department_name='Cloud').exists())

    def test_department_edit_blocked_for_non_admin(self):
        """Non-admin users should not be able to edit departments."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.post(f'/organisation/departments/{self.dept.pk}/edit/', {
            'department_name': 'Hacked',
            'specialisation': '',
        })
        # Should redirect with error, not save
        self.assertFalse(Department.objects.filter(department_name='Hacked').exists())

    def test_department_edit_by_admin(self):
        """Admin users should be able to edit departments."""
        self.client.login(username='adminuser', password='pass1234')
        response = self.client.post(f'/organisation/departments/{self.dept.pk}/edit/', {
            'department_name': 'Engineering Updated',
            'specialisation': 'All backend',
            'department_head': self.admin.pk,
        })
        self.assertEqual(response.status_code, 302)
        self.dept.refresh_from_db()
        self.assertEqual(self.dept.department_name, 'Engineering Updated')

    def test_department_delete_by_admin(self):
        """Admin should be able to delete a department."""
        self.client.login(username='adminuser', password='pass1234')
        dept_id = self.dept.pk
        self.client.post(f'/organisation/departments/{dept_id}/delete/')
        self.assertFalse(Department.objects.filter(pk=dept_id).exists())

    # ── Team Type tests ──────────────────────────────────────────────────

    def test_teamtype_list_loads(self):
        """Team type list should be accessible."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/team-types/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Platform')

    def test_teamtype_add_by_admin(self):
        """Admin can create a new team type."""
        self.client.login(username='adminuser', password='pass1234')
        response = self.client.post('/organisation/team-types/add/', {
            'name': 'Infrastructure',
            'description': 'Infrastructure teams',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(TeamType.objects.filter(name='Infrastructure').exists())

    # ── Dependency tests ─────────────────────────────────────────────────

    def test_dependency_list_loads(self):
        """Dependency list should load and show existing dependency."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/dependencies/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Backend Team')

    def test_dependency_add(self):
        """Any logged-in user can add a dependency."""
        self.client.login(username='testuser', password='pass1234')
        team3 = Team.objects.create(team_name='QA Team', department=self.dept)
        response = self.client.post('/organisation/dependencies/add/', {
            'team': self.team.pk,
            'depends_on_team': team3.pk,
            'dependency_type': 'downstream',
            'description': 'QA validates backend',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(TeamDependency.objects.filter(team=self.team, depends_on_team=team3).exists())

    # ── Org Chart tests ──────────────────────────────────────────────────

    def test_org_chart_loads(self):
        """Org chart page should load for authenticated users."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/org-chart/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Engineering')

    # ── Audit Log tests ──────────────────────────────────────────────────

    def test_audit_log_blocked_for_non_admin(self):
        """Regular users should not see the audit log."""
        self.client.login(username='testuser', password='pass1234')
        response = self.client.get('/organisation/audit-log/')
        self.assertEqual(response.status_code, 302)

    def test_audit_log_visible_for_admin(self):
        """Admins should see the audit log."""
        self.client.login(username='adminuser', password='pass1234')
        response = self.client.get('/organisation/audit-log/')
        self.assertEqual(response.status_code, 200)

    def test_audit_log_created_on_department_add(self):
        """An audit log entry should be created when a department is added."""
        self.client.login(username='testuser', password='pass1234')
        self.client.post('/organisation/departments/add/', {
            'department_name': 'Data',
            'specialisation': 'Data science',
            'department_head': '',
        })
        self.assertTrue(AuditLog.objects.filter(target_model='Department', action='created').exists())
