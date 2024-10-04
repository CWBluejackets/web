from rest_framework import serializers

from .models import MusterLine, Muster, AncestryRecord, MusterCell, DerivedCell, Sheet, Vessel


class MusterLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = MusterLine
        fields = '__all__'


class MusterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Muster
        fields = '__all__'


class AncestryRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AncestryRecord
        fields = '__all__'


class MusterCellSerializer(serializers.ModelSerializer):
    class Meta:
        model = MusterCell
        fields = '__all__'


class DerivedCellSerializer(serializers.ModelSerializer):
    class Meta:
        model = DerivedCell
        fields = '__all__'


class SheetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sheet
        fields = '__all__'


class VesselSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vessel
        fields = '__all__'

