from tkinter import font
from struct import pack
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from scipy.integrate import odeint
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ─────────────────────────────────────────
#  LÓGICA DE LOS MODELOS
# ─────────────────────────────────────────

def resolver_enfriamiento(T0, T_amb, k, t_fin):
    t = np.linspace(0, t_fin, 300)
    sol = odeint(lambda T, t: -k * (T - T_amb), T0, t)
    analitica = T_amb + (T0 - T_amb) * np.exp(-k * t)
    return t, sol.flatten(), analitica

def resolver_crecimiento(P0, k, t_fin):
    t = np.linspace(0, t_fin, 300)
    sol = odeint(lambda P, t: k * P, P0, t)
    analitica = P0 * np.exp(k * t)
    return t, sol.flatten(), analitica

def resolver_mezclas(V, Q_in, C_in, Q_out, x0, t_fin):
    # dx/dt = Q_in*C_in - (Q_out/V)*x
    def modelo(x, t):
        return Q_in * C_in - (Q_out / V) * x
    t = np.linspace(0, t_fin, 300)
    sol = odeint(modelo, x0, t)
    return t, sol.flatten()

# ─────────────────────────────────────────
#  VENTANA DE GRÁFICA
# ─────────────────────────────────────────

def mostrar_grafica(t, y1, y2=None, titulo="", xlabel="Tiempo", ylabel="Valor", label1="Numérica", label2="Analítica"):
    win = tk.Toplevel()
    win.title(titulo)
    win.geometry("700x450")

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(t, y1, label=label1, linewidth=2)
    if y2 is not None:
        ax.plot(t, y2, '--', label=label2, linewidth=2)
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend()
    ax.grid(True)
    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# ─────────────────────────────────────────
#  PANELES DE CADA MÓDULO
# ─────────────────────────────────────────

def panel_enfriamiento(notebook, log_func):
    outer = ttk.Frame(notebook)
    inner = ttk.Frame(outer, padding=20)
    inner.place(relx=0.5, rely=0.5, anchor="center")

    campos = [
        ("Temperatura inicial T₀ (°C):", "90"),
        ("Temperatura ambiente T_amb (°C):", "20"),
        ("Constante k (ej: 0.05):", "0.05"),
        ("Tiempo total (min):", "60"),
    ]
    entries = []
    for i, (label, default) in enumerate(campos):
        ttk.Label(inner, text=label).grid(row=i, column=0, sticky="e", pady=8, padx=(0, 10))
        e = ttk.Entry(inner, width=18)
        e.insert(0, default)
        e.grid(row=i, column=1, ipadx=10, ipady=4)
        entries.append(e)

    resultado_var = tk.StringVar()
    ttk.Label(inner, textvariable=resultado_var, foreground="blue", font=("Arial", 11, "bold")).grid(row=5, column=0, columnspan=2, pady=10)

    def calcular():
        try:
            T0    = float(entries[0].get())
            T_amb = float(entries[1].get())
            k     = float(entries[2].get())
            t_fin = float(entries[3].get())
            
            log_func("──> Iniciando modelo: Enfriamiento de Newton")
            log_func(f"    Ecuación general: dT/dt = -k(T - T_amb)")
            log_func(f"    Solución analítica: T(t) = T_amb + (T₀ - T_amb) * e^(-k*t)")
            log_func(f"    Sustituyendo valores:")
            log_func(f"      T(t) = {T_amb} + ({T0} - {T_amb}) * e^(-{k}*t)")
            log_func(f"      T(t) = {T_amb} + {T0 - T_amb} * e^(-{k}*t)")
            
            exponente = -k * t_fin
            valor_exp = np.exp(exponente)
            log_func(f"    Evaluando en t={t_fin} min:")
            log_func(f"      T({t_fin}) = {T_amb} + {T0 - T_amb} * e^({exponente:.4f})")
            log_func(f"      T({t_fin}) = {T_amb} + {T0 - T_amb} * {valor_exp:.6f}")
            
            t, num, ana = resolver_enfriamiento(T0, T_amb, k, t_fin)
            T_final = T_amb + (T0 - T_amb) * valor_exp
            
            log_func(f"    [Resultado Analítico] T({t_fin}) = {T_final:.2f} °C\n")
            
            resultado_var.set(f"Temperatura a t={t_fin} min: {T_final:.2f} °C")
            mostrar_grafica(t, num, ana, "Enfriamiento de Newton", "Tiempo (min)", "Temperatura (°C)")
        except ValueError:
            messagebox.showerror("Error", "Ingresa valores numéricos válidos.")

    ttk.Button(inner, text="▶ Calcular y Graficar", command=calcular, padding=(20, 6)).grid(row=4, column=0, columnspan=2, pady=15)
    return outer


