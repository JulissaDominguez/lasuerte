from django.contrib import admin
from .models import Cliente, Sorteo, EventoSorteo, Apuesta, Premio

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'dpi', 'telefono', 'fecha_nacimiento')
    search_fields = ('nombre', 'dpi')


@admin.register(Sorteo)
class SorteoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'multiplicador', 'sorteos_diarios')


@admin.register(EventoSorteo)
class EventoSorteoAdmin(admin.ModelAdmin):
    list_display = ('sorteo', 'fecha_evento', 'numero_ganador', 'estado')
    list_filter = ('sorteo', 'estado', 'fecha_evento')


@admin.register(Apuesta)
class ApuestaAdmin(admin.ModelAdmin):
    list_display = ('cliente', 'evento', 'numero_apostado', 'monto', 'fecha_apuesta', 'atendido_por')
    list_filter = ('evento', 'atendido_por')
    search_fields = ('cliente__nombre', 'numero_apostado')


@admin.register(Premio)
class PremioAdmin(admin.ModelAdmin):
    list_display = ('apuesta', 'monto_premio', 'fecha_pago', 'estado')
    list_filter = ('estado',)
