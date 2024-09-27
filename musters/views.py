from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader


def index(request):
    template = loader.get_template("musters/index.html")
    context = {}
    return HttpResponse(template.render(context, request))