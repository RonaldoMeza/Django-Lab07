from django import forms
from .models import Evento, RegistroEvento
from django.forms import DateTimeInput

class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = ['titulo', 'descripcion', 'lugar', 'fecha_inicio', 'fecha_fin', 'capacidad', 'organizador']
        widgets = {
            'fecha_inicio': DateTimeInput(attrs={'type': 'datetime-local'}),
            'fecha_fin': DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class RegistroEventoForm(forms.ModelForm):
    class Meta:
        model = RegistroEvento
        fields = ['evento', 'usuario', 'notas']
        widgets = {'evento': forms.HiddenInput()}
