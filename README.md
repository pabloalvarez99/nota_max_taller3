# nota_max_taller3 🎯

Material **completo** para obtener la nota máxima en el **Taller 3 (Evaluación Final)** de
**Sistemas Operativos — UCN**: integración Linux CentOS + Windows Server para un servicio
**Web Apache‑PHP** que consulta una base de datos **Microsoft SQL Server**.

> Este repositorio es **privado** y autocontenido: clónalo en el PC donde harás el taller y tendrás
> la guía, la presentación, los archivos PHP listos y el material de estudio para la prueba teórica.

## 📦 Contenido del repositorio

| Archivo | Descripción |
|---|---|
| **`Tutorial_Taller3.md`** | ⭐ Guía paso a paso (instalación, red, Apache, DNS, SQL Server, `listado.php`, trazabilidad) + troubleshooting + guion de video. Optimizada para **CentOS Stream 9**. |
| **`Taller3_Presentacion.pptx`** | Presentación (18 diapositivas) para guiar los 3 videos de YouTube. |
| **`generar_ppt.py`** | Script Python que regenera la PPT (edita tus datos arriba del archivo y ejecútalo). |
| **`listado.php`** | Entrega de la Parte 3: página web que muestra el listado de estudiantes desde SQL Server. |
| **`test_conexion.php`** | Página de diagnóstico de la conexión PHP → SQL Server. |
| **`Estudio_Prueba_Teorica.md`** | Guía de estudio para la **prueba teórica (30 pts)**: procesos, hilos, scheduling, memoria, etc. |
| `Taller 1.pdf`, `Taller 2.pdf`, `Taller3.pdf` | Enunciados originales (referencia). |

## 🗺️ Arquitectura

```
Cliente Windows (192.168.1.4)  --HTTP:80-->  CentOS Apache+PHP+DNS (192.168.1.2)  --TDS:1433-->  Windows Server + SQL Server (192.168.1.3)
     navegador                         proceso httpd + php-fpm (hilos)                      proceso sqlservr.exe (hilos)
```
Red: VirtualBox **Red Interna** `192.168.1.0/24`. Dominio: `www.<apellido>.cl`.

## 🚀 Por dónde empezar (en el otro PC)

1. **Clona** el repositorio.
2. Abre **`Tutorial_Taller3.md`** y reemplaza el apellido de ejemplo `perez` por el tuyo
   (y la contraseña `sa` de ejemplo en los `.php`).
3. Sigue el orden: **Parte 1 (CentOS)** → **Parte 2 (Windows + SQL)** → **Parte 3 (PHP + trazabilidad)**.
4. Para la PPT: edita `NOMBRE`, `RUT`, `APELLIDO` en `generar_ppt.py` y ejecuta
   `python generar_ppt.py` (requiere `pip install python-pptx`). O edita la portada directamente en PowerPoint.
5. Estudia **`Estudio_Prueba_Teorica.md`** para los otros 30 pts.

## ⚠️ Los 4 errores que hacen perder la nota (¡no los olvides!)

1. **TCP/IP de SQL Server deshabilitado** → actívalo en *SQL Server Configuration Manager* (puerto 1433).
2. **SELinux** bloquea la conexión de PHP → `setsebool -P httpd_can_network_connect_db 1`.
3. **Driver de SQL para PHP** → usa el oficial de Microsoft (`sqlsrv`) con `TrustServerCertificate=true`.
4. **DNS del cliente** debe apuntar a `192.168.1.2` para resolver `www.<apellido>.cl`.

## ✅ Checklist de entrega

- [ ] Parte 1 (10 pts): CentOS + red + Apache con dominio + pruebas de conectividad.
- [ ] Parte 2 (10 pts): Windows Server + SQL Server + cliente + BD `Prueba`/`Estudiantes`.
- [ ] Parte 3 (10 pts): `listado.php` funcionando + trazabilidad de procesos/hilos/puertos.
- [ ] 3 videos en YouTube (lista de reproducción, ≤ 20 min c/u), guiados por PPT, rostro al inicio.
- [ ] Link subido a **UCNVirtual**. OVA / archivos respaldados.

---
*Asignatura: Sistemas Operativos · Prof. Carlos Manzano Munizaga · Universidad Católica del Norte.*
