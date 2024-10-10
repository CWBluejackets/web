from django import forms

RESULTS_CHOICES_BASE = [25, 50, 100, 200]


class SearchForm(forms.Form):
    RESULTS_CHOICES = ((str(i), str(i)) for i in [25, 50, 100, 200])
    personal_name = forms.CharField(label='Personal Name', max_length=100,
                                    required=False)
    vessel = forms.CharField(label='Vessel', max_length=100,
                             required=False)
    year = forms.IntegerField(label='Year', min_value=1861, max_value=1865,
                              required=False)
    place_of_birth = forms.CharField(label='Place Of Birth', max_length=100,
                                     required=False)
    page_results = forms.ChoiceField(label='Results per page', choices=RESULTS_CHOICES,
                                     initial=str(RESULTS_CHOICES_BASE[0]))

# to set initial values
# f = ContactForm(initial={"subject": "Hi there!"})
