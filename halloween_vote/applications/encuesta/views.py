from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Empleado, Grupo, Pregunta, Respuesta
from django.db.models import Avg, Count, Sum
from django.contrib.auth.decorators import login_required


def ingresar_cedula(request):
    if request.method == 'POST':
        cedula = request.POST.get('cc')
        try:
            empleado = Empleado.objects.get(cedula=cedula)
            
            # Verificar si TODOS los empleados han completado
            total_empleados = Empleado.objects.count()
            empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
            todos_completaron = (empleados_completados == total_empleados)
            
            if empleado.respondio_encuesta:
                if todos_completaron:
                    # Si ya respondió Y todos completaron → mostrar resultados
                    return redirect('resultados_grupos')
                else:
                    # Si ya respondió pero no todos completaron → gracias normal
                    messages.warning(request, "Ya has respondido la encuesta. ¡Gracias por participar! 🎃")
                    return redirect('gracias')
            
            # Si llega aquí, el empleado NO ha respondido
            if todos_completaron:
                # Si no ha respondido pero todos los demás sí → forzar a responder
                messages.info(request, "¡Último en responder! Completa tu encuesta 🎯")
                request.session['empleado_id'] = empleado.id
                return redirect('menu_grupos')
            else:
                # Flujo normal → ir al menú de grupos
                request.session['empleado_id'] = empleado.id
                return redirect('menu_grupos')
            
        except Empleado.DoesNotExist:
            messages.error(request, "El número de cédula no está registrado en el sistema. 😕")
    
    return render(request, 'votaciones/ingresar_cedula.html')



def menu_grupos(request):
    empleado_id = request.session.get('empleado_id')
    if not empleado_id:
        return redirect('ingresar_cedula')

    empleado = Empleado.objects.get(id=empleado_id)
    
    # Verificar si TODOS han completado (incluyendo este empleado)
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    todos_completaron = (empleados_completados == total_empleados)
    
    # Si todos han completado (incluyendo este), redirigir a resultados
    if todos_completaron and empleado.respondio_encuesta:
        return redirect('resultados_grupos')
    
    # Excluir el grupo del empleado y el grupo "todos"
    grupos = Grupo.objects.exclude(id=empleado.grupo.id).exclude(nombre='TODOS')
    preguntas = Pregunta.objects.all()
    
    # Verificar qué grupos ya fueron calificados por ESTE empleado
    grupos_calificados = []
    for grupo in grupos:
        respuestas_count = Respuesta.objects.filter(
            empleado=empleado, 
            grupo=grupo
        ).count()
        if respuestas_count >= preguntas.count():
            grupos_calificados.append(grupo.id)
    
    # Si este empleado ya calificó todos los grupos, marcarlo como completado
    if len(grupos_calificados) == grupos.count() and not empleado.respondio_encuesta:
        empleado.respondio_encuesta = True
        empleado.save()
        
        # Verificar si AHORA todos han completado
        empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
        if empleados_completados == total_empleados:
            messages.success(request, "¡Felicidades! Eres el último en completar la encuesta 🎉")
            return redirect('resultados_grupos')
        else:
            messages.success(request, "¡Encuesta completada! Gracias por participar 🎃")
            return redirect('gracias')
    
    return render(request, 'votaciones/menu_grupos.html', {
        'empleado': empleado,
        'grupos': grupos,
        'grupos_calificados': grupos_calificados,
        'preguntas_count': preguntas.count(),
        'todos_completaron': todos_completaron
    })
    
    return render(request, 'votaciones/menu_grupos.html', {
        'empleado': empleado,
        'grupos': grupos,
        'grupos_calificados': grupos_calificados,
        'preguntas_count': preguntas.count()
    })


