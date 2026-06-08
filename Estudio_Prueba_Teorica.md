# Guía de estudio — Prueba Teórica (30 pts)
### Sistemas Operativos — UCN · Complemento del Taller 3

> La nota de la Evaluación 3 = **Taller 3 (30 pts) + Prueba teórica (30 pts) = 60 pts**.
> Esta guía cubre lo que se pregunta en la prueba, basándose en **los 3 talleres** del curso y en la
> teoría clásica (Stallings / Tanenbaum). Estudia entendiendo, no memorizando: casi todo se puede
> deducir de los conceptos base.

## Mapa de temas (qué entra y de dónde viene)

| Tema | Apareció en |
|---|---|
| Particiones, arranque (LILO/GRUB), multiboot | Taller 1 |
| Llamadas al sistema (system calls), compilación del kernel | Taller 1 |
| **Procesos e hilos · fork vs pthreads** | Taller 1 y 3 |
| Servicios de red (SSH, FTP, HTTP, DHCP, DNS, SMTP) | Taller 2 |
| Usuarios, grupos y **permisos** (rwx, chmod, chown) | Taller 2 |
| Scripting en Bash | Taller 2 |
| Modelo cliente-servidor, **sockets, puertos, TCP** | Taller 3 |
| Planificación CPU, memoria, concurrencia, E/S | Teoría general |

---

## 1. Fundamentos de Sistema Operativo

- **Definición:** software que actúa como **intermediario entre el hardware y el usuario/aplicaciones**;
  administra los recursos (CPU, memoria, E/S, archivos) y ofrece una máquina extendida (abstracciones).
- **Doble visión:**
  - *Máquina extendida / virtual:* oculta la complejidad del hardware (API, llamadas al sistema).
  - *Administrador de recursos:* multiplexa CPU, memoria y dispositivos entre procesos.
- **Funciones principales:** gestión de procesos, de memoria, de archivos, de E/S, seguridad/protección,
  y comunicación/redes.
- **Modos de ejecución:** *modo usuario* (restringido) y *modo kernel/supervisor* (privilegiado). El paso
  de uno a otro ocurre por **llamadas al sistema** e **interrupciones**.
- **Kernel:** núcleo del S.O. que corre en modo privilegiado. Tipos: **monolítico** (Linux), **micro-kernel**
  (Minix), híbrido (Windows NT).

## 2. Llamada al sistema (System Call) — (Taller 1, Parte 2)

- Es la **interfaz** mediante la cual un programa de usuario solicita un servicio al kernel
  (ej.: `read`, `write`, `fork`, `open`). Provoca un cambio de **modo usuario → modo kernel** (trap).
- En el taller agregaste una system call propia al kernel de Linux: definir la función en C, **registrar su
  número** en la tabla de syscalls (`syscall_64.tbl`), agregarla al **Makefile**, **recompilar el kernel** y
  probarla con un programa de usuario; se verifica con `dmesg` (logs del kernel).
- **Por qué se recompila el kernel:** la tabla de llamadas y el código nuevo se enlazan dentro de la imagen
  del kernel; sin recompilar, el sistema no “conoce” la nueva syscall.

## 3. Procesos

- **Proceso = programa en ejecución**: incluye el código, los datos, la pila, el contador de programa y los
  recursos asignados. Es la unidad de **asignación de recursos**.
- **PCB (Bloque de Control de Proceso):** estructura del kernel con el estado del proceso: PID, estado,
  contador de programa, registros, info de memoria, archivos abiertos, prioridad, etc.
- **Estados de un proceso** y transiciones:
  ```
  Nuevo → Listo → Ejecución → Terminado
                ↑        ↓
              (E/S, evento) Bloqueado
  ```
  - *Listo → Ejecución:* el planificador lo despacha (dispatch).
  - *Ejecución → Listo:* expira su quantum (expropiación).
  - *Ejecución → Bloqueado:* pide E/S o espera un evento.
  - *Bloqueado → Listo:* se completa la E/S.
