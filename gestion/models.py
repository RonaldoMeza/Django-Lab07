from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Usuario(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    telefono = models.CharField(max_length=20, blank=True)
    organizador = models.BooleanField(default=False)  # si puede crear/organizar eventos
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"

class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    organizador = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='eventos_organizados')
    lugar = models.CharField(max_length=200, blank=True)
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    capacidad = models.PositiveIntegerField(null=True, blank=True)  # opcional
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.titulo} ({self.fecha_inicio.date()})"

    @property
    def inscritos_count(self):
        return self.registroeventos.count()

class RegistroEvento(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='registroeventos')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='inscripciones')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    asistencia_confirmada = models.BooleanField(default=False)
    notas = models.TextField(blank=True)

    class Meta:
        unique_together = ('evento', 'usuario')
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"{self.usuario} -> {self.evento}"
