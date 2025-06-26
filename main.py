import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re
import os


def es_fila_fecha(linea):
    return bool(re.match(r"\d{2}-\d{2}-\d{4}", str(linea).strip()))


def analizar_archivo(filepath):
    df = pd.read_excel(filepath, header=None)
    total_combos = 0

    bloque = []
    for _, row in df.iterrows():
        linea = str(row[0]).strip()

        if es_fila_fecha(linea):
            if bloque:
                total_combos += procesar_bloque(bloque)
            bloque = []

        bloque.append(linea)

    if bloque:
        total_combos += procesar_bloque(bloque)

    return total_combos


def procesar_bloque(bloque):
    # Contamos los combos
    total_combos_bloque = 0
    jugos_y_refrescos = 0

    for linea in bloque:
        if "combo universitario" in linea.lower():
            match = re.match(r"(\d+) ", linea)
            if match:
                cantidad = int(match.group(1))
                total_combos_bloque += cantidad
        elif "jugo" in linea.lower() or "refrescante" in linea.lower():
            match = re.match(r"(\d+) ", linea)
            if match:
                jugos_y_refrescos += int(match.group(1))

    # Consideramos solo los combos que tienen su jugo o refresco asociado
    return min(total_combos_bloque, jugos_y_refrescos)


def buscar_y_analizar():
    archivos = [f for f in os.listdir() if f.lower().startswith("comandas_") and f.lower().endswith(".xlsx")]
    if archivos:
        filepath = archivos[0]
        total = analizar_archivo(filepath)
        messagebox.showinfo("Resultado", f"Total de COMBO UNIVERSITARIO con JUGO o REFRESCANTE en {filepath}: {total}")
    else:
        messagebox.showinfo("Archivo no encontrado", "No se encontró un archivo que empiece con 'Comandas'. Selecciónelo manualmente.")
        seleccionar_archivo()


def seleccionar_archivo():
    filepath = filedialog.askopenfilename(
        title="Seleccionar archivo Excel",
        filetypes=[("Archivos Excel", "*.xlsx")]
    )
    if not filepath:
        return

    total = analizar_archivo(filepath)
    messagebox.showinfo("Resultado", f"Total de COMBO UNIVERSITARIO con JUGO o REFRESCANTE: {total}")


root = tk.Tk()
root.title("Analizador de Combos Universitarios")
root.geometry("400x200")

frame = tk.Frame(root)
frame.pack(pady=20)

btn_analizar = tk.Button(frame, text="Analizar archivo (auto o manual)", command=buscar_y_analizar)
btn_analizar.pack(pady=5)

btn_salir = tk.Button(frame, text="Salir", command=root.destroy)
btn_salir.pack(pady=5)

root.mainloop()
