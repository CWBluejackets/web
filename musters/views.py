from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector


def index(request):
    # main page for faceted search
    template = loader.get_template("musters/index.html")
    context = {}
    return HttpResponse(template.render(context, request))


def detail(request, muster_line_id):
    # page for one result
    template = loader.get_template("musters/detail.html")
    context = {}
    return HttpResponse(template.render(context, request))