- **`fork()`:** crea un **proceso hijo** que es **copia** del padre (mismo código y datos, distinto PID).
  Devuelve `0` al hijo y el `PID` del hijo al padre. Hoy usa **copy-on-write** (no copia la memoria hasta
  que se modifica).
- **Procesos zombie/huérfano:** *zombie* = terminó pero el padre no leyó su estado (`wait`); *huérfano* = su
  padre terminó antes (lo adopta `init`/`systemd`).

## 4. Hilos (Threads) — y **fork vs pthreads** (Taller 1, Parte 3) ⭐

- **Hilo = unidad de ejecución dentro de un proceso.** Comparte con los demás hilos del proceso el **espacio
  de direcciones, el código, los datos y los archivos abiertos**; tiene **propio**: contador de programa,
  registros y **pila**.
- **Proceso vs Hilo:**

  | | Proceso (fork) | Hilo (pthread) |
  |---|---|---|
  | Memoria | Espacio propio (se duplica) | Compartida con el proceso |
  | Costo de creación | **Alto** | **Bajo** |
  | Comunicación | IPC (pipes, sockets, memoria compartida) | Variables compartidas (directo) |
  | Aislamiento/seguridad | Mayor | Menor (un fallo afecta a todos) |

- **Respuesta a la pregunta del taller:** *“¿Quién obtuvo el tiempo medio más bajo en la creación, fork o
  pthread? ¿Por qué?”*
  → **pthreads (hilos)**. Porque crear un hilo **no duplica** el espacio de direcciones ni las tablas de
  páginas ni los descriptores: solo crea una pila y un contexto nuevos dentro del mismo proceso. `fork()`,
  aunque use copy-on-write, igual debe crear un **nuevo PCB, tablas de páginas y estructuras del proceso**,
  lo que es **más costoso**. Por eso el hilo es “liviano” (*lightweight*).

- **Respuesta a:** *“¿Cuántos procesos hijos se generan al crear 500 procesos con fork?”*
  → **Depende de cómo esté hecho el bucle:**
  - Si en cada iteración **el hijo NO sale del bucle**, cada hijo también hace `fork()` → explosión:
    `2^500 − 1` procesos (incorrecto, satura el sistema).
  - Si está **bien implementado** para medir (el padre hace `fork` y **el hijo hace `exit()`** de inmediato,
    o se usa `if(pid==0){...; exit;}`), se generan **exactamente 500** procesos hijos.

## 5. Planificación de CPU (Scheduling)

- **Objetivo:** decidir a qué proceso *listo* se le asigna la CPU. Busca maximizar uso de CPU y throughput,
  y minimizar tiempo de espera y de respuesta.
- **Criterios:** *uso de CPU*, *productividad (throughput)*, *tiempo de retorno (turnaround)*, *tiempo de
  espera (waiting)*, *tiempo de respuesta (response)*.
- **Expropiativo (preemptive)** vs **no expropiativo**: si se le puede quitar la CPU al proceso o no.
- **Algoritmos:**
  - **FCFS** (First Come First Served): orden de llegada. Simple; sufre *efecto convoy*.
  - **SJF** (Shortest Job First): el más corto primero. Óptimo en tiempo de espera medio; puede causar
    *inanición* y requiere estimar la duración.
  - **Round Robin (RR):** cada proceso recibe un **quantum**; expropiativo. Bueno para tiempo compartido;
    rendimiento depende del tamaño del quantum.
  - **Por prioridades:** ejecuta el de mayor prioridad; riesgo de *inanición* → se corrige con *aging*.
  - **Colas multinivel / retroalimentadas:** varias colas con distinta prioridad/quantum.

## 6. Concurrencia, sincronización e interbloqueo

- **Condición de carrera (race condition):** el resultado depende del orden de ejecución de procesos/hilos
  que acceden a un recurso compartido.
