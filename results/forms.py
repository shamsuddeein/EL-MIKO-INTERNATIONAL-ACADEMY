from django import forms

from academics.models import ClassRoom, Session, Subject, Term


class ScoreSelectionForm(forms.Form):
    class_room = forms.ModelChoiceField(
        queryset=ClassRoom.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    session = forms.ModelChoiceField(
        queryset=Session.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    term = forms.ModelChoiceField(
        queryset=Term.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class UploadFileForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".csv,.xlsx"})
    )


class PublishForm(forms.Form):
    class_room = forms.ModelChoiceField(
        queryset=ClassRoom.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    session = forms.ModelChoiceField(
        queryset=Session.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    term = forms.ModelChoiceField(
        queryset=Term.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class ReviewFilterForm(forms.Form):
    class_room = forms.ModelChoiceField(
        queryset=ClassRoom.objects.all(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    session = forms.ModelChoiceField(
        queryset=Session.objects.all(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    term = forms.ModelChoiceField(
        queryset=Term.objects.all(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class ResultQueryForm(forms.Form):
    session = forms.ModelChoiceField(
        queryset=Session.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    term = forms.ModelChoiceField(
        queryset=Term.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
