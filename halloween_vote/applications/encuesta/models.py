from django.db import models

class Grupo(models.Model):
    numero = models.PositiveIntegerField(unique=True)
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return f"Grupo {self.numero} - {self.nombre}"


class Empleado(models.Model):
    cedula = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE)
    respondio_encuesta = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.nombre} ({self.cedula})"


class Pregunta(models.Model):
    texto = models.CharField(max_length=200)

    def __str__(self):
        return self.texto


class Respuesta(models.Model):
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE)
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE)
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE)
    puntuacion = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])

    class Meta:
        unique_together = ('empleado', 'grupo', 'pregunta')

    def __str__(self):
        return f"{self.empleado} → {self.grupo} → {self.pregunta}: {self.puntuacion}"
    
    
    
class VotoDisfraz(models.Model):
    empleado_votante = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='votos_emitidos')
    empleado_disfraz = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='votos_recibidos')
    fecha_voto = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('empleado_votante', 'empleado_disfraz')  # Un voto por persona
        verbose_name_plural = "Votos disfraces"
    
    def __str__(self):
        return f"{self.empleado_votante} → {self.empleado_disfraz}"