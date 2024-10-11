from django.db.models.expressions import result
from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector

from .forms import SearchForm, DEFAULT_START_DATE, DEFAULT_END_DATE


def index(request):
    # main page for faceted search
    template = loader.get_template("musters/index.html")
    context = {}
    # if this is a GET request we need to process the form data
    # https://docs.djangoproject.com/en/5.1/ref/request-response/#django.http.QueryDict
    for k, v in request.GET.items():
        if not k.endswith('token'):
            print(f'GET: {k}: {v}')
    # create a form instance and populate it with data from the request:
    form = SearchForm(request.GET)
    # do nothing if the form is completely empty (usually the first time)
    personal_name = request.GET.get('personal_name')
    vessel = request.GET.get('vessel')
    place_of_birth = request.GET.get('place_of_birth')
    start_date = request.GET.get('start_date') or DEFAULT_START_DATE
    end_date = request.GET.get('end_date') or DEFAULT_END_DATE

    if any([personal_name, vessel, place_of_birth]):
        # https://github.com/simonw/simonwillisonblog/blob/3f5ca05248e409a946b53593f7d11b6f9551044f/blog/views.py#L388-L552
        results = MusterLine.objects.filter(name__value__icontains=personal_name,
                                            sheet__muster__vessel__name__icontains=vessel,
                                            where_born__value__icontains=place_of_birth,
                                            sheet__muster__date__lte=start_date,
                                            sheet__muster__date__gte=end_date
                                            )
    else:
        results = []
    # TODO add the search results
    # https://docs.djangoproject.com/en/5.1/topics/db/queries/
    # https://docs.djangoproject.com/en/5.1/topics/db/search/
    return render(request, template_name="musters/index.html",
                  context={"form": form, "results": results})


def detail(request):
    # TODO obtain the result ID
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))
