import math
import tkinter as tk
from tkinter import *
from tkinter import colorchooser
from tkinter import ttk
from tkinter import messagebox

def show_warning(message):
    status_label.config(text=f"Предупреждение: {message}")
    root.after(3000, lambda: status_label.config(text=""))  

def hex_to_rgb(hexik):
    """Преобразует hex в rgb"""
    hexik = hexik.lstrip('#')
    return tuple(int(hexik[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_xyz(r, g, b):
    """Преобразует rgb в xyz """
    r_prime, g_prime, b_prime = r / 255.0, g / 255.0, b / 255.0

    # Гамма коррекция
    r_prime = (r_prime / 12.92) if r_prime <= 0.04045 else ((r_prime + 0.055) / 1.055) ** 2.4
    g_prime = (g_prime / 12.92) if g_prime <= 0.04045 else ((g_prime + 0.055) / 1.055) ** 2.4
    b_prime = (b_prime / 12.92) if b_prime <= 0.04045 else ((b_prime + 0.055) / 1.055) ** 2.4

    # Матричное преобразование
    x = r_prime * 0.4124 + g_prime * 0.3576 + b_prime * 0.1805
    y = r_prime * 0.2126 + g_prime * 0.7152 + b_prime * 0.0722
    z = r_prime * 0.0193 + g_prime * 0.1192 + b_prime * 0.9505

    return x * 100, y * 100, z * 100

def xyz_to_rgb(x, y, z):
    """Преобразует xyz в rgb"""
    x /= 100
    y /= 100
    z /= 100

    r = x * 3.2406 + y * -1.5372 + z * -0.4986
    g = x * -0.9689 + y * 1.8758 + z * 0.0415
    b = x * 0.0557 + y * -0.2040 + z * 1.0570

    # Обратная гамма-коррекция
    r = 12.92 * r if r <= 0.0031308 else 1.055 * (r ** (1/2.4)) - 0.055
    g = 12.92 * g if g <= 0.0031308 else 1.055 * (g ** (1/2.4)) - 0.055
    b = 12.92 * b if b <= 0.0031308 else 1.055 * (b ** (1/2.4)) - 0.055

    # Автоматическая коррекция 
    r = min(max(0, r), 1)
    g = min(max(0, g), 1)
    b = min(max(0, b), 1)
    
    return int(r * 255), int(g * 255), int(b * 255)

def xyz_to_lab(x, y, z):
    """Преобразует XYZ в LAB"""
    
    x_n = x / 95.047
    y_n = y / 100.000
    z_n = z / 108.883

    def f(t):
        return t ** (1/3) if t > 0.008856 else (7.787 * t + 16 / 116)

    l = 116 * f(y_n) - 16
    a = 500 * (f(x_n) - f(y_n))
    b_val = 200 * (f(y_n) - f(z_n))

    return l, a, b_val

def lab_to_xyz(l, a, b_val):
    """Преобразует lab в xyz"""
    y_n = (l + 16) / 116
    x_n = a / 500 + y_n
    z_n = y_n - b_val / 200

    def f_inv(t):
        return t ** 3 if t > 0.206893 else (t - 16/116) / 7.787

    x = 95.047 * f_inv(x_n)
    y = 100.000 * f_inv(y_n)
    z = 108.883 * f_inv(z_n)

    return x, y, z

def rgb_to_lab(r, g, b):
    """Преобразует RGB в LAB через промежуточное XYZ"""
    xyz = rgb_to_xyz(r, g, b)
    return xyz_to_lab(*xyz)

def lab_to_rgb(l, a, b_val):
    """Преобразует LAB в RGB через промежуточное XYZ"""
    xyz = lab_to_xyz(l, a, b_val)
    return xyz_to_rgb(*xyz)

def rgb_to_hsv(r, g, b):
    """Преобразует RGB в HSV"""
    r_prime, g_prime, b_prime = r / 255.0, g / 255.0, b / 255.0

    c_max = max(r_prime, g_prime, b_prime)
    c_min = min(r_prime, g_prime, b_prime)
    delta = c_max - c_min

    #Вычисление тона (hue)
    h = 0
    if delta == 0:
        h = 0
    elif c_max == r_prime:
        h = 60 * (((g_prime - b_prime) / delta) % 6)
    elif c_max == g_prime:
        h = 60 * (((b_prime - r_prime) / delta) + 2)
    elif c_max == b_prime:
        h = 60 * (((r_prime - g_prime) / delta) + 4)

    # Вычисление насыщенности и значения
    s = 0 if c_max == 0 else (delta / c_max)
    v = c_max

    return int(h), int(s * 100), int(v * 100)

def hsv_to_rgb(h, s, v):
    """Преобразует hsv в rgb"""
    s /= 100
    v /= 100

    # Вычисление промежуточных значений
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c

     # Определение сектора цветового круга
    if 0 <= h < 60:
        r_prime, g_prime, b_prime = c, x, 0
    elif 60 <= h < 120:
        r_prime, g_prime, b_prime = x, c, 0
    elif 120 <= h < 180:
        r_prime, g_prime, b_prime = 0, c, x
    elif 180 <= h < 240:
        r_prime, g_prime, b_prime = 0, x, c
    elif 240 <= h < 300:
        r_prime, g_prime, b_prime = x, 0, c
    else:
        r_prime, g_prime, b_prime = c, 0, x

     # Преобразование в RGB с учетом яркости
    r = (r_prime + m) * 255
    g = (g_prime + m) * 255
    b = (b_prime + m) * 255

    return int(r), int(g), int(b)

def choose_color():
    """Обработчик выбора цвета из диалогового окна"""
    color_code = colorchooser.askcolor(title="Choose color")[1]
    if color_code:
        r, g, b = hex_to_rgb(color_code)

        xyz = rgb_to_xyz(r, g, b)
        lab = rgb_to_lab(r, g, b)
        hsv = rgb_to_hsv(r, g, b)

        # Установка значений в интерфейсе
        XYZ_values[0].set(xyz[0])
        XYZ_values[1].set(xyz[1])
        XYZ_values[2].set(xyz[2])
        LAB_values[0].set(lab[0])
        LAB_values[1].set(lab[1] + 128)  
        LAB_values[2].set(lab[2] + 128)
        HSV_values[0].set(hsv[0])
        HSV_values[1].set(hsv[1])
        HSV_values[2].set(hsv[2])

        update_colors()
        update_color_rectangles()

def update_color_rectangles():
    """Обновляет цветные квадраты для всех моделей"""
    xyz_color = xyz_to_rgb(XYZ_values[0].get(), XYZ_values[1].get(), XYZ_values[2].get())
    lab_color = lab_to_rgb(LAB_values[0].get(), LAB_values[1].get() - 128, LAB_values[2].get() - 128)
    hsv_color = hsv_to_rgb(HSV_values[0].get(), HSV_values[1].get(), HSV_values[2].get())

    xyz_canvas.config(bg=f'#{int(xyz_color[0]):02x}{int(xyz_color[1]):02x}{int(xyz_color[2]):02x}')
    lab_canvas.config(bg=f'#{int(lab_color[0]):02x}{int(lab_color[1]):02x}{int(lab_color[2]):02x}')
    hsv_canvas.config(bg=f'#{int(hsv_color[0]):02x}{int(hsv_color[1]):02x}{int(hsv_color[2]):02x}')

def update_colors():
    """Обновляет текстовые поля ввода"""
    XYZ_entry.delete(0, tk.END)
    XYZ_entry.insert(0, f'{round(XYZ_values[0].get(), 1)}, {round(XYZ_values[1].get(), 1)}, {round(XYZ_values[2].get(), 1)}')

    LAB_entry.delete(0, tk.END)
    LAB_entry.insert(0, f'{round(LAB_values[0].get(), 1)}, {round(LAB_values[1].get() - 128, 1)}, {round(LAB_values[2].get() - 128, 1)}')

    HSV_entry.delete(0, tk.END)
    HSV_entry.insert(0, f'{round(HSV_values[0].get(), 1)}, {round(HSV_values[1].get(), 1)}, {round(HSV_values[2].get(), 1)}')

def update_from_xyz(*args):
    """Обработчик изменений в модели XYZ"""
    x = XYZ_values[0].get()
    y = XYZ_values[1].get()
    z = XYZ_values[2].get()

    r, g, b = xyz_to_rgb(x, y, z)
    lab = rgb_to_lab(r, g, b)
    hsv = rgb_to_hsv(r, g, b)

    LAB_values[0].set(lab[0])
    LAB_values[1].set(lab[1] + 128)
    LAB_values[2].set(lab[2] + 128)
    HSV_values[0].set(hsv[0])
    HSV_values[1].set(hsv[1])
    HSV_values[2].set(hsv[2])

    update_colors()
    update_color_rectangles()

def update_from_lab(*args):
    """Обработчик изменений в модели LAB"""
    l = LAB_values[0].get()
    a = LAB_values[1].get() - 128
    b_val = LAB_values[2].get() - 128

    r, g, b = lab_to_rgb(l, a, b_val)
    xyz = rgb_to_xyz(r, g, b)
    hsv = rgb_to_hsv(r, g, b)

    XYZ_values[0].set(xyz[0])
    XYZ_values[1].set(xyz[1])
    XYZ_values[2].set(xyz[2])
    HSV_values[0].set(hsv[0])
    HSV_values[1].set(hsv[1])
    HSV_values[2].set(hsv[2])

    update_colors()
    update_color_rectangles()

def update_from_hsv(*args):
    """Обработчик изменений в модели HSV"""
    h = HSV_values[0].get()
    s = HSV_values[1].get()
    v = HSV_values[2].get()

    r, g, b = hsv_to_rgb(h, s, v)
    xyz = rgb_to_xyz(r, g, b)
    lab = rgb_to_lab(r, g, b)

    XYZ_values[0].set(xyz[0])
    XYZ_values[1].set(xyz[1])
    XYZ_values[2].set(xyz[2])
    LAB_values[0].set(lab[0])
    LAB_values[1].set(lab[1] + 128)
    LAB_values[2].set(lab[2] + 128)

    update_colors()
    update_color_rectangles()

def clamp(value, min_value, max_value):
    """Ограничивает значение в заданном диапазоне с предупреждением"""
    clamped = max(min_value, min(value, max_value))
    if abs(clamped - value) > 0.1:
        show_warning(f"Значение {value:.1f} скорректировано до {clamped:.1f}")
    return clamped

def update_xyz_from_entry(event):
    """Обработчик ручного ввода для XYZ"""
    try:
        x, y, z = map(float, XYZ_entry.get().replace(' ', '').split(','))
        x, y, z = clamp(x, 0, 100), clamp(y, 0, 100), clamp(z, 0, 100)

        XYZ_values[0].set(x)
        XYZ_values[1].set(y)
        XYZ_values[2].set(z)

        update_from_xyz()
    except ValueError:
        show_warning("Неправильный формат ввода для XYZ")

def update_lab_from_entry(event):
    """Обработчик ручного ввода для LAB"""
    try:
        l, a, b_val = map(float, LAB_entry.get().replace(' ', '').split(','))
        l, a, b_val = clamp(l, 0, 100), clamp(a, -128, 127), clamp(b_val, -128, 127)

        LAB_values[0].set(l)
        LAB_values[1].set(a + 128)
        LAB_values[2].set(b_val + 128)

        update_from_lab()
    except ValueError:
        show_warning("Неправильный формат ввода для LAB")

def update_hsv_from_entry(event):
    """Обработчик ручного ввода для HSV"""
    try:
        h, s, v = map(float, HSV_entry.get().replace(' ', '').split(','))
        h, s, v = clamp(h, 0, 359), clamp(s, 0, 100), clamp(v, 0, 100)

        HSV_values[0].set(h)
        HSV_values[1].set(s)
        HSV_values[2].set(v)

        update_from_hsv()
    except ValueError:
        show_warning("Неправильный формат ввода для HSV")

# Главное окно
root = tk.Tk()
root.title("Color Models - HSV ↔ XYZ ↔ LAB")

# Переменные для хранения значений
XYZ_values = [DoubleVar(value=95.047), DoubleVar(value=100), DoubleVar(value=108.883)]
LAB_values = [DoubleVar(value=100), DoubleVar(value=128), DoubleVar(value=128)]  # a=0, b=0 with offset
HSV_values = [DoubleVar(value=0), DoubleVar(value=0), DoubleVar(value=100)]

# Создание фреймов для каждой модели
XYZ_frame = tk.Frame(root)
LAB_frame = tk.Frame(root)
HSV_frame = tk.Frame(root)

# Настройка интерфейса
root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(0, weight=0)
root.grid_rowconfigure(1, weight=1)
root.grid_rowconfigure(2, weight=1)
root.grid_rowconfigure(3, weight=1)
root.grid_rowconfigure(4, weight=0)  

XYZ_frame.grid(row=1, column=0, sticky='ew', padx=10, pady=5)
LAB_frame.grid(row=2, column=0, sticky='ew', padx=10, pady=5)
HSV_frame.grid(row=3, column=0, sticky='ew', padx=10, pady=5)

# Кнопка выбора цвета
color_button = tk.Button(root, text="Choose Color", command=choose_color)
color_button.grid(row=0, column=0, columnspan=2, pady=10)

# Цветные квадраты
xyz_canvas = tk.Canvas(root, width=100, height=100, bg='white', relief='solid', bd=1)
lab_canvas = tk.Canvas(root, width=100, height=100, bg='white', relief='solid', bd=1)
hsv_canvas = tk.Canvas(root, width=100, height=100, bg='white', relief='solid', bd=1)

xyz_canvas.grid(row=1, column=1, padx=10, pady=5)
lab_canvas.grid(row=2, column=1, padx=10, pady=5)
hsv_canvas.grid(row=3, column=1, padx=10, pady=5)

# Метка для отображения предупреждений
status_label = tk.Label(root, text="", fg="red", font=("Arial", 8))
status_label.grid(row=4, column=0, columnspan=2, pady=5)

# Создание элементов управления для XYZ
tk.Label(XYZ_frame, text="XYZ:").grid(row=0, column=0, sticky='w')
XYZ_entry = tk.Entry(XYZ_frame, width=30)
XYZ_entry.insert(0, "0.0, 0.0, 0.0")
XYZ_entry.grid(row=1, column=0, padx=5, pady=2)
XYZ_entry.bind("<Return>", update_xyz_from_entry)

xyz_scales = []
for i in range(3):
    scale = ttk.Scale(XYZ_frame, from_=0, to=100, variable=XYZ_values[i], 
                     command=update_from_xyz, orient='horizontal')
    scale.grid(row=i, column=1, padx=10, pady=2, sticky='ew')
    xyz_scales.append(scale)

# Создание элементов управления для LAB
tk.Label(LAB_frame, text="LAB:").grid(row=0, column=0, sticky='w')
LAB_entry = tk.Entry(LAB_frame, width=30)
LAB_entry.insert(0, "100.0, 0.0, 0.0")
LAB_entry.grid(row=1, column=0, padx=5, pady=2)
LAB_entry.bind("<Return>", update_lab_from_entry)

lab_scales = []
ranges = [100, 255, 255]  
for i in range(3):
    scale = ttk.Scale(LAB_frame, from_=0, to=ranges[i], variable=LAB_values[i],
                     command=update_from_lab, orient='horizontal')
    scale.grid(row=i, column=1, padx=10, pady=2, sticky='ew')
    lab_scales.append(scale)

# Создание элементов управления для HSV
tk.Label(HSV_frame, text="HSV:").grid(row=0, column=0, sticky='w')
HSV_entry = tk.Entry(HSV_frame, width=30)
HSV_entry.insert(0, "0.0, 0.0, 100.0")
HSV_entry.grid(row=1, column=0, padx=5, pady=2)
HSV_entry.bind("<Return>", update_hsv_from_entry)

hsv_scales = []
ranges_hsv = [359, 100, 100]  
for i in range(3):
    scale = ttk.Scale(HSV_frame, from_=0, to=ranges_hsv[i], variable=HSV_values[i],
                     command=update_from_hsv, orient='horizontal')
    scale.grid(row=i, column=1, padx=10, pady=2, sticky='ew')
    hsv_scales.append(scale)

update_colors()
update_color_rectangles()

root.mainloop()