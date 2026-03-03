import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import random

# estructuras de datos

# cola de pedidos 
cola = deque()

# pila del camion 
camion = []

# array fijo de pasillos del almacen
pasillos = ["Electronica", "Ropa", "Comida", "Libros", "Juguetes", "Hogar"]
almacen = [[] for _ in range(len(pasillos))]

contador = 1  # id del siguiente pedido


# --- funciones de la cola ---

def agregar_pedido():
    global contador

    nombre = entrada_producto.get().strip()
    categoria = combo_categoria.get()

    if nombre == "":
        messagebox.showwarning("Error", "Escribe el nombre del producto.")
        return

    pedido = {"id": contador, "nombre": nombre, "categoria": categoria}
    cola.append(pedido)
    contador += 1

    entrada_producto.delete(0, tk.END)
    actualizar_lista_cola()
    escribir_log(f"Pedido #{pedido['id']} agregado: {nombre} [{categoria}]")


def procesar_pedido():
    if len(cola) == 0:
        messagebox.showinfo("Cola vacia", "No hay pedidos en la cola.")
        return

    pedido = cola.popleft()
    actualizar_lista_cola()
    escribir_log(f"Pedido #{pedido['id']} procesado y despachado.")


# funciones del camion 

def cargar_camion():
    if len(cola) == 0:
        messagebox.showinfo("Cola vacia", "Primero agrega pedidos a la cola.")
        return

    if len(camion) >= 10:
        messagebox.showwarning("Camion lleno", "El camion ya tiene 10 paquetes.")
        return

    pedido = cola.popleft()
    camion.append(pedido)

    actualizar_lista_cola()
    actualizar_lista_camion()
    escribir_log(f"Paquete #{pedido['id']} cargado al camion.")


def entregar_paquete():
    if len(camion) == 0:
        messagebox.showinfo("Camion vacio", "No hay paquetes en el camion.")
        return

    pedido = camion.pop()
    actualizar_lista_camion()
    escribir_log(f"Paquete #{pedido['id']} entregado (LIFO).")


def vaciar_camion():
    if len(camion) == 0:
        return

    total = len(camion)
    camion.clear()
    actualizar_lista_camion()
    escribir_log(f"Camion vaciado. Se eliminaron {total} paquetes.")


# funciones del almacen 

def guardar_producto():
    nombre = entrada_wh.get().strip()
    categoria = combo_wh.get()

    if nombre == "":
        messagebox.showwarning("Error", "Escribe el nombre del producto.")
        return

    indice = pasillos.index(categoria)
    almacen[indice].append(nombre)

    entrada_wh.delete(0, tk.END)
    actualizar_tabla_almacen()
    escribir_log(f"'{nombre}' guardado en pasillo {indice + 1} [{categoria}].")


def eliminar_producto():
    seleccion = tabla_almacen.selection()

    if not seleccion:
        messagebox.showwarning("Sin seleccion", "Haz clic en un pasillo de la tabla.")
        return

    valores = tabla_almacen.item(seleccion[0], "values")
    # el numero del pasillo esta en la primera columna, ej: "Pasillo 2"
    indice = int(valores[0].split()[1]) - 1

    if len(almacen[indice]) == 0:
        messagebox.showinfo("Vacio", "Ese pasillo no tiene productos.")
        return

    eliminado = almacen[indice].pop()
    actualizar_tabla_almacen()
    escribir_log(f"'{eliminado}' eliminado del pasillo {indice + 1}.")


# datos de prueba

def cargar_demo():
    global contador

    productos = ["Laptop", "Camiseta", "Arroz", "Novela", "Lego",
                 "Lampara", "Telefono", "Chaqueta", "Cafe", "Audifonos"]

    # agrega 5 pedidos aleatorios a la cola
    for _ in range(5):
        pedido = {
            "id": contador,
            "nombre": random.choice(productos),
            "categoria": random.choice(pasillos)
        }
        cola.append(pedido)
        contador += 1

    # agrega 2 productos a cada pasillo
    for i in range(len(pasillos)):
        almacen[i].append(random.choice(productos))
        almacen[i].append(random.choice(productos))

    actualizar_lista_cola()
    actualizar_lista_camion()
    actualizar_tabla_almacen()
    escribir_log("Datos de demo cargados.")


# actualizar vistas 

def actualizar_lista_cola():
    lista_cola.delete(0, tk.END)
    for p in cola:
        lista_cola.insert(tk.END, f"#{p['id']:03}  {p['nombre']}  ({p['categoria']})")


def actualizar_lista_camion():
    lista_camion.delete(0, tk.END)
    # mostramos al reves para que el tope de la pila quede arriba
    for p in reversed(camion):
        lista_camion.insert(tk.END, f"#{p['id']:03}  {p['nombre']}")
    label_camion.config(text=f"Camion ({len(camion)}/10)")


def actualizar_tabla_almacen():
    for fila in tabla_almacen.get_children():
        tabla_almacen.delete(fila)

    for i in range(len(pasillos)):
        productos_str = ", ".join(almacen[i]) if almacen[i] else "-"
        tabla_almacen.insert("", tk.END, values=(
            f"Pasillo {i + 1}",
            pasillos[i],
            len(almacen[i]),
            productos_str
        ))


def escribir_log(texto):
    log_box.config(state="normal")
    log_box.insert(tk.END, texto + "\n")
    log_box.see(tk.END)
    log_box.config(state="disabled")


# --------------------------------------------------------------
# INTERFAZ GRAFICA


ventana = tk.Tk()
ventana.title("Amazon Hub - Simulador de Logistica")
ventana.geometry("1100x700")
ventana.resizable(True, True)

#titulo y boton demo arriba 
tk.Label(ventana, text="Amazon Hub - Simulador de Logistica",
         font=("Arial", 13, "bold")).pack(pady=(10, 0))

