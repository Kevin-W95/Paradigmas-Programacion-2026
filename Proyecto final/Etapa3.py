import json
import os
import pandas as pd

from Etapa1 import etapa_1_extraccion_y_transformacion
from Etapa2 import etapa_2_analisis_vectorial_y_paralelo

# Guarda los archivos exportados en la misma carpeta de este script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def etapa_3_exportacion_multi_formato(df_riesgo, tiempos_promedio_resolucion):
    print("Iniciando Etapa 3: Exportación Declarativa Multi-Formato...")

    # Formato JSON (alertas_resolucion.json)
    # Diccionario consolidado del Map/Reduce (tiempos promedio por tipo de resolución)
    ruta_json = os.path.join(BASE_DIR, "alertas_resolucion.json")
    with open(ruta_json, "w", encoding="utf-8") as archivo_json:
        json.dump(tiempos_promedio_resolucion, archivo_json, ensure_ascii=False, indent=4)

    # Formato CSV (transacciones_limpias.csv)
    # Sábana completa de transacciones limpias con monto en USD y Score de Anomalía (Z)
    ruta_csv = os.path.join(BASE_DIR, "transacciones_limpias.csv")
    df_riesgo.to_csv(ruta_csv, index=False, encoding="utf-8")

    # Formato Parquet (serie_acumulada.parquet)
    # Serie temporal ordenada con V_acum usando compresión columnar
    ruta_parquet = os.path.join(BASE_DIR, "serie_acumulada.parquet")
    df_serie = df_riesgo[["fecha_hora", "id_transaccion", "estado", "monto_usd", "v_acumulado"]]
    df_serie.to_parquet(ruta_parquet, index=False, compression="snappy")

    print("Etapa 3 finalizada con éxito. Archivos generados:")
    print(f" - {ruta_json}")
    print(f" - {ruta_csv}")
    print(f" - {ruta_parquet}")


if __name__ == "__main__":
    datos_limpios = etapa_1_extraccion_y_transformacion()
    df_procesado, metricas_fraude = etapa_2_analisis_vectorial_y_paralelo(datos_limpios)
    etapa_3_exportacion_multi_formato(df_procesado, metricas_fraude)