- **Sección crítica:** porción de código que accede a un recurso compartido; debe ejecutarse con **exclusión
  mutua**.
- **Mecanismos:** *semáforos* (wait/P y signal/V), *mutex* (cerrojo binario), *monitores*, variables de
  condición.
- **Interbloqueo (deadlock):** conjunto de procesos bloqueados, cada uno esperando un recurso que tiene otro.
  **4 condiciones de Coffman (todas necesarias):**
  1. Exclusión mutua, 2. Retención y espera (hold & wait), 3. No expropiación, 4. Espera circular.
  - **Estrategias:** *prevención* (negar una condición), *evitación* (algoritmo del **banquero**),
    *detección y recuperación*, o *ignorarlo* (avestruz).
- **Inanición (starvation):** un proceso nunca obtiene el recurso (distinto de deadlock).

## 7. Gestión de memoria

- **Objetivos:** asignar memoria a los procesos, protegerlos entre sí y aprovechar la memoria.
- **Reubicación / direcciones:** lógicas (virtuales) vs físicas; la **MMU** traduce en tiempo de ejecución.
- **Esquemas:**
  - *Particiones fijas/variables:* fragmentación **externa**.
  - **Paginación:** memoria en **marcos** (frames) y proceso en **páginas** del mismo tamaño; usa **tabla de
    páginas**. Genera fragmentación **interna** (la última página). No necesita contigüidad.
  - **Segmentación:** divide por unidades lógicas (código, datos, pila) de tamaño variable.
- **Memoria virtual / paginación por demanda:** se cargan páginas solo cuando se necesitan; permite ejecutar
  programas mayores que la RAM. Un acceso a página no presente provoca un **fallo de página (page fault)**.
- **Algoritmos de reemplazo de páginas:** **Óptimo** (referencia teórica), **FIFO** (puede dar *anomalía de
  Belady*), **LRU** (menos usada recientemente), **reloj/segunda oportunidad**.
- **Thrashing (hiperpaginación):** demasiados fallos de página → el sistema pasa más tiempo paginando que
  ejecutando. Se relaciona con el **conjunto de trabajo (working set)**.
- **Fragmentación:** *interna* (espacio sobrante dentro de la unidad asignada) vs *externa* (huecos libres no
  contiguos).

## 8. Gestión de E/S y planificación de disco

- **Técnicas de E/S:** *programada* (polling), *por interrupciones*, *DMA* (acceso directo a memoria).
- **Planificación de disco** (minimizar movimiento del cabezal): **FCFS**, **SSTF** (menor búsqueda primero),
  **SCAN/“ascensor”**, **C-SCAN**, **LOOK/C-LOOK**.
- **Buffering / spooling / caché de disco:** mejoran el rendimiento de E/S.

## 9. Sistema de archivos y permisos (Taller 2)

- **Archivo:** abstracción de almacenamiento persistente; **directorio:** organiza archivos.
- **Métodos de asignación:** *contigua*, *enlazada*, *indexada* (**i-nodo** en Linux guarda metadatos y
  punteros a bloques).
