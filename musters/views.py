import datetime

from django.core.paginator import Paginator
from django.db.models.expressions import result
from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector
from django.http import JsonResponse
from django.db.models import Count
from django.db.models import Q
import csv

from .forms import SearchForm, DEFAULT_START_DATE, DEFAULT_END_DATE, PAGE_SIZES


DEFAULT_PAGE_SIZE = PAGE_SIZES[0]

# Confidence thresholds from pipeline-workflows.json
conf_thresholds = {'name' : 0.56, 'rating': 0.3, 'where_born': 0.3, 'occupation': 0.61, 'age': 0.6, 'where_enlisted' : 0.4, 'date_of_enlistment':0.31, 'ship_no':0.74, 'term_of_enlistment' : 0.35, 'eyes_hair_complexion' : 0.3, 'height':0.56}

def makeConfImage(result, field):
    conf = result.confidence
    
    print(result.contains_ditto)
    
    if (result.machine_string != result.value) and (not result.contains_ditto): 
        return 'conf_checked.png'
    else:
        if conf > conf_thresholds[field]:
            return 'conf_high.png'
        elif conf > conf_thresholds[field]*0.66:
            return 'conf_med.png'
        elif conf > conf_thresholds[field]*0.33:
            return 'conf_low.png'
        else:
            return 'conf_vlow.png'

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
    
    all_fields = request.GET.get('all_fields')
    
    vessel_multiple = False
    
    personal_name = request.GET.get('personal_name')
    if personal_name:
        search_arguments['name__value__icontains'] = personal_name
    vessel = request.GET.get('vessel')
    if vessel:
        if "," in vessel:
            vessel_multiple = True
        else:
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
    eyes_hair_complexion = request.GET.get('eyes_hair_complexion')
    if eyes_hair_complexion:
        search_arguments['eyes_hair_complexion__value__icontains'] = eyes_hair_complexion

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
    
    if any([all_fields, personal_name, vessel, where_born, rating, where_enlisted, eyes_hair_complexion, occupation]):
        
        print(f'Arguments: {search_arguments}')
        
        if all_fields:
            query = Q(name__value__icontains=all_fields)
            query.add(Q(sheet__muster__vessel__name__icontains=all_fields), Q.OR)
            query.add(Q(where_born__value__icontains=all_fields), Q.OR)
            query.add(Q(rating__value__icontains=all_fields), Q.OR)
            query.add(Q(where_enlisted__value__icontains=all_fields), Q.OR)
            query.add(Q(occupation__value__icontains=all_fields), Q.OR)
            query.add(Q(eyes_hair_complexion__value__icontains=all_fields), Q.OR)
            results = MusterLine.objects.select_related("name","ship_no","rating","where_born","occupation","age","where_enlisted","date_of_enlistment","term_of_enlistment", "eyes_hair_complexion", "height","sheet","sheet__muster__vessel").filter(query).order_by("name")
    
        elif any([personal_name, vessel, where_born, rating, where_enlisted, eyes_hair_complexion, occupation]):
        # https://github.com/simonw/simonwillisonblog/blob/3f5ca05248e409a946b53593f7d11b6f9551044f/blog/views.py#L388-L552
            # ordering required for pagination
            if vessel_multiple:
                vessel_list = [x.strip() for x in vessel.split(",")]
                results = MusterLine.objects.select_related("name","ship_no","rating","where_born","occupation","age","where_enlisted","date_of_enlistment","term_of_enlistment", "eyes_hair_complexion", "height","sheet","sheet__muster__vessel").filter(sheet__muster__vessel__name__in=vessel_list).order_by("name")
            else:
                results = MusterLine.objects.select_related("name","ship_no","rating","where_born","occupation","age","where_enlisted","date_of_enlistment","term_of_enlistment", "eyes_hair_complexion", "height","sheet","sheet__muster__vessel").filter(**search_arguments).order_by("name")
        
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
        
        for result in results:
            result.name.confidence_img = makeConfImage(result.name, 'name')
            result.rating.confidence_img = makeConfImage(result.rating, 'rating')
            result.where_born.confidence_img = makeConfImage(result.where_born, 'where_born')
            result.where_enlisted.confidence_img = makeConfImage(result.where_enlisted, 'where_enlisted')
            result.date_of_enlistment.confidence_img = makeConfImage(result.date_of_enlistment, 'date_of_enlistment')
            result.term_of_enlistment.confidence_img = makeConfImage(result.term_of_enlistment, 'term_of_enlistment')
            result.occupation.confidence_img = makeConfImage(result.occupation, 'where_born')
            result.age.confidence_img = makeConfImage(result.age, 'age')
            result.eyes_hair_complexion.confidence_img = makeConfImage(result.eyes_hair_complexion, 'eyes_hair_complexion')
            result.height.confidence_img = makeConfImage(result.height, 'height')
            result.ship_no.confidence_img = makeConfImage(result.ship_no, 'ship_no')       
        
    else:
        nbr_results = 0
        page_obj = None
        searching = False
        nbr_pages = 0
        
    show_conf = True if request.GET.get('show_confidence') == 'on' else False
    
    get_string = ''
    all_gets = dict(request.GET)
    
    print(all_gets)
    for key in all_gets:
        get_string = get_string+"&"+key+"="+all_gets[key][0]
        

    return render(request, template_name="musters/index.html",
                  context={"form": form,
                           "searching": searching,
                           "nbr_pages": nbr_pages,
                           "nbr_results": nbr_results,
                           "page_obj": page_obj,
                           "get_string": get_string,
                           "show_conf": show_conf})


