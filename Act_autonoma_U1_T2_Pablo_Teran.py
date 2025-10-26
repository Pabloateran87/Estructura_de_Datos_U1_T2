
from dataclasses import dataclass
from typing import List, Optional, Tuple
import re, statistics, csv

# =============================================================
# PARTE A — MANEJO DE CADENAS
# =============================================================

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

def limpiar_espacios(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())

def normalizar_nombre(nombre: str) -> str:
    return ' '.join(p.capitalize() for p in limpiar_espacios(nombre).split())

def validar_email_simple(email: str) -> bool:
    return bool(EMAIL_RE.match(email.strip()))

def normalizar_carrera(carrera: str) -> str:
    return limpiar_espacios(carrera).upper()


# =============================================================
# PARTE C — REGISTRO CON @dataclass
# =============================================================

@dataclass
class Estudiante:
    nombre: str
    email: str
    semestre: int
    carrera: str

    def __post_init__(self):
        self.nombre = normalizar_nombre(self.nombre)
        self.carrera = normalizar_carrera(self.carrera)
        if not isinstance(self.semestre, int) or self.semestre < 1:
            raise ValueError("semestre debe ser un entero >= 1")
        if not validar_email_simple(self.email):
            raise ValueError(f"email inválido: {self.email}")

    def to_row(self) -> tuple[str, str, int, str]:
        return (self.nombre, self.email, self.semestre, self.carrera)


# =============================================================
# PARTE D — CRUD
# =============================================================

def agregar(estudiantes: List[Estudiante], est: Estudiante) -> bool:
    if any(e.email.lower() == est.email.lower() for e in estudiantes):
        return False
    estudiantes.append(est)
    return True

def buscar_por_email(estudiantes: List[Estudiante], email: str) -> Optional[Estudiante]:
    email = email.strip().lower()
    for e in estudiantes:
        if e.email.lower() == email:
            return e
    return None

def filtrar_por_carrera(estudiantes: List[Estudiante], carrera: str) -> List[Estudiante]:
    carrera = carrera.strip().upper()
    return [e for e in estudiantes if e.carrera == carrera]

def actualizar_semestre(estudiantes: List[Estudiante], email: str, nuevo_semestre: int) -> bool:
    e = buscar_por_email(estudiantes, email)
    if e is None or nuevo_semestre < 1:
        return False
    e.semestre = nuevo_semestre
    return True

def eliminar_por_email(estudiantes: List[Estudiante], email: str) -> bool:
    email = email.strip().lower()
    for i, e in enumerate(estudiantes):
        if e.email.lower() == email:
            estudiantes.pop(i)
            return True
    return False

def ordenar_por_semestre_y_nombre(estudiantes: List[Estudiante]) -> None:
    estudiantes.sort(key=lambda e: (e.semestre, e.nombre))

def exportar_csv_con_promedio(estudiantes: List[Estudiante], ruta: str, promedio: float) -> None:
    """Exporta el listado con una fila final que muestra el promedio de semestres (Parte B)."""
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(["nombre", "email", "semestre", "carrera"])
        for e in estudiantes:
            w.writerow(list(e.to_row()))
        w.writerow([])
        w.writerow(["PROMEDIO SEMESTRE", "", f"{promedio:.2f}", ""])


# =============================================================
# PARTE B — CÁLCULO DEL PROMEDIO DE SEMESTRES
# =============================================================

def stats_semestres(estudiantes: List[Estudiante]) -> Tuple[float, int, int]:
    """Calcula el promedio, mínimo y máximo de los semestres registrados."""
    if not estudiantes:
        return (0.0, 0, 0)
    sems = [e.semestre for e in estudiantes]
    prom = statistics.fmean(sems)
    return (prom, min(sems), max(sems))


# =============================================================
# TEXTO BASE (de la captura oficial del PDF)
# =============================================================

TEXTO_BASE = """
"  juan  perez  ; jperez@unach.edu.ec ; 2 ; Ciencia de datos
, maria  LOPEZ; mlopez@unach.edu.ec;3; ciencia de datos
, ana  suarez; asuarez@unach.edu.ec;1; inteligencia artificial "
"""

def parsear_linea(linea: str) -> Optional[Estudiante]:
    linea = linea.strip()
    if linea.startswith('"'):
        linea = linea[1:]
    if linea.endswith('"'):
        linea = linea[:-1]
    linea = linea.lstrip(',').strip()

    partes = re.split(r"[;,\|]", linea)
    if len(partes) < 4:
        return None

    nombre = normalizar_nombre(partes[0])
    email = limpiar_espacios(partes[1]).lower()
    semestre_txt = limpiar_espacios(partes[2])
    carrera = normalizar_carrera(partes[3])

    if not validar_email_simple(email):
        return None
    try:
        semestre = int(semestre_txt)
    except ValueError:
        return None

    try:
        return Estudiante(nombre=nombre, email=email, semestre=semestre, carrera=carrera)
    except ValueError:
        return None

def construir_lista_desde_texto(texto: str) -> List[Estudiante]:
    estudiantes: List[Estudiante] = []
    for linea in texto.strip().splitlines():
        if not linea.strip():
            continue
        est = parsear_linea(linea)
        if est is not None:
            agregar(estudiantes, est)
    return estudiantes


# =============================================================
# EJECUCIÓN PRINCIPAL (A + B + C + D)
# =============================================================

if __name__ == "__main__":
    estudiantes = construir_lista_desde_texto(TEXTO_BASE)
    ordenar_por_semestre_y_nombre(estudiantes)

    # -------- PARTE B: Cálculo y visualización --------
    prom, minimo, maximo = stats_semestres(estudiantes)
    print("=== PARTE B — Promedio de semestres ===")
    print(f"Promedio: {prom:.2f} | Mínimo: {minimo} | Máximo: {maximo}")

    # Exportar CSV incluyendo el promedio en la última fila
    csv_path = "resultados_estudiantes.csv"
    exportar_csv_con_promedio(estudiantes, csv_path, prom)

    print(f"Archivo CSV generado correctamente en: {csv_path}")
