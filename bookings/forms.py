import secrets

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import Apartment, HousingCompany


class BookingForm(forms.Form):
    description = forms.CharField(
        required=False,
        widget=forms.Textarea,
        label=_("Description"),
        max_length=200
    )


class SignUpForm(UserCreationForm):
    apartment = forms.ModelChoiceField(
        queryset=Apartment.objects.all().order_by("apartment_code"),
        label=_("Apartment")
    )
    invitation_code = forms.CharField(max_length=10, label=_("Invitation code"))

    def clean_invitation_code(self):
        # In this work there can be just one housing company
        housing_company = HousingCompany.objects.first()
        entered_code = self.cleaned_data['invitation_code']
        is_valid = False

        if housing_company:
            is_valid = secrets.compare_digest(entered_code.encode(), housing_company.invitation_code.encode())

        if not is_valid:
            raise ValidationError(_("Invalid invitation code."))

        return entered_code

# https://docs.djangoproject.com/en/6.1/topics/auth/default/#django.contrib.auth.forms.UserCreationForm
# https://docs.djangoproject.com/en/6.1/ref/forms/fields/#modelchoicefield
# https://docs.djangoproject.com/en/6.1/ref/forms/validation/#cleaning-a-specific-field-attribute
