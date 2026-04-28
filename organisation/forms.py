from django import forms
from django.contrib.auth.models import User
from core.models import Department, Team, TeamDependency
from .models import TeamType


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['department_name', 'specialisation', 'department_head']
        labels = {
            'department_name': 'Department Name',
            'specialisation': 'Specialisation',
            'department_head': 'Department Leader',
        }
        widgets = {
            'specialisation': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show real users in the department head dropdown
        self.fields['department_head'].queryset = User.objects.all().order_by('first_name', 'last_name')
        self.fields['department_head'].empty_label = '-- Select Department Leader --'


class TeamTypeForm(forms.ModelForm):
    class Meta:
        model = TeamType
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class DependencyForm(forms.ModelForm):
    class Meta:
        model = TeamDependency
        fields = ['team', 'depends_on_team', 'dependency_type', 'description']
        labels = {
            'team': 'Team',
            'depends_on_team': 'Depends On',
            'dependency_type': 'Dependency Type',
            'description': 'Notes',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['team'].queryset = Team.objects.all().order_by('team_name')
        self.fields['depends_on_team'].queryset = Team.objects.all().order_by('team_name')
        self.fields['team'].empty_label = '-- Select Team --'
        self.fields['depends_on_team'].empty_label = '-- Select Team --'