def detail(request):
    # TODO obtain the result ID
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))
    
def stats(request):
    # TODO obtain the result ID
    # page for one result
    for k, v in request.GET.items():
        if not k.endswith('token'):
            print(f'GET: {k}: {v}')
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
    eyes_hair_complexion = request.GET.get('eyes_hair_complexion')
    if eyes_hair_complexion:
        search_arguments['eyes_hair_complexion__value__icontains'] = eyes_hair_complexion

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
    
    cols_to_fields = {"vessel":"sheet__muster__vessel__name", "name":"name__value", "rating":"rating__value", "where_born":"where_born__value", "where_enlisted":"where_enlisted__value", "term":"term_of_enlistment__value", "occupation":"occupation__value", "age":"age__value", "height":"height__value"}
    
    field = request.GET.get('column')
    
    results = MusterLine.objects.filter(**search_arguments).values(cols_to_fields[field]).annotate(total=Count(cols_to_fields[field])).order_by('-total')[:20]
    
    template = loader.get_template("musters/stats.html")
    context = {"column":field,"results":results,"field":cols_to_fields[field]}
    return HttpResponse(template.render(context, request))
    
def download_csv(request):

    vessel_multiple = False
    
    for k, v in request.GET.items():
        if not k.endswith('token'):
            print(f'GET: {k}: {v}')
    # do nothing if the form is completely empty (usually the first time)
    search_arguments = {}
    personal_name = request.GET.get('personal_name')
    if personal_name:
        search_arguments['name__value__icontains'] = personal_name
    vessel = request.GET.get('vessel')
    if vessel:
        if "," in vessel:
            vessel_multiple = True
        else:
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
    eyes_hair_complexion = request.GET.get('eyes_hair_complexion')
    if eyes_hair_complexion:
        search_arguments['eyes_hair_complexion__value__icontains'] = eyes_hair_complexion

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
    
    if vessel_multiple:
        vessel_list = [x.strip() for x in vessel.split(",")]
        results = MusterLine.objects.select_related("name","ship_no","rating","where_born","occupation","age","where_enlisted","date_of_enlistment","term_of_enlistment", "eyes_hair_complexion", "height","sheet","sheet__muster__vessel").filter(sheet__muster__vessel__name__in=vessel_list).order_by("name")
    else:
        results = MusterLine.objects.select_related("name","ship_no","rating","where_born","occupation","age","where_enlisted","date_of_enlistment","term_of_enlistment", "eyes_hair_complexion", "height","sheet","sheet__muster__vessel").filter(**search_arguments).order_by("name")
    
    response = HttpResponse(
        content_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="cwb_download.csv"'},
    )
    
    writer = csv.writer(response)
    writer.writerow(["Vessel", "Date", "Sheet_filename", "Name", "Name_conf", "Rating", "Rating_conf", "Where_born", "Where_born_conf","Where_enlisted","Where_enlisted_conf","Date_of_enlistment","Date_of_enlistment_conf","Term_of_enlistment","Term_of_enlistment_conf","Occupation","Occupation_conf","Age","Age_conf","Eyes_hair_complexion","Eyes_hair_complexion_conf","Height","Height_conf","Ships_no","Ships_no_conf"])
    for result in results:
        writer.writerow([result.sheet.muster.vessel.name, result.sheet.muster.date, result.sheet.filename, result.name.value,result.name.confidence,result.rating.value,result.rating.confidence,result.where_born.value, result.where_born.confidence, result.where_enlisted.value, result.where_enlisted.confidence, result.date_of_enlistment.value, result.date_of_enlistment.confidence, result.term_of_enlistment.value, result.term_of_enlistment.confidence, result.occupation.value, result.occupation.confidence, result.age.value, result.age.confidence, result.eyes_hair_complexion.value, result.eyes_hair_complexion.confidence, result.height.value, result.height.confidence, result.ship_no.value, result.ship_no.confidence])
    
    
    return response


def get_page_size(request):
    size_str = request.GET.get('page_size')
    if size_str:
        size = int(size_str)
    else:
        size = DEFAULT_PAGE_SIZE
    return size

def autocomplete_query(field, term):
    search_arguments = {}
    
    if len(term) > 1:
        search_arguments[field+'__icontains'] = term.lower()
        results = MusterLine.objects.filter(**search_arguments).values(field).annotate(total=Count(field)).order_by('-total')[:15]
        filtered_suggestions = []
        for result in results:
            print(result)
            filtered_suggestions.append(list(result.values())[0])
    else:
        filtered_suggestions = []
        
    return filtered_suggestions
    
def vessel_autocomplete(request):
    return JsonResponse(autocomplete_query("sheet__muster__vessel__name", request.GET.get('term','')), safe=False)
    
def name_autocomplete(request):
    return JsonResponse(autocomplete_query("name__value", request.GET.get('term','')), safe=False)

def rating_autocomplete(request):
    return JsonResponse(autocomplete_query("rating__value", request.GET.get('term','')), safe=False)
    
def where_born_autocomplete(request):
    return JsonResponse(autocomplete_query("where_born__value", request.GET.get('term','')), safe=False)
    
def where_enlisted_autocomplete(request):
    return JsonResponse(autocomplete_query("where_enlisted__value", request.GET.get('term','')), safe=False)

def occupation_autocomplete(request):
    return JsonResponse(autocomplete_query("occupation__value", request.GET.get('term','')), safe=False)
    

