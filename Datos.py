import pandas as pd
import matplotlib.pyplot as plt

#Pedro Lezama Month
#Juan Gutierrez Reyes

# Cargar archivo de datos
# Decimos como decodificar el archivo uft-8 para caracteres especiales
df = pd.read_csv("datos_rendimiento_universidad.csv", encoding="utf-8")


#Materias con mayor indice de reprobar
df["reprobado"] = df["calificacion"] < 6


reprobacion = df.groupby("materia")["reprobado"].mean() * 100
reprobacion = reprobacion.sort_values(ascending=False)

print("\nMaterias con mayor indice de reprobacion:")
print(reprobacion)

#Carreras con mayor promedio
promedio_carrera = df.groupby("carrera")["calificacion"].mean()
promedio_carrera = promedio_carrera.sort_values(ascending=False)

print("\nCarreras con mayor promedio:")
print(promedio_carrera)

#Tendencias por semestre
promedio_semestre = df.groupby("semestre")["calificacion"].mean()

print("\nPromedio por semestre:")
print(promedio_semestre)

# Riesgos academicos
promedio_estudiante = df.groupby("id_estudiante")["calificacion"].mean()

riesgo = promedio_estudiante[promedio_estudiante < 6]

print("\nEstudiantes en riesgo académico:")
print(riesgo)
