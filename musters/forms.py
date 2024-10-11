from django import forms
import datetime

RESULTS_CHOICES_BASE = [25, 50, 100, 200]


class SearchForm(forms.Form):
    RESULTS_CHOICES = ((str(i), str(i)) for i in [25, 50, 100, 200])
    personal_name = forms.CharField(label='Personal Name', max_length=100,
                                    required=False)
    vessel = forms.CharField(label='Vessel', max_length=100,
                             required=False)
    start_date = forms.DateField(label='Start Date', required=False,
                                 initial = datetime.date(1861, 1, 1))
    end_date = forms.DateField(label='End Date', required=False,
                               initial = datetime.date(1865, 12, 31))
    place_of_birth = forms.CharField(label='Place Of Birth', max_length=100,
                                     required=False)
    page_results = forms.ChoiceField(label='Results per page', choices=RESULTS_CHOICES,
                                     required=False)
    # choice field picks up the first option by default