def panel_crecimiento(notebook, log_func):
    outer = ttk.Frame(notebook)
    inner = ttk.Frame(outer, padding=20)
    inner.place(relx=0.5, rely=0.5, anchor="center")

    campos = [
        ("Cantidad inicial P₀:", "1000"),
        ("Tasa k (+ crecimiento / - decaimiento):", "0.03"),
        ("Tiempo total:", "50"),
    ]
    entries = []
    for i, (label, default) in enumerate(campos):
        ttk.Label(inner, text=label).grid(row=i, column=0, sticky="e", pady=8, padx=(0, 10))
        e = ttk.Entry(inner, width=18)
        e.insert(0, default)
        e.grid(row=i, column=1, ipadx=10, ipady=4)
        entries.append(e)

    resultado_var = tk.StringVar()
    ttk.Label(inner, textvariable=resultado_var, foreground="blue", font=("Arial", 11, "bold")).grid(row=4, column=0, columnspan=2, pady=10)

    def calcular():
        try:
            P0    = float(entries[0].get())
            k     = float(entries[1].get())
            t_fin = float(entries[2].get())
            
            tipo = "Crecimiento" if k > 0 else "Decaimiento"
            log_func(f"──> Iniciando modelo: {tipo} Exponencial")
            log_func(f"    Ecuación general: dP/dt = k * P")
            log_func(f"    Solución analítica: P(t) = P₀ * e^(k*t)")
            log_func(f"    Sustituyendo valores:")
            log_func(f"      P(t) = {P0} * e^({k}*t)")
            
            exponente = k * t_fin
            valor_exp = np.exp(exponente)
            log_func(f"    Evaluando en t={t_fin}:")
            log_func(f"      P({t_fin}) = {P0} * e^({exponente:.4f})")
            log_func(f"      P({t_fin}) = {P0} * {valor_exp:.6f}")
            
            t, num, ana = resolver_crecimiento(P0, k, t_fin)
            P_final = P0 * valor_exp
            
            log_func(f"    [Resultado Analítico] P({t_fin}) = {P_final:.2f}\n")
            
            tipo_label = "crecimiento" if k > 0 else "decaimiento"
            resultado_var.set(f"Cantidad final ({tipo_label}) a t={t_fin}: {P_final:.2f}")
            mostrar_grafica(t, num, ana, "Crecimiento / Decaimiento Exponencial", "Tiempo", "Cantidad")
        except ValueError:
            messagebox.showerror("Error", "Ingresa valores numéricos válidos.")

    ttk.Button(inner, text="▶ Calcular y Graficar", command=calcular, padding=(20, 6)).grid(row=3, column=0, columnspan=2, pady=15)
    return outer


def panel_mezclas(notebook, log_func):
    outer = ttk.Frame(notebook)
    inner = ttk.Frame(outer, padding=20)
    inner.place(relx=0.5, rely=0.5, anchor="center")

    campos = [
        ("Volumen del tanque V (L):", "100"),
        ("Caudal entrada Q_in (L/min):", "2"),
        ("Concentración entrada C_in (kg/L):", "0.5"),
        ("Caudal salida Q_out (L/min):", "2"),
        ("Cantidad inicial de soluto x₀ (kg):", "10"),
        ("Tiempo total (min):", "80"),
    ]
    entries = []
    for i, (label, default) in enumerate(campos):
        ttk.Label(inner, text=label).grid(row=i, column=0, sticky="e", pady=8, padx=(0, 10))
        e = ttk.Entry(inner, width=18)
        e.insert(0, default)
        e.grid(row=i, column=1, ipadx=10, ipady=4)
        entries.append(e)

    resultado_var = tk.StringVar()
    ttk.Label(inner, textvariable=resultado_var, foreground="blue", font=("Arial", 11, "bold")).grid(row=7, column=0, columnspan=2, pady=10)

    def calcular():
        try:
            V     = float(entries[0].get())
            Q_in  = float(entries[1].get())
            C_in  = float(entries[2].get())
            Q_out = float(entries[3].get())
            x0    = float(entries[4].get())
            t_fin = float(entries[5].get())
            
            log_func("──> Iniciando modelo: Mezclas y Dilución")
            log_func(f"    Ecuación diferencial: dx/dt = (Q_in * C_in) - (Q_out / V) * x")
            tasa_in = Q_in * C_in
            razon_out = Q_out / V
            log_func(f"    Sustituyendo valores:")
            log_func(f"      dx/dt = ({Q_in} * {C_in}) - ({Q_out} / {V}) * x")
            log_func(f"      dx/dt = {tasa_in} - {razon_out:.4f} * x")
            
            if tasa_in != 0:
                C_eq = tasa_in / razon_out
                log_func(f"    Solución analítica: x(t) = {C_eq:.2f} + (x₀ - {C_eq:.2f}) * e^(-{razon_out:.4f}*t)")
                log_func(f"      x(t) = {C_eq:.2f} + ({x0} - {C_eq:.2f}) * e^(-{razon_out:.4f}*t)")
                log_func(f"      x(t) = {C_eq:.2f} + {x0 - C_eq:.2f} * e^(-{razon_out:.4f}*t)")
                
                exponente = -razon_out * t_fin
                valor_exp = np.exp(exponente)
                log_func(f"    Evaluando en t={t_fin} min:")
                log_func(f"      x({t_fin}) = {C_eq:.2f} + {x0 - C_eq:.2f} * e^({exponente:.4f})")
                log_func(f"      x({t_fin}) = {C_eq:.2f} + {x0 - C_eq:.2f} * {valor_exp:.6f}")
                soluto_final = C_eq + (x0 - C_eq) * valor_exp
            else:
                log_func(f"    (Tanque sin soluto entrante)")
                log_func(f"    Solución analítica: x(t) = {x0} * e^(-{razon_out:.4f}*t)")
                exponente = -razon_out * t_fin
                valor_exp = np.exp(exponente)
                log_func(f"    Evaluando en t={t_fin} min:")
                log_func(f"      x({t_fin}) = {x0} * {valor_exp:.6f}")
                soluto_final = x0 * valor_exp
            
            t, sol = resolver_mezclas(V, Q_in, C_in, Q_out, x0, t_fin)
            
            log_func(f"    [Resultado Analítico] x({t_fin}) = {soluto_final:.2f} kg")
            log_func(f"    [Resultado Numérico]  x({t_fin}) = {sol[-1]:.2f} kg\n")
            
            resultado_var.set(f"Soluto en tanque a t={t_fin} min: {sol[-1]:.2f} kg")
            mostrar_grafica(t, sol, titulo="Mezclas y Dilución", xlabel="Tiempo (min)", ylabel="Soluto (kg)", label1="Soluto en tanque")
        except ValueError:
            messagebox.showerror("Error", "Ingresa valores numéricos válidos.")

    ttk.Button(inner, text="▶ Calcular y Graficar", command=calcular, padding=(20, 6)).grid(row=6, column=0, columnspan=2, pady=15)
    return outer

