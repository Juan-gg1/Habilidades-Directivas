from flask import Flask, render_template, request, send_file, redirect, url_for
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch

app = Flask(__name__)
CSV_PATH = "datos_rendimiento_universidad.csv"


def cargar_datos():
    return pd.read_csv(CSV_PATH)


@app.route("/", methods=["GET"])
def dashboard():

    df_original = cargar_datos()
    df = df_original.copy()

    carrera = request.args.get("carrera")
    anio = request.args.get("anio")

    # FILTROS
    if carrera and carrera != "Todas":
        df = df[df["carrera"] == carrera]

    if anio:
        df = df[df["año"] == int(anio)]

    # KPIs
    promedio_general = round(df["calificacion"].mean(), 2) if not df.empty else 0
    fail_rate = round((df["calificacion"] < 6).mean() * 100, 2) if not df.empty else 0
    en_riesgo = df[df["calificacion"] < 6]

    # Reprobación por materia
    reprobacion = (
        df.assign(reprobado=df["calificacion"] < 6)
        .groupby("materia")["reprobado"]
        .mean()
        .sort_values(ascending=False)
        * 100
    ).round(2)

    # Tendencia
    tendencia = (
        df.groupby("semestre")["calificacion"]
        .mean()
        .round(2)
        .to_dict()
    )

    # Promedio por carrera
    promedio_carrera = (
        df.groupby("carrera")["calificacion"]
        .mean()
        .round(2)
        .sort_values(ascending=False)
    )

    # Mejores
    mejores = df[df["calificacion"] > 9.5]

    # ⚠️ IMPORTANTE → usar df_original
    carreras = df_original["carrera"].unique()
    anios = sorted(df_original["año"].unique())

    return render_template(
        "dashboard.html",
        promedio_general=promedio_general,
        fail_rate=fail_rate,
        en_riesgo=en_riesgo.to_dict(orient="records"),
        reprobacion=reprobacion.head(4).to_dict(),
        tendencia=tendencia,
        carreras=carreras,
        anios=anios,
        promedio_carrera=promedio_carrera.to_dict(),
        mejores=mejores.to_dict(orient="records")
    )

@app.route("/export")
def exportar():
    return send_file(CSV_PATH, as_attachment=True)


@app.route("/import", methods=["POST"])
def importar():
    file = request.files["file"]
    if file:
        file.save(CSV_PATH)
    return redirect(url_for("dashboard"))


from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch


@app.route("/reporte_pdf")
def reporte_pdf():

    df_original = cargar_datos()
    df = df_original.copy()

    # Aplicar mismos filtros que el dashboard
    carrera = request.args.get("carrera")
    anio = request.args.get("anio")

    if carrera and carrera != "Todas":
        df = df[df["carrera"] == carrera]

    if anio:
        df = df[df["año"] == int(anio)]

    # KPIs
    promedio_general = round(df["calificacion"].mean(), 2) if not df.empty else 0
    fail_rate = round((df["calificacion"] < 6).mean() * 100, 2) if not df.empty else 0
    en_riesgo = df[df["calificacion"] < 6]
    mejores = df[df["calificacion"] > 9.5]

    promedio_carrera = (
        df.groupby("carrera")["calificacion"]
        .mean()
        .round(2)
        .sort_values(ascending=False)
    )

    reprobacion = (
        df.assign(reprobado=df["calificacion"] < 6)
        .groupby("materia")["reprobado"]
        .mean()
        .sort_values(ascending=False)
        * 100
    ).round(2)

    # Crear PDF
    doc = SimpleDocTemplate("reporte_dashboard.pdf")
    elements = []
    styles = getSampleStyleSheet()

    # Título
    elements.append(Paragraph("REPORTE DE RENDIMIENTO ACADÉMICO", styles["Heading1"]))
    elements.append(Spacer(1, 12))

    # Fecha
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    elements.append(Paragraph(f"Fecha de generación: {fecha}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # Filtros aplicados
    elements.append(Paragraph("Filtros Aplicados:", styles["Heading2"]))
    elements.append(Paragraph(f"Carrera: {carrera if carrera else 'Todas'}", styles["Normal"]))
    elements.append(Paragraph(f"Año: {anio if anio else 'Todos'}", styles["Normal"]))
    elements.append(Spacer(1, 20))

    # KPIs
    elements.append(Paragraph("Indicadores Generales", styles["Heading2"]))
    elements.append(Paragraph(f"Promedio General: {promedio_general}", styles["Normal"]))
    elements.append(Paragraph(f"Tasa de Reprobación: {fail_rate}%", styles["Normal"]))
    elements.append(Paragraph(f"Alumnos en Riesgo: {len(en_riesgo)}", styles["Normal"]))
    elements.append(Spacer(1, 20))

    # Promedio por carrera
    elements.append(Paragraph("Promedio por Carrera", styles["Heading2"]))
    elements.append(Spacer(1, 10))

    data_pc = [["Carrera", "Promedio"]]
    for c, p in promedio_carrera.items():
        data_pc.append([c, str(p)])

    tabla_pc = Table(data_pc)
    tabla_pc.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(tabla_pc)
    elements.append(Spacer(1, 20))

    # Materias con mayor reprobación
    elements.append(Paragraph("Materias con Mayor Reprobación", styles["Heading2"]))
    elements.append(Spacer(1, 10))

    data_rep = [["Materia", "% Reprobación"]]
    for m, r in reprobacion.head(5).items():
        data_rep.append([m, f"{r}%"])

    tabla_rep = Table(data_rep)
    tabla_rep.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(tabla_rep)
    elements.append(Spacer(1, 20))

    # Mejores alumnos
    elements.append(Paragraph("Mejores Calificaciones (>9.5)", styles["Heading2"]))
    elements.append(Spacer(1, 10))

    data_mej = [["ID", "Carrera", "Materia", "Calificación"]]
    for _, row in mejores.iterrows():
        data_mej.append([
            str(row["id_estudiante"]),
            row["carrera"],
            row["materia"],
            str(row["calificacion"])
        ])

    tabla_mej = Table(data_mej)
    tabla_mej.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(tabla_mej)
    elements.append(Spacer(1, 20))

    # Alumnos en riesgo
    elements.append(Paragraph("Alumnos en Riesgo (<6.0)", styles["Heading2"]))
    elements.append(Spacer(1, 10))

    data_riesgo = [["ID", "Carrera", "Materia", "Calificación"]]
    for _, row in en_riesgo.iterrows():
        data_riesgo.append([
            str(row["id_estudiante"]),
            row["carrera"],
            row["materia"],
            str(row["calificacion"])
        ])

    tabla_riesgo = Table(data_riesgo)
    tabla_riesgo.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(tabla_riesgo)

    doc.build(elements)

    return send_file("reporte_dashboard.pdf", as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)