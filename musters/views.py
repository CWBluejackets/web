import datetime

from django.core.paginator import Paginator
from django.db.models.expressions import result
from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector

from .forms import SearchForm, DEFAULT_START_DATE, DEFAULT_END_DATE, PAGE_SIZES


DEFAULT_PAGE_SIZE = PAGE_SIZES[0]

def index(request):
    # main page for search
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
    search_arguments = {}
    personal_name = request.GET.get('personal_name')
    if personal_name:
        search_arguments['name__value__icontains'] = personal_name
    vessel = request.GET.get('vessel')
    if vessel:
        search_arguments['sheet__muster__vessel__name__icontains'] = vessel
    where_born = request.GET.get('where_born')
    if where_born:
        search_arguments['where_born__value__icontains'] = where_born
    rating = request.GET.get('rating')
    if rating:
        search_arguments['rating__value__icontains'] = rating
    where_enlisted = request.GET.get('where_enlisted')
    if where_enlisted:
        search_arguments['where_enlisted__value__icontains'] = where_enlisted
    occupation = request.GET.get('occupation')
    if occupation:
        search_arguments['occupation__value__icontains'] = occupation
    eyes_hair_complextion = request.GET.get('eyes_hair_complextion')
    if eyes_hair_complextion:
        search_arguments['eyes_hair_complextion__value__icontains'] = eyes_hair_complextion

    # GET: start_date_month: 3
    # GET: start_date_day: 5
    # GET: start_date_year: 1862
    # GET: end_date_month:
    # GET: end_date_day:
    # GET: end_date_year:
    if request.GET.get('start_date_year'):
        month = request.GET.get('start_date_month') or 1
        day = request.GET.get('start_date_day') or 1
        start_date = datetime.date(year=int(request.GET.get('start_date_year')),
                                   month=int(month), day=int(day))
        search_arguments['sheet__muster__date__lte'] = start_date
    if request.GET.get('end_date_year'):
        month = request.GET.get('end_date_month') or 1
        day = request.GET.get('end_date_day') or 1
        end_date = datetime.date(year=int(request.GET.get('end_date_year')),
                                 month=int(month), day=int(day))
        search_arguments['sheet__muster__date__gte'] = end_date
    start_date = request.GET.get('start_date') or DEFAULT_START_DATE
    end_date = request.GET.get('end_date') or DEFAULT_END_DATE

    if any([personal_name, vessel, where_born, rating, where_enlisted, eyes_hair_complextion, occupation]):
        # https://github.com/simonw/simonwillisonblog/blob/3f5ca05248e409a946b53593f7d11b6f9551044f/blog/views.py#L388-L552
        print(f'Arguments: {search_arguments}')
        # ordering required for pagination
        results = MusterLine.objects.filter(**search_arguments).order_by("name")
        nbr_results = len(results)
        print(f'Number of results: {nbr_results}')
        searching = True
        page_size = get_page_size(request)
        # https://docs.djangoproject.com/en/5.1/topics/pagination/
        page_nbr = request.GET.get("page")
        paginator = Paginator(results, page_size)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        print(f'Page size {page_size}, number {page_nbr}')
        nbr_pages = paginator.num_pages
    else:
        nbr_results = 0
        page_obj = None
        searching = False
        nbr_pages = 0

    return render(request, template_name="musters/index.html",
                  context={"form": form,
                           "searching": searching,
                           "nbr_pages": nbr_pages,
                           "nbr_results": nbr_results,
                           "page_obj": page_obj})


def detail(request):
    # TODO obtain the result ID
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))


def get_page_size(request):
    size_str = request.GET.get('page_size')
    if size_str:
        size = int(size_str)
    else:
        size = DEFAULT_PAGE_SIZE
    return size

