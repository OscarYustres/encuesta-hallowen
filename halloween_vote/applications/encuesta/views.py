from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Empleado, Grupo, Pregunta, Respuesta, VotoDisfraz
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
                    return redirect('seleccionar_resultados')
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


def seleccionar_resultados(request):
    """Vista para que el usuario elija qué resultados ver"""
    empleado_id = request.session.get('empleado_id')
    
    # Si no hay sesión, redirigir al login
    if not empleado_id:
        return redirect('ingresar_cedula')
    
    empleado = Empleado.objects.get(id=empleado_id)
    
    # Verificar si realmente todos completaron
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    todos_completaron = (empleados_completados == total_empleados)
    
    if not todos_completaron:
        messages.warning(request, "Aún no todos han completado la encuesta")
        return redirect('menu_grupos')
    
    return render(request, 'votaciones/seleccionar_resultados.html', {
        'empleado': empleado,
        'todos_completaron': todos_completaron
    })


def menu_grupos(request):
    empleado_id = request.session.get('empleado_id')
    if not empleado_id:
        return redirect('ingresar_cedula')

    empleado = Empleado.objects.get(id=empleado_id)
    
    # Verificar si TODOS han completado
    total_empleados = Empleado.objects.count()
    empleados_completados = Empleado.objects.filter(respondio_encuesta=True).count()
    todos_completaron = (empleados_completados == total_empleados)
    
    if todos_completaron and empleado.respondio_encuesta:
        return redirect('seleccionar_resultados')
    
    # Excluir el grupo del empleado y el grupo "todos", pero INCLUIR "Disfraces"
    grupos = Grupo.objects.exclude(id=empleado.grupo.id).exclude(nombre='TODOS')
    preguntas = Pregunta.objects.all()
    
    # Verificar qué grupos ya fueron calificados
    grupos_calificados = []
    for grupo in grupos:
        # Si es el grupo "Disfraces", verificar de manera diferente
        if grupo.nombre.lower() == 'disfraces':
            # Verificar si ya votó en disfraces
            ya_voto_disfraz = VotoDisfraz.objects.filter(empleado_votante=empleado).exists()
            if ya_voto_disfraz:
                grupos_calificados.append(grupo.id)
        else:
            # Lógica normal para otros grupos
            respuestas_count = Respuesta.objects.filter(
                empleado=empleado, 
                grupo=grupo
            ).count()
            if respuestas_count >= preguntas.count():
                grupos_calificados.append(grupo.id)
    
    # Resto de la lógica igual...
    return render(request, 'votaciones/menu_grupos.html', {
        'empleado': empleado,
        'grupos': grupos,
        'grupos_calificados': grupos_calificados,
        'preguntas_count': preguntas.count(),
        'todos_completaron': todos_completaron
    })
    
    # return render(request, 'votaciones/menu_grupos.html', {
    #     'empleado': empleado,
    #     'grupos': grupos,
    #     'grupos_calificados': grupos_calificados,
    #     'preguntas_count': preguntas.count()
    # })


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
        return redirect('seleccionar_resultados')
    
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
            avg_puntuacion=Avg('puntuacion')
        )['avg_puntuacion'] or 0
        
        # Calcular promedio por pregunta
        promedios_preguntas = []
        for pregunta in preguntas:
            promedio_pregunta = respuestas_grupo.filter(pregunta=pregunta).aggregate(
                avg=Avg('puntuacion')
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
    
    # LIMITAR A 5 GRUPOS (cambia este número según necesites)
    grupos_mostrar = grupos_resultados[:5]
    
    return render(request, 'votaciones/resultados_grupos.html', {
        'grupos_resultados': grupos_mostrar,  # Cambiado a grupos_mostrar
        'total_empleados': total_empleados,
        'empleados_completados': empleados_completados,
        'preguntas': preguntas
    })
    
    
def votar_disfraz(request, grupo_id):
    empleado_id = request.session.get('empleado_id')
    if not empleado_id:
        return redirect('ingresar_cedula')
    
    empleado_votante = Empleado.objects.get(id=empleado_id)
    grupo_disfraces = Grupo.objects.get(id=grupo_id)
    
    # Verificar si ya votó
    if VotoDisfraz.objects.filter(empleado_votante=empleado_votante).exists():
        messages.warning(request, "Ya has votado por tu disfraz favorito")
        return redirect('menu_grupos')
    
    if request.method == 'POST':
        empleado_disfraz_id = request.POST.get('empleado_disfraz')
        if empleado_disfraz_id:
            empleado_disfraz = Empleado.objects.get(id=empleado_disfraz_id)
            
            # Crear el voto
            VotoDisfraz.objects.create(
                empleado_votante=empleado_votante,
                empleado_disfraz=empleado_disfraz
            )
            messages.success(request, f"¡Votaste por el disfraz de {empleado_disfraz.nombre}! 🎭")
            return redirect('menu_grupos')
    
    # Obtener todos los empleados (excepto el que vota) para mostrar
    empleados = Empleado.objects.exclude(id=empleado_votante.id)
    
    return render(request, 'votaciones/votar_disfraz.html', {
        'empleado': empleado_votante,
        'empleados': empleados,
        'grupo': grupo_disfraces
    })
    
    
    
def resultados_disfraces(request):
    """Vista para mostrar los resultados de la votación de disfraces"""
    # Obtener todos los votos y contar por empleado
    resultados = Empleado.objects.annotate(
        total_votos=Count('votos_recibidos')
    ).filter(total_votos__gt=0).order_by('-total_votos')
    
    # Obtener podio (top 3)
    podio = list(resultados[:3])
    
    # Calcular porcentajes para cada resultado
    max_votos = podio[0].total_votos if podio else 1
    
    for resultado in resultados:
        # Calcular porcentaje relativo al máximo
        resultado.porcentaje = (resultado.total_votos / max_votos) * 100
    
    # Estadísticas generales
    total_votos = VotoDisfraz.objects.count()
    total_empleados_votaron = VotoDisfraz.objects.values('empleado_votante').distinct().count()
    total_empleados = Empleado.objects.count()
    
    # Porcentaje de participación
    if total_empleados > 0:
        participacion = (total_empleados_votaron / total_empleados) * 100
    else:
        participacion = 0
    
    return render(request, 'votaciones/resultados_disfraces.html', {
        'podio': podio,
        'resultados': resultados,
        'total_votos': total_votos,
        'total_empleados_votaron': total_empleados_votaron,
        'total_empleados': total_empleados,
        'participacion': round(participacion, 1),
        'max_votos': max_votos  # Para debug
    })