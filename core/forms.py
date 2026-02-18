from django import forms

from .models import SchoolProfile


class SearchForm(forms.Form):
    q = forms.CharField(required=False)


class SchoolProfileForm(forms.ModelForm):
    class Meta:
        model = SchoolProfile
        fields = [
            "name",
            "address",
            "phone",
            "motto",
            "section_name",
            "logo",
            "logo_url",
            "bank_name",
            "account_no",
            "account_name",
            "school_fees",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "motto": forms.TextInput(attrs={"class": "form-control"}),
            "section_name": forms.TextInput(attrs={"class": "form-control"}),
            "logo": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
            "logo_url": forms.URLInput(attrs={"class": "form-control"}),
            "bank_name": forms.TextInput(attrs={"class": "form-control"}),
            "account_no": forms.TextInput(attrs={"class": "form-control"}),
            "account_name": forms.TextInput(attrs={"class": "form-control"}),
            "school_fees": forms.TextInput(attrs={"class": "form-control"}),
        }
