from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector

from .forms import SearchForm


def index(request):
    # main page for faceted search
    template = loader.get_template("musters/index.html")
    context = {}
    # if this is a GET request we need to process the form data
    if request.method == "GET":
        # https://docs.djangoproject.com/en/5.1/ref/request-response/#django.http.QueryDict
        for k, v in request.GET.items():
            if not k.endswith('token'):
                print(f'GET: {k}: {v}')
        # create a form instance and populate it with data from the request:
        form = SearchForm(request.GET)
        # do nothing if the form is completely empty (usually the first time)
        if any([form.personal_name, form.vessel, form.place_of_birth]):
            # https://github.com/simonw/simonwillisonblog/blob/3f5ca05248e409a946b53593f7d11b6f9551044f/blog/views.py#L388-L552
            results = MusterLine.objects.filter(name__value__icontains=form['personal_name'],
                                                sheet__muster__vessel__name__icontains=form['vessel'],
                                                place_of_birth__value__icontains=form['place_of_birth'],
                                                sheet__muster__date__lte=form['start_date'],
                                                sheet__muster__date__gte=form['end_date']
                                                )

        # TODO add the search results
        # https://docs.djangoproject.com/en/5.1/topics/db/queries/
        # https://docs.djangoproject.com/en/5.1/topics/db/search/


    # fallback to blank form
    else:
        form = SearchForm()
        results = []
    return render(request, template_name="musters/index.html",
                  context={"form": form, "results": results})


def detail(request):
    # TODO obtain the result ID
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))
