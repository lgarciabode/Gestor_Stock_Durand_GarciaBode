import os
from typing import List
from datetime import datetime
from modules.predictivo import ResultadoPrediccion


def exportar_orden_compra_txt(
    resultados: List[ResultadoPrediccion], 
    ruta_salida: str = "orden_compra_sugerida.txt",
    horizonte_dias: str = "7d"
) -> str:
    """
    Genera un archivo de texto (.txt) formateado con la orden de compra recomendada basándose en los resultados del módulo predictivo.

    Args:
        resultados (List[ResultadoPrediccion]): Lista de DTOs generados por ServicioPrediccion.
        ruta_salida (str): Nombre o ruta del archivo .txt a generar.
        horizonte_dias (str): Clave del horizonte de recompra ('30d', '60d', '90d').

    Returns:
        str: Ruta absoluta del archivo generado.
    """
    # Filtrar solo los ítems que requieren sugerencia de compra (> 0)
    items_a_comprar = [
        r for r in resultados 
        if r.sugerencia_recompra_dias.get(horizonte_dias, 0.0) > 0
    ]

    fecha_emision = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lineas = []
    lineas.append("        TALLER DE TORNERÍA JANNON Y DURAND S.H. - ORDEN DE COMPRA    ")
    lineas.append("------------------------------------------------------------------------")
    lineas.append(f"Fecha de generación : {fecha_emision}")
    lineas.append(f"Horizonte analizado : {horizonte_dias}")
    lineas.append(f"Total repuestos     : {len(items_a_comprar)} ítems sugeridos")
    lineas.append("---------------------------------------------------------------------\n")

    if not items_a_comprar:
        lineas.append(" No se requieren compras de repuestos para el horizonte seleccionado.")
        lineas.append(" El stock actual cubre adecuadamente la demanda proyectada.")
    else:
        # Cabecera de la tabla
        lineas.append(f"{'ID REPUESTO':<15} | {'DESCRIPCIÓN':<35} | {'MÉTODO':<18} | {'CANT. SUGERIDA':<15}")
        lineas.append("-" * 90)

        total_unidades = 0.0
        for r in items_a_comprar:
            cant = r.sugerencia_recompra_dias.get(horizonte_dias, 0.0)
            total_unidades += cant
            lineas.append(
                f"{str(r.repuesto_id):<15} | {r.descripcion[:35]:<35} | {r.metodo_aplicado:<18} | {cant:<15.2f}"
            )

        lineas.append("-" * 90)
        lineas.append(f"TOTAL UNIDADES A COMPRAR: {total_unidades:.2f}")

    lineas.append("\n=====================================================================")
    lineas.append(" Documento generado automáticamente por el Módulo Predictivo de Stock")
    lineas.append("=====================================================================\n")

    contenido = "\n".join(lineas)

    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(contenido)

    return os.path.abspath(ruta_salida)