- **Permisos en Linux (`rwx`)** para *usuario / grupo / otros*:
  - Lectura `r`=4, escritura `w`=2, ejecución `x`=1.
  - Ejemplos: `chmod 600 archivo` → solo dueño rw; `chmod 740` → dueño rwx, grupo r, otros nada.
  - `chmod`, `chown` (dueño), `chgrp` (grupo).
  - **Pregunta clásica (Taller 2 #17):** si tienes permiso de lectura sobre un archivo **pero NO de
    ejecución (`x`) en el directorio que lo contiene → NO puedes acceder al archivo**, porque `x` en un
    directorio es el permiso para “atravesarlo”/entrar.

## 10. Arranque, particiones y multiboot (Taller 1)

- **Particiones:** *primarias* (máx. 4 en MBR), *extendida* (contiene *lógicas*). `fdisk` administra la tabla.
- **Gestor de arranque (boot loader):** carga el kernel del S.O. **LILO** y **GRUB** son ejemplos; permiten
  **multiboot** (elegir entre varios S.O. al iniciar). Reside en el **MBR** (Master Boot Record).
- **Proceso de arranque (simplificado):** BIOS/UEFI → MBR/boot loader → kernel → init/systemd → servicios.

## 11. Servicios de red y modelo cliente-servidor (Talleres 2 y 3)

- **Cliente-Servidor:** el cliente solicita; el servidor escucha en un **puerto** y responde.
- **Puertos conocidos:** SSH **22**, FTP **20/21**, DNS **53**, DHCP **67/68**, SMTP **25**, **HTTP 80**,
  HTTPS 443, **SQL Server 1433**.
- **DNS:** resuelve **nombre → IP** (`www.perez.cl` → `192.168.1.2`). **DHCP:** asigna IP automáticamente.
- **systemctl:** administra servicios/daemons (`status`, `start`, `enable`).
- **Socket:** extremo de comunicación = **(IP : puerto)**; una conexión TCP queda definida por el par de
  sockets (origen y destino).
- **Trazabilidad (Taller 3):** en una consulta web→BD participan **procesos** (httpd, php-fpm, sqlservr.exe),
  sus **hilos** (concurrencia) y dos **puertos** (80 entrante, 1433 saliente). Se observan con
  `ps -eLf`, `ss/netstat`, `top -H` (Linux) y `Get-Process`, `Get-NetTCPConnection` (Windows).

---

## 12. Banco de preguntas tipo (con respuesta breve)

1. **¿Diferencia entre proceso e hilo?** → El proceso tiene espacio de memoria propio (unidad de recursos);
   el hilo se ejecuta dentro de un proceso y comparte su memoria (unidad de ejecución, más liviano).
2. **¿Por qué un hilo se crea más rápido que un proceso?** → No duplica el espacio de direcciones ni las
   tablas/estructuras del proceso; solo crea pila y contexto.
3. **¿Qué hace `fork()` y qué devuelve?** → Crea un proceso hijo copia del padre; devuelve 0 al hijo y el PID
   del hijo al padre (−1 si falla).
4. **¿Qué es una llamada al sistema y por qué hay cambio de modo?** → Interfaz para pedir servicios al
   kernel; cambia a modo privilegiado para acceder al hardware de forma controlada.
5. **¿Qué es una sección crítica y cómo se protege?** → Código que accede a un recurso compartido; se protege
   con exclusión mutua (mutex/semáforo).
6. **Enumere las 4 condiciones de deadlock.** → Exclusión mutua, retención y espera, no expropiación, espera
   circular.
7. **¿Diferencia entre fragmentación interna y externa?** → Interna: espacio sobrante dentro de la unidad
   asignada (paginación); externa: huecos libres no contiguos (particiones/segmentación).
8. **¿Qué es un fallo de página?** → Acceso a una página que no está en RAM; el S.O. la trae desde disco.
9. **¿Qué algoritmo de planificación minimiza el tiempo de espera medio?** → SJF (Shortest Job First).
10. **¿Qué puerto usa HTTP y cuál SQL Server?** → HTTP 80, SQL Server 1433.
11. **¿Para qué sirve el bit `x` en un directorio?** → Permite entrar/atravesar el directorio para acceder a
    su contenido.
12. **¿Qué diferencia hay entre LILO/GRUB y el kernel?** → LILO/GRUB son gestores de arranque que cargan y
    permiten elegir el kernel/S.O.; el kernel es el núcleo que administra el hardware.

> **Tip de prueba:** cuando una pregunta sea de “justifique”, responde con la **definición + el porqué**
> (causa-efecto). En este curso valoran que relaciones la teoría con lo que implementaste en los talleres.
