from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from . import views

urlpatterns = [
                  path('', views.index, name='index'),
                  path("detail", views.detail, name='detail'),
                  path('name-autocomplete', views.name_autocomplete, name='name-autocomplete'),
                  path('rating-autocomplete', views.rating_autocomplete, name='rating-autocomplete'),
                  path('where-born-autocomplete', views.where_born_autocomplete, name='where-born-autocomplete'),
                  path('where-enlisted-autocomplete', views.where_enlisted_autocomplete, name='where-enlisted-autocomplete'),
                  path('occupation-autocomplete', views.occupation_autocomplete, name='occupation-autocomplete'),
              ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
