from django import forms

from .models import (
    ClassRoom,
    GradeBoundary,
    GradeRemark,
    Session,
    Student,
    Subject,
    TeacherAssignment,
    Term,
)


class SessionForm(forms.ModelForm):
    class Meta:
        model = Session
        fields = ["name", "is_current"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "is_current": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class TermForm(forms.ModelForm):
    class Meta:
        model = Term
        fields = ["name", "order", "is_current"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "order": forms.NumberInput(attrs={"class": "form-control"}),
            "is_current": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class ClassRoomForm(forms.ModelForm):
    class Meta:
        model = ClassRoom
        fields = ["name", "arm"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "arm": forms.TextInput(attrs={"class": "form-control"}),
        }


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "subject_ar"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "subject_ar": forms.TextInput(attrs={"class": "form-control", "dir": "rtl"}),
        }


class GradeBoundaryForm(forms.ModelForm):
    class Meta:
        model = GradeBoundary
        fields = ["min_score", "max_score", "grade_letter"]
        widgets = {
            "min_score": forms.NumberInput(attrs={"class": "form-control"}),
            "max_score": forms.NumberInput(attrs={"class": "form-control"}),
            "grade_letter": forms.TextInput(attrs={"class": "form-control"}),
        }


class GradeRemarkForm(forms.ModelForm):
    class Meta:
        model = GradeRemark
        fields = ["grade_letter", "remark"]
        widgets = {
            "grade_letter": forms.TextInput(attrs={"class": "form-control"}),
            "remark": forms.TextInput(attrs={"class": "form-control"}),
        }


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "admission_no",
            "first_name",
            "last_name",
            "gender",
            "date_of_birth",
            "class_room",
        ]
        widgets = {
            "admission_no": forms.TextInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "class_room": forms.Select(attrs={"class": "form-select"}),
        }


class UploadFileForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".csv,.xlsx"})
    )


class StudentFilterForm(forms.Form):
    q = forms.CharField(required=False)
    class_room = forms.ModelChoiceField(
        queryset=ClassRoom.objects.all(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class TeacherAssignmentForm(forms.ModelForm):
    class Meta:
        model = TeacherAssignment
        fields = ["teacher", "class_room", "subject", "session", "term"]
        widgets = {
            "teacher": forms.Select(attrs={"class": "form-select"}),
            "class_room": forms.Select(attrs={"class": "form-select"}),
            "subject": forms.Select(attrs={"class": "form-select"}),
            "session": forms.Select(attrs={"class": "form-select"}),
            "term": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["teacher"].queryset = self.fields["teacher"].queryset.filter(role="teacher")
