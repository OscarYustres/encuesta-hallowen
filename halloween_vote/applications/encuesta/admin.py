from django.contrib import admin
from .models import Grupo, Empleado, Pregunta, Respuesta, VotoDisfraz

admin.site.register(Grupo)
admin.site.register(Empleado)
admin.site.register(Pregunta)
admin.site.register(Respuesta)
admin.site.register(VotoDisfraz)
