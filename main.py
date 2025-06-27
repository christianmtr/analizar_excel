import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re
import os


def es_fila_fecha(linea):
    return bool(re.match(r"\d{2}-\d{2}-\d{4}", str(linea).strip()))


def analizar_archivo(filepath, combos_validos, jugos_validos, resultado_text, label_total):
    df = pd.read_excel(filepath, header=None)
    total_combos = 0
    log = []

    bloque = []
    bloque_filas = []

    for idx, row in df.iterrows():
        linea = str(row[0]).strip()

        if es_fila_fecha(linea):
            if bloque:
                total_combos += procesar_bloque(bloque, bloque_filas, log, combos_validos, jugos_validos)
            bloque = []
            bloque_filas = []

        bloque.append(linea)
        bloque_filas.append(idx + 1)

    if bloque:
        total_combos += procesar_bloque(bloque, bloque_filas, log, combos_validos, jugos_validos)

    resultado_text.delete(1.0, tk.END)
    if log:
        for linea in log:
            resultado_text.insert(tk.END, linea + "\n")
        with open("analisis_log.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(log))
    else:
        resultado_text.insert(tk.END, "No se encontraron combos con las líneas especificadas.\n")

    label_total.config(text=f"Combos contados: {total_combos}")
    return total_combos


def procesar_bloque(bloque, filas, log, combos_validos, jugos_validos):
    total_combos_bloque = 0
    jugos_y_refrescos = 0
    detalles = []

    for linea, fila in zip(bloque, filas):
        match = re.match(r"(\d+) (.+)", linea.strip())
        if match:
            cantidad = int(match.group(1))
            descripcion = match.group(2).lower().strip()

            if descripcion in combos_validos:
                total_combos_bloque += cantidad
                detalles.append((f"Fila {fila}", linea, "VÁLIDO"))
            elif descripcion in jugos_validos:
                jugos_y_refrescos += cantidad
                detalles.append((f"Fila {fila}", linea, "VÁLIDO"))

    combos_contados = min(total_combos_bloque, jugos_y_refrescos)

    for d in detalles:
        log.append(f"{d[0]}: {d[1]} --> {d[2]}")
    if combos_contados > 0:
        log.append(f"--> Combos contados en este bloque: {combos_contados}\n")

    return combos_contados


def seleccionar_archivo():
    filepath = filedialog.askopenfilename(title="Seleccionar archivo Excel", filetypes=[("Archivos Excel", "*.xlsx")])
    if filepath:
        label_archivo.config(text=f"Archivo seleccionado: {os.path.basename(filepath)}")
        global current_file
        current_file = filepath


def analizar():
    combos = set([l.strip().lower() for l in entry_combos.get("1.0", tk.END).splitlines() if l.strip()])
    jugos = set([l.strip().lower() for l in entry_jugos.get("1.0", tk.END).splitlines() if l.strip()])

    if not current_file:
        messagebox.showwarning("Advertencia", "Primero debe seleccionar un archivo.")
        return

    analizar_archivo(current_file, combos, jugos, resultado_text, label_total)


root = tk.Tk()
root.title("Analizador de Combos Universitarios")
root.geometry("600x700")

current_file = None

lbl1 = tk.Label(root, text="Ingrese descripciones exactas de COMBOS (sin cantidad inicial):")
lbl1.pack()
entry_combos = tk.Text(root, height=5, width=80)
entry_combos.pack(pady=5)

lbl2 = tk.Label(root, text="Ingrese descripciones exactas de JUGOS/REFRESCOS (sin cantidad inicial):")
lbl2.pack()
entry_jugos = tk.Text(root, height=5, width=80)
entry_jugos.pack(pady=5)

frame_botones = tk.Frame(root)
frame_botones.pack(pady=10)

btn_seleccionar = tk.Button(frame_botones, text="Seleccionar archivo", width=20, command=seleccionar_archivo)
btn_seleccionar.pack(side=tk.LEFT, padx=10)

btn_analizar = tk.Button(frame_botones, text="Analizar", width=20, command=analizar)
btn_analizar.pack(side=tk.LEFT, padx=10)

label_archivo = tk.Label(root, text="Archivo seleccionado: Ninguno", fg="blue")
label_archivo.pack(pady=5)

label_total = tk.Label(root, text="Combos contados: 0", font=("Arial", 10, "bold"))
label_total.pack(pady=5)

resultado_text = tk.Text(root, height=10, width=80)
resultado_text.pack(pady=10)

btn_salir = tk.Button(root, text="Salir", width=20, command=root.destroy)
btn_salir.pack(pady=5)

# Créditos abajo con estilo suave
creditos = tk.Label(root, text="Desarrollado por Christian Torres", font=("Arial", 8), fg="gray")
creditos.pack(side=tk.BOTTOM, pady=5)

# Sugerencia UX: Deshabilitar botón Analizar hasta que haya archivo y datos
btn_analizar.config(state="disabled")


def habilitar_analizar(*args):
    if current_file and (entry_combos.get("1.0", tk.END).strip() or entry_jugos.get("1.0", tk.END).strip()):
        btn_analizar.config(state="normal")
    else:
        btn_analizar.config(state="disabled")


entry_combos.bind("<KeyRelease>", habilitar_analizar)
entry_jugos.bind("<KeyRelease>", habilitar_analizar)

root.mainloop()