import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re


def es_fila_fecha(linea):
    """Determina si la fila es el inicio de una venta por si contiene fecha."""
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
    tiene_jugo = any("jugo" in linea.lower() for linea in bloque)
    if not tiene_jugo:
        return 0

    total = 0
    for linea in bloque:
        if "combo universitario" in linea.lower():
            match = re.match(r"(\d+) ", linea)
            if match:
                cantidad = int(match.group(1))
                total += cantidad
    return total


def seleccionar_archivo():
    filepath = filedialog.askopenfilename(
        title="Seleccionar archivo Excel",
        filetypes=[("Archivos Excel", "*.xlsx")]
    )
    if not filepath:
        return

    total = analizar_archivo(filepath)
    messagebox.showinfo("Resultado", f"Total de COMBO UNIVERSITARIO con JUGO: {total}")


# GUI
root = tk.Tk()
root.title("Analizador de Combos Universitarios")
root.geometry("350x200")

frame = tk.Frame(root)
frame.pack(pady=20)

btn_analizar = tk.Button(frame, text="Seleccionar archivo y analizar", command=seleccionar_archivo)
btn_analizar.pack(pady=5)

btn_salir = tk.Button(frame, text="Salir", command=root.destroy)
btn_salir.pack(pady=5)

root.mainloop()