tk.Button(ventana, text="Cargar datos de prueba",
          font=("Arial", 9), command=cargar_demo).pack(pady=(4, 6))

# contenedor de las 3 columnas 
contenedor = tk.Frame(ventana)
contenedor.pack(fill="both", expand=True, padx=8, pady=4)

contenedor.columnconfigure(0, weight=1)
contenedor.columnconfigure(1, weight=1)
contenedor.columnconfigure(2, weight=1)
contenedor.rowconfigure(0, weight=1)

# --------------------------------------------------------

# COLUMNA 1 - COLA DE PEDIDOS
frame_cola = tk.LabelFrame(contenedor, text="Cola de Pedidos ", font=("Arial", 10, "bold"))
frame_cola.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

tk.Label(frame_cola, text="Producto:", font=("Arial", 10)).pack(anchor="w", padx=8, pady=(8, 0))
entrada_producto = tk.Entry(frame_cola, font=("Arial", 10))
entrada_producto.pack(fill="x", padx=8, pady=3)

tk.Label(frame_cola, text="Categoria:", font=("Arial", 10)).pack(anchor="w", padx=8)
combo_categoria = ttk.Combobox(frame_cola, values=pasillos, state="readonly", font=("Arial", 10))
combo_categoria.current(0)
combo_categoria.pack(fill="x", padx=8, pady=3)

tk.Button(frame_cola, text="Agregar pedido", font=("Arial", 10),
          command=agregar_pedido).pack(fill="x", padx=8, pady=3)

tk.Button(frame_cola, text="Procesar siguiente", font=("Arial", 10),
          command=procesar_pedido).pack(fill="x", padx=8, pady=3)

tk.Label(frame_cola, text="Pedidos en espera:", font=("Arial", 9)).pack(anchor="w", padx=8, pady=(8, 0))
lista_cola = tk.Listbox(frame_cola, font=("Arial", 9), height=12)
lista_cola.pack(fill="both", expand=True, padx=8, pady=(2, 8))

# ------------------------------------------------------
# COLUMNA 2 - CAMION (PILA)
frame_camion = tk.LabelFrame(contenedor, text="Camion de Reparto ", font=("Arial", 10, "bold"))
frame_camion.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

label_camion = tk.Label(frame_camion, text="Camion (0/10)", font=("Arial", 10))
label_camion.pack(pady=(8, 4))

tk.Button(frame_camion, text="Cargar desde cola", font=("Arial", 10),
          command=cargar_camion).pack(fill="x", padx=8, pady=3)

tk.Button(frame_camion, text="Entregar paquete", font=("Arial", 10),
          command=entregar_paquete).pack(fill="x", padx=8, pady=3)

tk.Button(frame_camion, text="Vaciar camion", font=("Arial", 10),
          command=vaciar_camion).pack(fill="x", padx=8, pady=3)

tk.Label(frame_camion, text="Paquetes (arriba = siguiente):", font=("Arial", 9)).pack(anchor="w", padx=8, pady=(8, 0))
lista_camion = tk.Listbox(frame_camion, font=("Arial", 9), height=12)
lista_camion.pack(fill="both", expand=True, padx=8, pady=(2, 8))

# -----------------------------------------------
# COLUMNA 3 - ALMACEN (ARRAY)
frame_almacen = tk.LabelFrame(contenedor, text="Almacen por Pasillos ", font=("Arial", 10, "bold"))
frame_almacen.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

tk.Label(frame_almacen, text="Producto:", font=("Arial", 10)).pack(anchor="w", padx=8, pady=(8, 0))
entrada_wh = tk.Entry(frame_almacen, font=("Arial", 10))
entrada_wh.pack(fill="x", padx=8, pady=3)

tk.Label(frame_almacen, text="Pasillo:", font=("Arial", 10)).pack(anchor="w", padx=8)
combo_wh = ttk.Combobox(frame_almacen, values=pasillos, state="readonly", font=("Arial", 10))
combo_wh.current(0)
combo_wh.pack(fill="x", padx=8, pady=3)

tk.Button(frame_almacen, text="Guardar en almacen", font=("Arial", 10),
          command=guardar_producto).pack(fill="x", padx=8, pady=3)

tk.Button(frame_almacen, text="Eliminar ultimo del pasillo", font=("Arial", 10),
          command=eliminar_producto).pack(fill="x", padx=8, pady=3)

# tabla del almacen
columnas = ("Pasillo", "Categoria", "Stock", "Productos")
tabla_almacen = ttk.Treeview(frame_almacen, columns=columnas, show="headings", height=10)
tabla_almacen.heading("Pasillo",   text="Pasillo")
tabla_almacen.heading("Categoria", text="Categoria")
tabla_almacen.heading("Stock",     text="Stock")
tabla_almacen.heading("Productos", text="Productos")
tabla_almacen.column("Pasillo",   width=65,  anchor="center")
tabla_almacen.column("Categoria", width=80,  anchor="center")
tabla_almacen.column("Stock",     width=45,  anchor="center")
tabla_almacen.column("Productos", width=150, anchor="w")
tabla_almacen.pack(fill="both", expand=True, padx=8, pady=(4, 8))

# -------------------------------------------------------------
# REGISTRO DE ACTIVIDAD
frame_log = tk.LabelFrame(ventana, text="Registro de actividad", font=("Arial", 9, "bold"))
frame_log.pack(fill="x", padx=8, pady=(0, 8))

log_box = tk.Text(frame_log, height=4, font=("Courier", 9), state="disabled")
log_box.pack(fill="x", padx=6, pady=6)

# carga inicial del almacen 
actualizar_tabla_almacen()
escribir_log("Simulador iniciado.")

ventana.mainloop()