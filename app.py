import random
import math
from flask import Flask, render_template, request

app = Flask(__name__)


def _parse_float_form(form, field_name, default_value, minimum_value=None, errors=None):
    raw_value = form.get(field_name, '')
    try:
        parsed_value = float(raw_value)
    except (TypeError, ValueError):
        if errors is not None:
            errors.append(f'El campo "{field_name}" tiene un valor inválido; se usó el valor por defecto.')
        return default_value

    if minimum_value is not None and parsed_value < minimum_value:
        if errors is not None:
            errors.append(f'El campo "{field_name}" debe ser mayor o igual a {minimum_value}; se usó el valor por defecto.')
        return default_value

    return parsed_value

@app.route('/')
def index():
    # Pantalla inicial limpia
    return render_template('interfaz.html', calculado=False)

@app.route('/optimizar', methods=['POST'])
def optimizar_planta():
    # FASE INICIAL: Datos de identificación de la libreta
    errores = []
    datos_proyecto = {
        "alumno": request.form.get('alumno', 'Antonio Aranda Lemus'),
        "companero": request.form.get('companero', 'Aldo Salvador Vega Mendoza'),
        "institucion": "Tecnológico Superior de Apatzingán (ITSA)",
        "proyecto": "Ingeniería de Procesos Administrativos Sustentables",
        "materia": "Sistemas de Eventos Discretos / Gestión de Calidad"
    }

    # ==========================================
    # CAPÍTULO 3: ESTUDIO DE TIEMPOS
    # ==========================================
    tiempo_observado = _parse_float_form(request.form, 'tiempo_observado', 4.50, 0.0, errores)
    calificacion_desempeno = _parse_float_form(request.form, 'calificacion_desempeno', 1.10, 0.0, errores)
    factor_tolerancia = _parse_float_form(request.form, 'factor_tolerancia', 0.15, 0.0, errores)
    
    # Fórmulas de Medición de Tiempos (Meyers)
    tiempo_normal = tiempo_observado * calificacion_desempeno
    tiempo_estandar = tiempo_normal * (1 + factor_tolerancia)
    
    # Muestreo de ciclos para la tabla de productividad
    tabla_productividad = []
    random.seed(42) # Mantener consistencia en la muestra
    for i in range(1, 6):
        t_obs_ciclo = tiempo_observado * random.uniform(0.95, 1.05)
        t_norm_ciclo = t_obs_ciclo * calificacion_desempeno
        t_est_ciclo = t_norm_ciclo * (1 + factor_tolerancia)
        tabla_productividad.append({
            "ciclo": i,
            "tiempo_obs": round(t_obs_ciclo, 2),
            "tiempo_normal": round(t_norm_ciclo, 2),
            "tiempo_estandar": round(t_est_ciclo, 2)
        })

# ==========================================
    # CAPÍTULO 4: DISEÑO DEL PROCESO Y RESILIENCIA
    # ==========================================
    demanda_turno = _parse_float_form(request.form, 'demanda_turno', 120.0, 1.0, errores)
    tiempo_turno = 480.0 # 8 horas de turno en minutos
    
    # Cálculo del Takt Time (Ritmo de procesamiento)
    takt_time = tiempo_turno / demanda_turno

    # --- NUEVA LÓGICA DE RESILIENCIA ANTE FALLAS (Págs. 152-163) ---
    factor_disponibilidad = _parse_float_form(request.form, 'disponibilidad', 0.90, 0.1, errores)
    tiempo_reparacion = _parse_float_form(request.form, 'tiempo_reparacion', 30.0, 1.0, errores)

    capacidad_ajustada = demanda_turno / factor_disponibilidad
    buffer_seguridad = (tiempo_estandar / takt_time) * tiempo_reparacion
    indice_resiliencia = (capacidad_ajustada - demanda_turno) / demanda_turno
    # ---------------------------------------------------------------
    
    # Definición de las operaciones en la Hoja de Ruta (Secuenciación GIRSU)
    # NOTA: Cambié los nombres a GIRSU para que coincidan con tu proyecto Delfín
    estaciones_base = {
        "Estación 1: Recolección y Traslado": tiempo_estandar * 0.7,
        "Estación 2: Selección y Lavado": tiempo_estandar * 1.4,
        "Estación 3: Transformación a Biogás/Reuso": tiempo_estandar * 0.9
    }
    
    hoja_ruta_balanceo = []
    total_tiempo_linea = 0
    for nombre, t_operacion in estaciones_base.items():
        fraccion_equipo = t_operacion / takt_time
        maquinas_necesarias = math.ceil(fraccion_equipo) # Redondeo al entero superior (Meyers)
        total_tiempo_linea += t_operacion
        
        hoja_ruta_balanceo.append({
            "estacion": nombre,
            "tiempo_operacion": round(t_operacion, 2),
            "fraccion_equipo": round(fraccion_equipo, 4),
            "operadores_req": maquinas_necesarias
        })
        
    # Eficiencia de la Línea de Ensamble/Procesamiento
    num_estaciones = len(hoja_ruta_balanceo)
    estacion_cuello_botella = max(estaciones_base.values())
    eficiencia_linea = (total_tiempo_linea / (num_estaciones * estacion_cuello_botella)) * 100

    # ==========================================
    # CAPÍTULO 5: TÉCNICAS DE ANÁLISIS DE FLUJO (Matriz From-To)
    # ==========================================
    # Datos de transportación de residuos en kg (Laboratorios -> Almacenes NOM-052)
    matriz_from_to = {
        "Laboratorio A (Química)": {"Inflamables": 45, "Tóxicos": 25, "Corrosivos": 15},
        "Laboratorio B (Bioquímica)": {"Inflamables": 20, "Tóxicos": 55, "Corrosivos": 10},
        "Laboratorio C (Ambiental)": {"Inflamables": 10, "Tóxicos": 30, "Corrosivos": 65}
    }
    
    # Totales e indicadores cruzados automáticos
    totales_origen = {lab: sum(destinos.values()) for lab, destinos in matriz_from_to.items()}
    totales_destino = {
        "Inflamables": sum(matriz_from_to[lab]["Inflamables"] for lab in matriz_from_to),
        "Tóxicos": sum(matriz_from_to[lab]["Tóxicos"] for lab in matriz_from_to),
        "Corrosivos": sum(matriz_from_to[lab]["Corrosivos"] for lab in matriz_from_to)
    }
    gran_total = sum(totales_destino.values())

    return render_template(
        'interfaz.html',
        calculado=True,
        proyecto=datos_proyecto,
        errores=errores,
        tiempo_observado=tiempo_observado,
        calificacion_desempeno=calificacion_desempeno,
        factor_tolerancia=factor_tolerancia,
        tiempo_estandar=round(tiempo_estandar, 2),
        tabla_productividad=tabla_productividad,
        demanda_turno=demanda_turno,
        takt_time=round(takt_time, 2),
        hoja_ruta=hoja_ruta_balanceo,
        eficiencia_linea=round(eficiencia_linea, 2),
        matriz=matriz_from_to,
        totales_origen=totales_origen,
        totales_destino=totales_destino,
        gran_total=gran_total,
        # --- NUEVAS VARIABLES DE RESILIENCIA ---
        factor_disponibilidad=factor_disponibilidad,
        tiempo_reparacion=tiempo_reparacion,
        capacidad_ajustada=round(capacidad_ajustada, 2),
        buffer_seguridad=round(buffer_seguridad, 2),
        indice_resiliencia=round(indice_resiliencia, 4)
    )

if __name__ == '__main__':
    app.run(debug=True)