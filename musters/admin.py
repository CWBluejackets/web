from django.contrib import admin
from musters.models import Vessel, Muster, Sheet, MusterCell, DerivedCell, MusterLine, AncestryRecord

class VesselAdmin(admin.ModelAdmin):
    list_display = ('name','image_url','wiki_url')
    
class MusterAdmin(admin.ModelAdmin):
    list_display = ('vessel','date')
    
class SheetAdmin(admin.ModelAdmin):
    list_display = ('muster','filename','form_type')
    
class MusterCellAdmin(admin.ModelAdmin):
    list_display = ('machine_string','confidence','corrected_string','value','contains_ditto')
    
    
# Register your models here.
admin.site.register(Vessel, VesselAdmin)
admin.site.register(Muster, MusterAdmin)
admin.site.register(Sheet, SheetAdmin)
admin.site.register(MusterCell, MusterCellAdmin)