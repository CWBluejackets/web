from django.shortcuts import render
from django.http import HttpResponse
from musters.models import MusterLine
from django.template import loader
from django.contrib.postgres.search import SearchVector
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions

from .models import MusterLine
from .serializers import MusterLineSerializer
from .forms import SearchForm


def index(request):
    # main page for faceted search
    template = loader.get_template("musters/index.html")
    context = {}
    # if this is a POST request we need to process the form data
    if request.method == "POST":
        # https://docs.djangoproject.com/en/5.1/ref/request-response/#django.http.QueryDict
        for k, v in request.POST.items():
            if not k.endswith("token"):
                print(f'POST: {k}: {v}')
        # create a form instance and populate it with data from the request:
        form = SearchForm(request.POST)
        # TODO add the search results
        # https://docs.djangoproject.com/en/5.1/topics/db/queries/
        results = []
    # if a GET (or any other method) we'll create a blank form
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


class MusterLineApiView(APIView):
    # add permission to check if user is authenticated
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        # TODO
        lines = []
        serializer = MusterLineSerializer(lines, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        data = {
            # input arguments:
            # muster sheet
            # row no
            # column by type/workflow
            # either ML string and confidence score
            # or corrected string
            # then set value
        }
        serializer = MusterLineSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
