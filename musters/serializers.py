from rest_framework import serializers

from musters.models import MusterLine


class MusterLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = MusterLine
        fields = '__all__'




