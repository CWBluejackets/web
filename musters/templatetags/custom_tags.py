from django import template

# This is needed for the first/previous/next/last page links (GET URLs) to work.

# https://docs.djangoproject.com/en/5.1/howto/custom-template-tags/
# https://stackoverflow.com/questions/2047622/how-to-paginate-django-with-other-get-variables

register = template.Library()


@register.simple_tag
def url_replace(request, field, value):
    dict_ = request.GET.copy()
    dict_[field] = value
    return dict_.urlencode()
