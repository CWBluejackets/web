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

    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # create a form instance and populate it with data from the request:
        form = SearchForm(request.POST)
    # if a GET (or any other method) we'll create a blank form
    else:
        form = SearchForm()

    return render(request, "index.html", {"form": form})


def detail(request, muster_line_id):
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))
