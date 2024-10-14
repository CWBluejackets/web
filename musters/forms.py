from django import forms
import datetime

from .models import STRING_LENGTH

RESULTS_CHOICES_BASE = [25, 50, 100, 200]

DEFAULT_START_DATE = datetime.date(1861, 1, 1)
DEFAULT_END_DATE = datetime.date(1865, 12, 31)


class SearchForm(forms.Form):
    RESULTS_CHOICES = ((str(i), str(i)) for i in [25, 50, 100, 200])
    personal_name = forms.CharField(label='Personal Name', max_length=STRING_LENGTH,
                                    required=False)
    vessel = forms.CharField(label='Vessel', max_length=STRING_LENGTH,
                             required=False)
    start_date = forms.DateField(label='Start Date', required=False,
                                 initial=DEFAULT_START_DATE)
    end_date = forms.DateField(label='End Date', required=False,
                               initial=DEFAULT_END_DATE)
    place_of_birth = forms.CharField(label='Place Of Birth', max_length=STRING_LENGTH,
                                     required=False)
    page_results = forms.ChoiceField(label='Results per page', choices=RESULTS_CHOICES,
                                     required=False)
    # choice field picks up the first option by default
