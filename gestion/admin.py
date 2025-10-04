from django.contrib import admin
from .models import Usuario, Evento, RegistroEvento
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

class UsuarioInline(admin.StackedInline):
    model = Usuario
    can_delete = False
    verbose_name_plural = 'Perfil'

class UserAdmin(BaseUserAdmin):
    inlines = (UsuarioInline,)

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'organizador', 'fecha_inicio', 'fecha_fin', 'capacidad', 'creado_en')
    list_filter = ('fecha_inicio', 'organizador')
    search_fields = ('titulo', 'descripcion', 'lugar')

@admin.register(RegistroEvento)
class RegistroEventoAdmin(admin.ModelAdmin):
    list_display = ('evento', 'usuario', 'fecha_registro', 'asistencia_confirmada')
    search_fields = ('usuario__user__username', 'evento__titulo')
