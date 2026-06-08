# -*- coding: utf-8 -*-
"""
Genera la presentacion (PPT) de apoyo para los 3 videos del Taller 3.
Ejecutar:  python generar_ppt.py
Edita los datos de la PORTADA (nombre, RUT, apellido/dominio) y vuelve a ejecutar.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.shapes import MSO_CONNECTOR

# -------- DATOS A PERSONALIZAR --------
NOMBRE   = "[ Tu Nombre y Apellido ]"
RUT      = "[ 12.345.678-9 ]"
APELLIDO = "perez"          # -> dominio perez.cl  (cambialo por tu apellido)
# --------------------------------------

DOMINIO = f"{APELLIDO}.cl"

# Paleta
NAVY   = RGBColor(0x1F, 0x3A, 0x5F)
BLUE   = RGBColor(0x2E, 0x86, 0xC1)
GREEN  = RGBColor(0x27, 0xAE, 0x60)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
LIGHT  = RGBColor(0xEC, 0xF0, 0xF4)
GREY   = RGBColor(0x44, 0x44, 0x44)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width  = Inches(13.333)   # 16:9
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def slide():
    return prs.slides.add_slide(BLANK)


def box(s, l, t, w, h, fill=None, line=None, line_w=1.0):
    shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp


def text(shp, lines, size=18, color=GREY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font="Calibri"):
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(6); tf.margin_right = Pt(6)
    tf.margin_top = Pt(4); tf.margin_bottom = Pt(4)
    if isinstance(lines, str):
        lines = [lines]
    for i, item in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if isinstance(item, tuple):
            v = list(item) + [None] * (5 - len(item))
            txt = v[0]
            lvl = v[1] if v[1] is not None else 0
            c   = v[2] if v[2] is not None else color
            b   = v[3] if v[3] is not None else bold
            sz  = v[4] if v[4] is not None else size
        else:
            txt, lvl, c, b, sz = item, 0, color, bold, size
        p.level = lvl
        r = p.add_run(); r.text = txt
        r.font.size = Pt(sz); r.font.bold = b; r.font.color.rgb = c; r.font.name = font
    return tf


def textbox(s, l, t, w, h, lines, **kw):
    return text(box(s, l, t, w, h), lines, **kw)


def title_bar(s, title, accent=NAVY):
    box(s, 0, 0, SW, Inches(1.15), fill=accent)
    box(s, 0, Inches(1.15), SW, Inches(0.07), fill=BLUE)
    textbox(s, Inches(0.5), 0, Inches(12.3), Inches(1.15), title,
            size=30, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)


def footer(s, txt):
    textbox(s, Inches(0.5), Inches(7.0), Inches(12.3), Inches(0.4), txt,
            size=11, color=RGBColor(0x99, 0x99, 0x99))


def bullets(s, items, top=Inches(1.6), left=Inches(0.7), width=Inches(11.9),
            height=Inches(5.0), size=20):
    return textbox(s, left, top, width, height, items, size=size)


def divider(numero, titulo, subt):
    s = slide()
    box(s, 0, 0, SW, SH, fill=NAVY)
    box(s, Inches(0.8), Inches(2.7), Inches(2.0), Inches(2.0), fill=BLUE)
    textbox(s, Inches(0.8), Inches(2.7), Inches(2.0), Inches(2.0), numero,
            size=80, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, Inches(3.1), Inches(2.9), Inches(9.4), Inches(1.2), titulo,
            size=40, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, Inches(3.15), Inches(4.0), Inches(9.4), Inches(1.0), subt,
            size=22, color=RGBColor(0xBF, 0xD7, 0xEA))
    return s


def server_box(s, l, t, titulo, lineas, color):
    w, h = Inches(2.7), Inches(1.6)
    box(s, l, t, w, h, fill=LIGHT, line=color, line_w=2.5)
    box(s, l, t, w, Inches(0.5), fill=color)
    textbox(s, l, t, w, Inches(0.5), titulo, size=15, color=WHITE, bold=True,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, l, t + Inches(0.5), w, Inches(1.1), lineas, size=13, color=GREY)
    return (l + w / 2, t + h / 2)


def arrow(s, x1, y1, x2, y2, color=NAVY):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = color; c.line.width = Pt(2.5)
    return c


# ===================== SLIDE 1: PORTADA =====================
s = slide()
box(s, 0, 0, SW, SH, fill=NAVY)
box(s, 0, Inches(2.5), SW, Inches(2.4), fill=BLUE)
textbox(s, Inches(0.8), Inches(2.6), Inches(11.7), Inches(1.3),
        "Taller 3 — Sistemas Operativos", size=46, color=WHITE, bold=True,
        anchor=MSO_ANCHOR.MIDDLE)
textbox(s, Inches(0.8), Inches(3.8), Inches(11.7), Inches(1.0),
        "Integración Linux CentOS + Windows Server:\nServicio Web Apache-PHP con base de datos SQL Server",
        size=20, color=WHITE)
textbox(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.6),
        [(f"Estudiante:  {NOMBRE}     RUT:  {RUT}", 0, WHITE, True, 18),
         ("Profesor:  Carlos Manzano Munizaga", 0, RGBColor(0xBF, 0xD7, 0xEA), False, 16),
         ("Universidad Católica del Norte  —  Evaluación Final", 0, RGBColor(0xBF, 0xD7, 0xEA), False, 16)],
        size=18)
footer(s, "Recuerda reemplazar nombre, RUT y apellido/dominio en generar_ppt.py")

# ===================== SLIDE 2: TOPOLOGIA =====================
s = slide()
title_bar(s, "Topología de la red  (VirtualBox — Red Interna  192.168.1.0/24)")
c_cli = server_box(s, Inches(5.3), Inches(5.0), "PC Cliente (Windows)",
                   ["IP: 192.168.1.4/24", "Navegador web", "DNS → 192.168.1.2"], ORANGE)
c_web = server_box(s, Inches(0.9), Inches(2.0), "Servidor Web (CentOS 9)",
                   ["IP: 192.168.1.2/24", "Apache (httpd) + PHP", "DNS bind: www." + DOMINIO], GREEN)
c_db = server_box(s, Inches(9.7), Inches(2.0), "Servidor BD (Win Server)",
                  ["IP: 192.168.1.3/24", "SQL Server + SSMS", "BD: Prueba"], BLUE)
sw = box(s, Inches(5.9), Inches(2.5), Inches(1.5), Inches(0.7), fill=NAVY)
textbox(s, Inches(5.9), Inches(2.5), Inches(1.5), Inches(0.7), "Switch", size=13,
        color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
c_sw = (Inches(6.65), Inches(2.85))
arrow(s, c_web[0], c_web[1], c_sw[0], c_sw[1])
arrow(s, c_db[0], c_db[1], c_sw[0], c_sw[1])
arrow(s, c_cli[0], c_cli[1], c_sw[0], c_sw[1] + Inches(0.35))
textbox(s, Inches(3.4), Inches(5.6), Inches(2.0), Inches(0.4), "HTTP  :80", size=14, color=NAVY, bold=True)
textbox(s, Inches(7.5), Inches(5.6), Inches(2.4), Inches(0.4), "TDS/SQL  :1433", size=14, color=NAVY, bold=True)
footer(s, "Cada VM con 2 adaptadores: NAT (Internet para instalar) + Red Interna (LAN del laboratorio).")

# ===================== PARTE 1 =====================
divider("1", "Servidor Web CentOS", "Apache (httpd) + PHP + DNS  —  www." + DOMINIO)

s = slide(); title_bar(s, "Parte 1 — Objetivo")
bullets(s, [
    ("Instalar y configurar el servidor web Apache (httpd 2.x) en CentOS Stream 9.", 0),
    ("Configurar la interfaz de red con IP fija 192.168.1.2 / 255.255.255.0.", 0),
    (f"Publicar el dominio  www.{DOMINIO}  mediante el servicio DNS (bind).", 0),
    ("Evidenciar la conectividad de los servicios instalados.", 0),
])
footer(s, "Tras la teoría: cambio a la práctica (terminal del servidor), sin PPT.")

s = slide(); title_bar(s, "Parte 1 — Conceptos teóricos")
bullets(s, [
    ("Modelo Cliente–Servidor", 0, NAVY, True, 22),
    ("El cliente solicita un recurso; el servidor lo procesa y responde.", 1, GREY, False, 18),
    ("HTTP y Apache (httpd)", 0, NAVY, True, 22),
    ("Servidor web que entrega páginas por el puerto 80/TCP.", 1, GREY, False, 18),
    ("DNS (bind)", 0, NAVY, True, 22),
    (f"Traduce nombres (www.{DOMINIO}) a direcciones IP (192.168.1.2).", 1, GREY, False, 18),
    ("Servicios y systemctl", 0, NAVY, True, 22),
    ("Administran daemons del sistema: httpd, named, php-fpm.", 1, GREY, False, 18),
])

s = slide(); title_bar(s, "Parte 1 — Qué voy a demostrar")
bullets(s, [
    ("IP fija 192.168.1.2 configurada  (ip a).", 0),
    ("Servicios activos:  systemctl status httpd named php-fpm.", 0),
    (f"Resolución de nombres:  nslookup www.{DOMINIO}.", 0),
    (f"Acceso web a  http://www.{DOMINIO}  y ping entre las máquinas.", 0),
], size=21)

# ===================== PARTE 2 =====================
divider("2", "Windows Server + SQL Server", "Base de datos 'Prueba' y tabla 'Estudiantes'  —  puerto 1433")

s = slide(); title_bar(s, "Parte 2 — Objetivo")
bullets(s, [
    ("Instalar Windows Server y el motor Microsoft SQL Server (+ SSMS).", 0),
    ("Instalar un cliente Windows (XP/7/8/10) para las consultas al sitio web.", 0),
    ("Crear la base de datos «Prueba» y la tabla «Estudiantes» (campos varchar).", 0),
    ("Ingresar el listado de estudiantes del curso.", 0),
])

s = slide(); title_bar(s, "Parte 2 — Conceptos teóricos")
bullets(s, [
    ("Base de datos relacional", 0, NAVY, True, 22),
    ("Datos organizados en tablas (filas = registros, columnas = campos).", 1, GREY, False, 18),
    ("Microsoft SQL Server", 0, NAVY, True, 22),
    ("Motor de BD (SGBD); escucha por el puerto 1433/TCP.", 1, GREY, False, 18),
    ("Autenticación mixta (Windows + SQL)", 0, NAVY, True, 22),
    ("Permite el inicio de sesión del usuario «sa» usado por PHP.", 1, GREY, False, 18),
    ("Protocolo TCP/IP de SQL Server", 0, NAVY, True, 22),
    ("Debe habilitarse para aceptar conexiones de red remotas.", 1, GREY, False, 18),
])

s = slide(); title_bar(s, "Parte 2 — Estructura de la tabla «Estudiantes»")
campos = [("RUT_Est", "varchar"), ("Nom_Est", "varchar"), ("ApellidoP_Est", "varchar"),
          ("ApellidoM_Est", "varchar"), ("FechaNac_Est", "varchar"),
          ("Año_ingreso_Est", "varchar"), ("Nomcarrera_Est", "varchar")]
rows, cols = len(campos) + 1, 2
tbl = s.shapes.add_table(rows, cols, Inches(3.2), Inches(1.7), Inches(6.9), Inches(4.6)).table
tbl.columns[0].width = Inches(4.4); tbl.columns[1].width = Inches(2.5)
tbl.cell(0, 0).text = "Campo"; tbl.cell(0, 1).text = "Tipo"
for j in range(2):
    cell = tbl.cell(0, j); cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
    p = cell.text_frame.paragraphs[0]; p.runs[0].font.color.rgb = WHITE
    p.runs[0].font.bold = True; p.runs[0].font.size = Pt(18)
for i, (campo, tipo) in enumerate(campos, start=1):
    tbl.cell(i, 0).text = campo; tbl.cell(i, 1).text = tipo
    for j in range(2):
        r = tbl.cell(i, j).text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(16); r.font.color.rgb = GREY
footer(s, "Todos los campos son varchar (según el enunciado). Datos ingresados con INSERT o desde SSMS.")

s = slide(); title_bar(s, "Parte 2 — Qué voy a demostrar")
bullets(s, [
    ("Protocolo TCP/IP habilitado; SQL Server escuchando en el puerto 1433.", 0),
    ("Base de datos «Prueba» y tabla «Estudiantes» con datos  (SELECT * ...).", 0),
    ("Regla de firewall que permite el puerto 1433 entrante.", 0),
    ("IP fija del servidor (192.168.1.3) y del cliente (192.168.1.4).", 0),
], size=21)

# ===================== PARTE 3 =====================
divider("3", "listado.php + Trazabilidad", "Conexión PHP → SQL Server y seguimiento de procesos, hilos y puertos")

s = slide(); title_bar(s, "Parte 3 — Objetivo")
bullets(s, [
    ("Crear la página listado.php en el servidor web que se conecta a SQL Server", 0),
    ("y despliega el listado de estudiantes en el navegador del cliente.", 1),
    ("Identificar los procesos, hilos y puertos involucrados en una consulta:", 0),
    ("en Linux (ps, netstat/ss, top) y en Windows (Administrador de Tareas, PowerShell).", 1),
])

# Diagrama de flujo
s = slide(); title_bar(s, "Parte 3 — Flujo de una consulta")
b1 = server_box(s, Inches(0.7), Inches(3.0), "Cliente Windows",
                ["192.168.1.4", "Navegador web"], ORANGE)
b2 = server_box(s, Inches(5.3), Inches(3.0), "CentOS — Web",
                ["192.168.1.2", "Apache + php-fpm"], GREEN)
b3 = server_box(s, Inches(9.9), Inches(3.0), "Win Server — BD",
                ["192.168.1.3", "sqlservr.exe"], BLUE)
arrow(s, Inches(3.4), Inches(3.8), Inches(5.3), Inches(3.8))
arrow(s, Inches(8.0), Inches(3.8), Inches(9.9), Inches(3.8))
textbox(s, Inches(3.3), Inches(2.45), Inches(2.1), Inches(0.5), "HTTP  :80", size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
textbox(s, Inches(7.8), Inches(2.45), Inches(2.3), Inches(0.5), "TDS  :1433", size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
textbox(s, Inches(0.7), Inches(5.0), Inches(11.9), Inches(1.2),
        [("El cliente pide la página por el puerto 80. PHP (php-fpm) abre un socket al puerto 1433", 0, GREY, False, 17),
         ("de SQL Server, obtiene los datos y devuelve el HTML al cliente.", 0, GREY, False, 17)])

s = slide(); title_bar(s, "Parte 3 — Teoría: Proceso vs. Hilo")
bullets(s, [
    ("Proceso", 0, NAVY, True, 24),
    ("Instancia en ejecución de un programa, con su propio espacio de memoria.", 1, GREY, False, 19),
    ("Ejemplos: httpd, php-fpm (Linux) y sqlservr.exe (Windows).", 1, GREY, False, 19),
    ("Hilo (thread / LWP)", 0, NAVY, True, 24),
    ("Unidad de ejecución dentro de un proceso; comparte su memoria.", 1, GREY, False, 19),
    ("Es más liviano de crear que un proceso (relación con fork vs pthreads).", 1, GREY, False, 19),
    ("Concurrencia", 0, NAVY, True, 24),
    ("Apache/php-fpm y SQL Server usan múltiples hilos para atender peticiones a la vez.", 1, GREY, False, 19),
])

s = slide(); title_bar(s, "Parte 3 — Teoría: Sockets y Puertos")
bullets(s, [
    ("Socket = punto final de comunicación  (dirección IP + puerto).", 0, GREY, False, 20),
    ("Puerto 80/TCP", 0, NAVY, True, 22),
    ("Conexión de ENTRADA: el cliente se conecta al servidor web.", 1, GREY, False, 19),
    ("Puerto 1433/TCP", 0, NAVY, True, 22),
    ("Conexión de SALIDA: php-fpm se conecta al motor SQL Server.", 1, GREY, False, 19),
    ("En una consulta se establecen dos conexiones TCP que podemos observar en vivo.", 0, GREY, False, 19),
])

s = slide(); title_bar(s, "Parte 3 — Comandos de trazabilidad")
textbox(s, Inches(0.6), Inches(1.5), Inches(6.0), Inches(0.5), "En Linux (CentOS)", size=22, color=GREEN, bold=True)
textbox(s, Inches(0.6), Inches(2.1), Inches(6.1), Inches(4.5),
        [("# procesos e hilos", 0, GREY, False, 15),
         ("ps -ef | grep httpd", 0, NAVY, False, 16),
         ("ps -eLf | grep php-fpm   (col. LWP = hilos)", 0, NAVY, False, 16),
         ("top -H -p $(pgrep -d, php-fpm)", 0, NAVY, False, 16),
         ("", 0, GREY, False, 8),
         ("# puertos / sockets", 0, GREY, False, 15),
         ("ss -tnp | grep ':80'", 0, NAVY, False, 16),
         ("ss -tnp | grep ':1433'", 0, NAVY, False, 16)],
        font="Consolas")
textbox(s, Inches(6.9), Inches(1.5), Inches(6.0), Inches(0.5), "En Windows (SQL Server)", size=22, color=BLUE, bold=True)
textbox(s, Inches(6.9), Inches(2.1), Inches(6.2), Inches(4.5),
        [("# proceso e hilos del motor SQL", 0, GREY, False, 15),
         ("Get-Process sqlservr", 0, NAVY, False, 16),
         ("(Get-Process sqlservr).Threads.Count", 0, NAVY, False, 16),
         ("", 0, GREY, False, 8),
         ("# puerto 1433", 0, GREY, False, 15),
         ("Get-NetTCPConnection -LocalPort 1433", 0, NAVY, False, 16),
         ("netstat -ano | findstr 1433", 0, NAVY, False, 16),
         ("", 0, GREY, False, 8),
         ("+ Administrador de Tareas → Detalles", 0, GREY, False, 15)],
        font="Consolas")

s = slide(); title_bar(s, "Parte 3 — Conclusión")
bullets(s, [
    ("Flujo completo demostrado:  Cliente → Apache(:80) → php-fpm → SQL Server(:1433).", 0),
    ("Procesos identificados:  httpd y php-fpm (Linux);  sqlservr.exe (Windows).", 0),
    ("Hilos observados dentro de cada proceso (concurrencia).", 0),
    ("Puertos involucrados:  80 (web) y 1433 (base de datos).", 0),
    ("Integración Linux + Windows funcionando de extremo a extremo.", 0, GREEN, True, 20),
], size=20)

out = r"C:\Users\Administrator\Documents\SO\Taller3_Presentacion.pptx"
prs.save(out)
print("OK ->", out, "| slides:", len(prs.slides._sldIdLst))
