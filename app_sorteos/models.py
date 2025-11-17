from django.db import models
from django.contrib.auth.models import User
from datetime import date


class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    dpi = models.CharField(max_length=20, unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.CharField(max_length=150, blank=True)
    fecha_nacimiento = models.DateField()

    def __str__(self):
        return self.nombre

    @property
    def cumple_mes(self):
        """Retorna True si el cliente cumple años en el mes actual"""
        return self.fecha_nacimiento.month == date.today().month


class Sorteo(models.Model):
    nombre = models.CharField(max_length=50)
    multiplicador = models.DecimalField(max_digits=6, decimal_places=2)
    sorteos_diarios = models.IntegerField()

    def __str__(self):
        return self.nombre


class EventoSorteo(models.Model):
    sorteo = models.ForeignKey(Sorteo, on_delete=models.CASCADE)
    fecha_evento = models.DateField()
    numero_ganador = models.IntegerField(null=True, blank=True)
    estado = models.CharField(max_length=20, default="Activo")  # Activo / Cerrado / Desierto / Con Ganador

    def __str__(self):
        return f"{self.sorteo.nombre} - {self.fecha_evento}"


class Apuesta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    evento = models.ForeignKey(EventoSorteo, on_delete=models.CASCADE)
    numero_apostado = models.IntegerField()
    monto = models.DecimalField(max_digits=8, decimal_places=2)
    fecha_apuesta = models.DateTimeField(auto_now_add=True)
    atendido_por = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.cliente.nombre} - {self.numero_apostado}"


class Premio(models.Model):
    apuesta = models.ForeignKey(Apuesta, on_delete=models.CASCADE)
    monto_premio = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_pago = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=20, default="Pendiente")

    def __str__(self):
        return f"Premio de {self.apuesta.cliente.nombre} - {self.estado}"
from django.db.models.signals import post_save
from django.dispatch import receiver

# 🧩 Asignar rol automáticamente cuando se crea un nuevo usuario
@receiver(post_save, sender=User)
def asignar_roles(sender, instance, created, **kwargs):
    if created:
        if instance.username == 'julissa':  # Tu usuario admin
            instance.is_superuser = True
            instance.is_staff = True
        else:
            instance.is_superuser = False
            instance.is_staff = False  # Los vendedores no pueden entrar al admin
        instance.save()
