from django import forms
import datetime

from .models import STRING_LENGTH

PAGE_SIZES = [25, 50, 100, 200]

DEFAULT_START_DATE = datetime.date(1861, 1, 1)
DEFAULT_END_DATE = datetime.date(1865, 12, 31)
YEARS = list(range(1861, 1866))


class SearchForm(forms.Form):
    PAGE_SIZE_CHOICES = ((str(i), str(i)) for i in [25, 50, 100, 200])
    all_fields = forms.CharField(label='All Fields', max_length=30,
                                    required=False)
    personal_name = forms.CharField(label='Personal Name', max_length=30,
                                    required=False)
    vessel = forms.CharField(label='Vessel', max_length=1000,
                             required=False)
    where_born = forms.CharField(label='Place Of Birth', max_length=30,
                                 required=False)
    rating = forms.CharField(label='Rating', max_length=20,
                             required=False)
    where_enlisted = forms.CharField(label='Place Of Enlistment', max_length=40,
                                     required=False)
    occupation = forms.CharField(label='Occupation', max_length=30,
                                 required=False)
    eyes_hair_complexion = forms.CharField(label='Eyes hair complexion', max_length=20,
                                           required=False)
    start_date = forms.DateField(label='Start Date', required=False,
                                 widget=forms.SelectDateWidget(years=YEARS),
                                 initial=DEFAULT_START_DATE)
    end_date = forms.DateField(label='End Date', required=False,
                               widget=forms.SelectDateWidget(years=YEARS),
                               initial=DEFAULT_END_DATE)
    page_size = forms.ChoiceField(label='Results per page', choices=PAGE_SIZE_CHOICES,
                                  required=False)
    show_confidence = forms.BooleanField(label='Show confidence',
                                  required=False)
    # choice field picks up the first option by default
    # but not for the initial bare GET!
