from django.contrib import admin
from api.models import Recurso

@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'owner', 'completado', 'fecha_creacion')
    list_filter = ('completado', 'fecha_creacion', 'owner')
    search_fields = ('titulo', 'descripcion', 'owner__username')
    readonly_fields = ('fecha_creacion',)
    date_hierarchy = 'fecha_creacion'

    fieldsets = (
        ('Información', {
            'fields': ('titulo', 'descripcion', 'owner')
        }),
        ('Estado', {
            'fields': ('completado',)
        }),
        ('Metadata', {
            'fields': ('fecha_creacion',),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Los usuarios no admin solo ven sus propios recursos."""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            qs = qs.filter(owner=request.user)
        return qs

# Register your models here.