def calificar_grupo(request, grupo_id):
    empleado_id = request.session.get('empleado_id')
    if not empleado_id:
        return redirect('ingresar_cedula')

    empleado = Empleado.objects.get(id=empleado_id)
    
    try:
        grupo = Grupo.objects.get(id=grupo_id)
        preguntas = Pregunta.objects.all()
        
        # Verificar que el empleado no esté calificando su propio grupo
        if grupo.id == empleado.grupo.id:
            messages.error(request, "No puedes calificar tu propio grupo")
            return redirect('menu_grupos')
        
        # Verificar que no haya calificado ya este grupo
        respuestas_count = Respuesta.objects.filter(
            empleado=empleado, 
            grupo=grupo
        ).count()
        if respuestas_count >= preguntas.count():
            messages.info(request, f"Ya calificaste al grupo {grupo.nombre}")
            return redirect('menu_grupos')
        
        if request.method == 'POST':
            # Procesar las respuestas para este grupo
            for pregunta in preguntas:
                key = f"pregunta_{pregunta.id}"
                puntuacion = request.POST.get(key)
                if puntuacion:
                    # Usar update_or_create para evitar duplicados
                    Respuesta.objects.update_or_create(
                        empleado=empleado,
                        grupo=grupo,
                        pregunta=pregunta,
                        defaults={'puntuacion': puntuacion}  # Cambia 'valor' por el nombre correcto de tu campo
                    )
            
            messages.success(request, f"¡Calificación para {grupo.nombre} guardada!")
            return redirect('menu_grupos')
        
        return render(request, 'votaciones/calificar_grupo.html', {
            'empleado': empleado,
            'grupo': grupo,
            'preguntas': preguntas
        })
        
    except Grupo.DoesNotExist:
        messages.error(request, "Grupo no encontrado")
        return redirect('menu_grupos')
    
    
    
def gracias(request):
    # Verificar si todos han completado
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    
    if empleados_completados == total_empleados:
        return redirect('resultados_grupos')
    
    return render(request, 'votaciones/gracias.html')



def estado_encuestas(request):
    """Vista para ver el progreso de las encuestas"""
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    
    # Calcular porcentaje
    porcentaje = (empleados_completados / total_empleados * 100) if total_empleados > 0 else 0
    
    # Obtener progreso por grupo
    grupos_progreso = []
    grupos = Grupo.objects.exclude(nombre='TODOS')
    
    for grupo in grupos:
        empleados_grupo = Empleado.objects.filter(grupo=grupo)
        total_grupo = empleados_grupo.count()
        completados_grupo = empleados_grupo.filter(respondio_encuesta=True).count()
        porcentaje_grupo = (completados_grupo / total_grupo * 100) if total_grupo > 0 else 0
        
        grupos_progreso.append({
            'grupo': grupo,
            'total': total_grupo,
            'completados': completados_grupo,
            'porcentaje': porcentaje_grupo
        })
    
    return render(request, 'votaciones/estado_encuestas.html', {
        'total_empleados': total_empleados,
        'empleados_completados': empleados_completados,
        'porcentaje': porcentaje,
        'grupos_progreso': grupos_progreso,
        'todos_completados': empleados_completados == total_empleados
    })


def resultados_grupos(request):
    """Vista para mostrar los resultados finales"""
    # Verificar si todos completaron la encuesta
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    
    if empleados_completados != total_empleados:
        messages.warning(request, "Aún no todos los empleados han completado la encuesta")
        return redirect('estado_encuestas')
    
    # Calcular resultados por grupo
    grupos_resultados = []
    grupos = Grupo.objects.exclude(nombre='TODOS')
    preguntas = Pregunta.objects.all()
    
    for grupo in grupos:
        # Obtener todas las respuestas para este grupo
        respuestas_grupo = Respuesta.objects.filter(grupo=grupo)
        
        # Calcular promedio general del grupo
        promedio_general = respuestas_grupo.aggregate(
            avg_puntuacion=Avg('puntuacion')  # Cambia 'puntuacion' por el nombre correcto
        )['avg_puntuacion'] or 0
        
        # Calcular promedio por pregunta
        promedios_preguntas = []
        for pregunta in preguntas:
            promedio_pregunta = respuestas_grupo.filter(pregunta=pregunta).aggregate(
                avg=Avg('puntuacion')  # Cambia 'puntuacion' por el nombre correcto
            )['avg'] or 0
            
            promedios_preguntas.append({
                'pregunta': pregunta,
                'promedio': round(promedio_pregunta, 2)
            })
        
        # Contar número de votos recibidos
        votos_recibidos = respuestas_grupo.values('empleado').distinct().count()
        
        grupos_resultados.append({
            'grupo': grupo,
            'promedio_general': round(promedio_general, 2),
            'promedios_preguntas': promedios_preguntas,
            'votos_recibidos': votos_recibidos,
            'total_preguntas': preguntas.count()
        })
    
    # Ordenar grupos por promedio (de mayor a menor)
    grupos_resultados.sort(key=lambda x: x['promedio_general'], reverse=True)
    
    return render(request, 'votaciones/resultados_grupos.html', {
        'grupos_resultados': grupos_resultados,
        'total_empleados': total_empleados,
        'empleados_completados': empleados_completados,
        'preguntas': preguntas
    })