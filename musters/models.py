from django.db import models


# By default, Django gives each model an auto-incrementing primary key with the type specified
# per app in AppConfig.default_auto_field or globally in the DEFAULT_AUTO_FIELD setting.

# https://dba.stackexchange.com/questions/44956/good-explanation-of-cascade-on-delete-update-behavior
# ON DELETE CASCADE = 'leave no orphans"

# field types
# https://docs.djangoproject.com/en/5.1/ref/models/fields/

STRING_LENGTH = 100


class Vessel(models.Model):
    name = models.CharField("vessel name", max_length=STRING_LENGTH, unique=True)
    image_url = models.URLField("image URL", blank=True, null=True)
    # or ImageField if that's what we want
    wiki_url = models.URLField("Wikipedia URL", blank=True, null=True)
    notes = models.TextField(blank=True, null=True)


class Muster(models.Model):
    vessel = models.ForeignKey(Vessel, on_delete=models.CASCADE)
    # TODO check that DateField works back to 1861
    # Note: Always use DateField with a datetime.date instance.
    # If you have a datetime.datetime instance, it’s recommended to convert it to a datetime.date first.
    date = models.DateField()


class Sheet(models.Model):
    muster = models.ForeignKey(Muster, on_delete=models.CASCADE)
    filename = models.CharField(max_length=STRING_LENGTH, null=True, blank=True)
    form_type = models.CharField(max_length=STRING_LENGTH)
    nara_url = models.URLField("NARA URL", blank=True, null=True)
    nara_volume_no = models.IntegerField("NARA Volume")
    nara_sheet_no = models.IntegerField("NARA Sheet No")


class MusterCell(models.Model):
    machine_string = models.CharField(max_length=STRING_LENGTH)
    confidence = models.FloatField()
    corrected_string = models.CharField(max_length=STRING_LENGTH, blank=True, null=True)
    value = models.CharField(max_length=STRING_LENGTH)
    contains_ditto = models.BooleanField(default=False)
    
    class Meta:
        indexes = [
            models.Index(fields=['value'], name='value_idx'),
            models.Index(fields=['machine_string'], name='machine_string_idx'),
            models.Index(fields=['corrected_string'], name='corrected_string_idx'),
        ]


class DerivedCell(models.Model):
    value = models.CharField(max_length=STRING_LENGTH, blank=True, null=True)


class MusterLine(models.Model):
    sheet = models.ForeignKey(Sheet, on_delete=models.CASCADE)
    row_no = models.IntegerField()
    # related_name
    # https://stackoverflow.com/questions/22538563/django-reverse-accessors-for-foreign-keys-clashing
    name = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                             related_name="name2line")
    ship_no = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                related_name="ship_no2line")
    rating = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                               related_name="rating2line")
    where_born = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                   related_name="where_born2line")
    occupation = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                   related_name="occupation2line")
    age = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                            related_name="age2line")
    where_enlisted = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                       related_name="where_enlisted2line")
    date_of_enlistment = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                           related_name="date_of_enlistment2line")
    term_of_enlistment = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                           related_name="term2line")
    eyes_hair_complexion = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                                             related_name="ehc2line")
    height = models.ForeignKey(MusterCell, on_delete=models.CASCADE, null=True,
                               related_name="height2line")
    country_of_birth = models.ForeignKey(DerivedCell, on_delete=models.CASCADE, null=True,
                                         related_name="cob2line")
    ethnicity = models.ForeignKey(DerivedCell, on_delete=models.CASCADE, null=True,
                                  related_name="ethnicity2line")


class AncestryRecord(models.Model):
    muster_line = models.ForeignKey(MusterLine, on_delete=models.CASCADE)
    record_type = models.CharField(max_length=STRING_LENGTH)
    ancestry_url = models.URLField("Ancestry URL")
    confidence_score = models.FloatField()

