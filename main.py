import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re
import os


def es_fila_fecha(linea):
    return bool(re.match(r"\d{2}-\d{2}-\d{4}", str(linea).strip()))


def analizar_archivo(filepath, palabras_clave, resultado_text, label_total):
    df = pd.read_excel(filepath, header=None)
    total_combos = 0
    log = []

    bloque = []
    bloque_filas = []

    for idx, row in df.iterrows():
        linea = str(row[0]).strip()

        if es_fila_fecha(linea):
            if bloque:
                total_combos += procesar_bloque(bloque, bloque_filas, log, palabras_clave)
            bloque = []
            bloque_filas = []

        bloque.append(linea)
        bloque_filas.append(idx + 1)

    if bloque:
        total_combos += procesar_bloque(bloque, bloque_filas, log, palabras_clave)

    resultado_text.delete(1.0, tk.END)
    if log:
        for linea in log:
            resultado_text.insert(tk.END, linea + "\n")
        with open("analisis_log.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(log))
    else:
        resultado_text.insert(tk.END, "No se encontraron combos con las palabras clave.\n")

    label_total.config(text=f"Combos contados: {total_combos}")
    return total_combos


def procesar_bloque(bloque, filas, log, palabras_clave):
    total_combos_bloque = 0
    jugos_y_refrescos = 0
    detalles = []

    pattern = r"|".join([fr"(?<![a-záéíóúü]){re.escape(palabra)}(?![a-záéíóúü])" for palabra in palabras_clave])

    for linea, fila in zip(bloque, filas):
        if "combo universitario" in linea.lower():
            match = re.match(r"(\d+)", linea)
            if match:
                cantidad = int(match.group(1))
                total_combos_bloque += cantidad
                detalles.append((f"Fila {fila}", linea))
        elif re.search(pattern, linea.lower()):
            match = re.match(r"(\d+)", linea)
            if match:
                cantidad = int(match.group(1))
                jugos_y_refrescos += cantidad
                detalles.append((f"Fila {fila}", linea))

    combos_contados = min(total_combos_bloque, jugos_y_refrescos)
    if combos_contados > 0:
        for d in detalles:
            log.append(f"{d[0]}: {d[1]}")
        log.append(f"--> Combos contados en este bloque: {combos_contados}\n")

    return combos_contados


def seleccionar_archivo():
    filepath = filedialog.askopenfilename(
        title="Seleccionar archivo Excel",
        filetypes=[("Archivos Excel", "*.xlsx")]
    )
    if filepath:
        label_archivo.config(text=f"Archivo seleccionado: {os.path.basename(filepath)}")
    return filepath


def analizar():
    palabras_input = entrada_palabras.get().strip()
    palabras_clave = [p.strip().lower() for p in palabras_input.split(",") if p.strip()] or ["jugo", "refrescante"]
    if not current_file[0]:
        messagebox.showwarning("Archivo no seleccionado", "Primero seleccione un archivo.")
        return
    analizar_archivo(current_file[0], palabras_clave, resultado_text, label_total)


root = tk.Tk()
root.title("Analizador de Combos Universitarios")
root.geometry("500x500")

current_file = [None]

instruccion = tk.Label(root, text="Seleccione un archivo de comandas y analice los combos universitarios vendidos")
instruccion.pack(pady=5)

frame_input = tk.Frame(root)
frame_input.pack(pady=5)

lbl_palabras = tk.Label(frame_input, text="Palabras clave:")
lbl_palabras.pack(side=tk.LEFT)

entrada_palabras = tk.Entry(frame_input, width=40)
entrada_palabras.insert(0, "jugo, refrescante")
entrada_palabras.pack(side=tk.LEFT, padx=5)

frame_botones = tk.Frame(root)
frame_botones.pack(pady=5)

btn_seleccionar = tk.Button(frame_botones, text="Seleccionar archivo",
                            command=lambda: current_file.__setitem__(0, seleccionar_archivo()))
btn_seleccionar.pack(side=tk.LEFT, padx=5)

btn_analizar = tk.Button(frame_botones, text="Analizar", command=analizar)
btn_analizar.pack(side=tk.LEFT, padx=5)

label_archivo = tk.Label(root, text="Archivo seleccionado: Ninguno")
label_archivo.pack(pady=5)

label_total = tk.Label(root, text="Combos contados: 0", font=("Arial", 10, "bold"))
label_total.pack(pady=5)

resultado_text = tk.Text(root, height=10, width=60)
resultado_text.pack(pady=10)

btn_salir = tk.Button(root, text="Salir", command=root.destroy)
btn_salir.pack(pady=5)

creditos = tk.Label(root, text="Desarrollado por Christian Torres", font=("Arial", 8))
creditos.pack(side=tk.BOTTOM, pady=5)

root.mainloop()