# ─────────────────────────────────────────
#  VENTANA PRINCIPAL
# ─────────────────────────────────────────

def main():
    root = tk.Tk()
    root.configure(bg="#f08605")
    root.title("Programa para EDO's")
    root.geometry("520x620")
    root.resizable(True, True)

    # Logo de la Universidad e Icono
    img_orig = Image.open("logo.png")
    img = img_orig.resize((200, 100), Image.LANCZOS)
    logo = ImageTk.PhotoImage(img)
    ttk.Label(root, image=logo, background="#1e1e2e").pack(pady=5)
    root.logo = logo

    # Icono de la ventana — cuadrado y nítido
    icon_size = 64
    icon_img = img_orig.convert("RGBA").resize((icon_size, icon_size), Image.LANCZOS)
    icon_photo = ImageTk.PhotoImage(icon_img)
    root.iconphoto(True, icon_photo)
    root._icon = icon_photo  # evitar que el garbage collector lo elimine

    # ESTILOS DE VISTA - Dark Mode
    style = ttk.Style()
    style.theme_use('clam')

    style.configure('TFrame', background='#1e1e2e')
    style.configure('TLabel', background='#1e1e2e', foreground='white', font=('Arial', 10))
    style.configure('TButton', background='#4f46e5', foreground='white', font=('Arial', 10, 'bold'))
    style.map('TButton', background=[('active', '#817df8')])
    style.map('TButton', foreground=[('active', 'white')])
    style.configure('TNotebook', background='#1e1e2e')
    style.configure('TNotebook.Tab', background='#1e1e2e', foreground='white')
    style.map('TNotebook.Tab', background=[('selected', '#4f46e5')])
    style.map('TNotebook.Tab', foreground=[('selected', 'white')])
    style.map('TNotebook.Tab', font=[('selected', ('Arial', 10, 'bold'))])

    ttk.Label(root, text="Simulador de EDO de Primer Orden",
                font=("Helvetica", 16, "bold"),
                foreground="black",
                background="#f08605").pack(pady=5)

    ttk.Label(root, text="Universidad de La Guajira - Ingeniería de Sistemas",
                font=("Helvetica", 16, "bold"),
                foreground="black",
                background="#f08605").pack()


    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 10))

    # Área de Consola
    console_frame = tk.Frame(root, bg="#1e1e2e")
    console_frame.pack(fill=tk.X, expand=False, padx=15, pady=(0, 15))
    
    console_lbl = tk.Label(console_frame, text="Consola de Procedimientos", bg="#1e1e2e", fg="white", font=("Arial", 9, "bold"))
    console_lbl.pack(anchor="w", pady=(0, 5))
    
    console_text = scrolledtext.ScrolledText(console_frame, height=7, bg="#0d1117", fg="#39ff14", font=("Consolas", 9), state=tk.DISABLED)
    console_text.pack(fill=tk.X)
    
    def log_to_console(text):
        console_text.config(state=tk.NORMAL)
        console_text.insert(tk.END, text + "\n")
        console_text.see(tk.END)
        console_text.config(state=tk.DISABLED)

    notebook.add(panel_enfriamiento(notebook, log_to_console), text="🌡️ Enfriamiento Newton")
    notebook.add(panel_crecimiento(notebook, log_to_console),  text="📈 Crecimiento/Decaimiento")
    notebook.add(panel_mezclas(notebook, log_to_console),      text="🧪 Mezclas y Dilución")

    root.mainloop()

main()