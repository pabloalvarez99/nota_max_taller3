# Tutorial paso a paso — Taller 3 (Sistemas Operativos, UCN)
### Servicio Web Apache‑PHP en Linux CentOS consultando una BD Microsoft SQL Server (Windows Server)

> **Objetivo de este documento:** llevarte de cero a la **nota máxima**. Sigue el orden, no te saltes
> las secciones de *firewall / SELinux / TCP-IP de SQL* (ahí es donde casi todos pierden puntos) y
> usa el **guion de video + PPT** del final para cumplir la rúbrica al 100 %.

---

## 0. Datos que DEBES personalizar

En todo el documento uso el apellido de ejemplo **`perez`** → dominio **`perez.cl`**.
**Reemplaza `perez` por tu apellido** en todos los comandos y archivos.

| Rol | Máquina | IP | Función |
|-----|---------|----|---------|
| Servidor Web | CentOS Stream 9 | `192.168.1.2/24` | Apache (httpd) + PHP + DNS (`www.perez.cl`) |
| Servidor BD | Windows Server 2019/2022 | `192.168.1.3/24` | SQL Server + SSMS (BD `Prueba`) |
| Cliente | Windows 10 (o XP/7/8) | `192.168.1.4/24` | Navegador → `http://www.perez.cl/listado.php` |

- Usuario SQL: `sa` — contraseña de ejemplo: `Passw0rd.2026` (usa una propia, fuerte).
- Puerto SQL Server: `1433/TCP`. Puerto web: `80/TCP`. Puerto DNS: `53`.

### Checklist de rúbrica (lo que el profesor revisa)
- [ ] **Parte 1 (10 pts):** CentOS + red + Apache con dominio `www.perez.cl` en DNS + pruebas de conectividad.
- [ ] **Parte 2 (10 pts):** Windows Server + SQL Server + cliente Windows + BD `Prueba` y tabla `Estudiantes` con datos.
- [ ] **Parte 3 (10 pts):** `listado.php` conectando a SQL Server y mostrando el listado en el cliente **+ trazabilidad de procesos, hilos y puertos** (Linux y Windows).
- [ ] 3 videos YouTube (uno por parte, ≤ 20 min c/u), guiados por PPT en la teoría, rostro al inicio de cada parte.
- [ ] Link subido a UCNVirtual. OVA / scripts respaldados.

---

## 1. Preparación de VirtualBox y la red (hazlo bien una vez)

> **Truco para no perder tiempo:** cada VM tendrá **2 adaptadores de red**:
> - **Adaptador 1 = NAT** → da Internet para *instalar paquetes* (dnf, SQL Server, etc.).
> - **Adaptador 2 = Red Interna** (nombre `intnet`) → es la LAN del laboratorio `192.168.1.0/24`.
>
> Así instalas todo con Internet y a la vez tienes la red privada de la topología. En la red interna
> configuras las IP fijas `.2`, `.3`, `.4`. (Alternativa simple: un solo adaptador, instalas con NAT y
> luego lo cambias a *Red Interna* para la demo.)

Para cada VM: **Configuración → Red**
- Adaptador 1: *Conectado a* = **NAT**.
- Adaptador 2: *Conectado a* = **Red interna**, Nombre = `intnet`.

> **Antes de las pruebas de conectividad**, si algo no hace ping, *desactiva temporalmente el firewall*
> o agrega las reglas (lo vemos en cada sección). Recuerda reactivarlo y mostrar que igual funciona.

---

## 2. PARTE 1 — Servidor Web CentOS (Apache + PHP + DNS)

### 2.1 Instalar CentOS Stream 9 (breve, no se graba la instalación)
- Crea VM Linux, 2 GB RAM mínimo (4 GB ideal), 20 GB disco.
- Instalación mínima/servidor. Crea tu usuario y/o root.
- Descarga: https://www.centos.org/stream9/ (o pide la ISO al profesor).

### 2.2 Configurar la interfaz de red (IP fija en la red interna)

Identifica las interfaces (la de NAT tendrá IP por DHCP; la interna estará vacía):

```bash
nmcli con show
ip a
```

Supongamos que la interfaz de la **red interna** es `enp0s8`. Asígnale la IP fija:

```bash
sudo nmcli con mod "enp0s8" ipv4.method manual \
  ipv4.addresses 192.168.1.2/24 \
  ipv4.dns 127.0.0.1
sudo nmcli con up "enp0s8"
```

> No pongas gateway en la interna si la salida a Internet va por NAT (enp0s3). El `ipv4.dns 127.0.0.1`
> hace que el propio servidor use su DNS bind (lo instalamos abajo).

Verifica:
```bash
ip a            # debe verse 192.168.1.2 en enp0s8
ping -c2 192.168.1.3   # (cuando exista el Windows Server)
```

### 2.3 Instalar Apache (httpd) y PHP

```bash
sudo dnf install -y httpd php php-cli php-common
sudo systemctl enable --now httpd php-fpm
```

Abre el firewall para web y DNS:
```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=dns
sudo firewall-cmd --permanent --add-icmp-block-inverse   # permitir ping (opcional)
sudo firewall-cmd --reload
```

Prueba PHP rápidamente:
```bash
echo "<?php phpinfo(); ?>" | sudo tee /var/www/html/info.php
```
Desde el navegador del servidor: `http://192.168.1.2/info.php` → debe verse la página de PHP.

### 2.4 Configurar el DNS (bind) con tu dominio `www.perez.cl`

> En el Taller 2 ya configuraste `bind`. Aquí solo aseguramos el registro **`www`** → `192.168.1.2`.

Instala (si no está) y edita:
```bash
sudo dnf install -y bind bind-utils
sudo nano /etc/named.conf
```

En `/etc/named.conf` asegúrate de tener (en `options`):
```conf
options {
    listen-on port 53 { 127.0.0.1; 192.168.1.2; };
    allow-query     { localhost; 192.168.1.0/24; };
    # ... resto por defecto ...
};
```

Y al final del archivo declara la zona:
```conf
zone "perez.cl" IN {
    type master;
    file "perez.cl.db";
    allow-update { none; };
};
```

Crea el archivo de zona `/var/named/perez.cl.db`:
```bash
sudo nano /var/named/perez.cl.db
```
```dns
$TTL 86400
@   IN  SOA ns1.perez.cl. admin.perez.cl. (
        2026060701  ; Serial (sube +1 cada vez que edites)
        3600        ; Refresh
        1800        ; Retry
        604800      ; Expire
        86400 )     ; Minimum TTL
;
@       IN  NS      ns1.perez.cl.
ns1     IN  A       192.168.1.2
@       IN  A       192.168.1.2
www     IN  A       192.168.1.2
```

Permisos, verificación y arranque:
```bash
sudo chown root:named /var/named/perez.cl.db
sudo named-checkconf
sudo named-checkzone perez.cl /var/named/perez.cl.db   # debe decir: OK
sudo systemctl enable --now named
```

Prueba la resolución **en el propio servidor**:
```bash
nslookup www.perez.cl 127.0.0.1     # debe responder 192.168.1.2
dig www.perez.cl @192.168.1.2 +short
```

### 2.5 VirtualHost de Apache para `www.perez.cl`

```bash
sudo nano /etc/httpd/conf.d/perez.conf
```
```apache
<VirtualHost *:80>
    ServerName   www.perez.cl
    ServerAlias  perez.cl
    DocumentRoot /var/www/html
    DirectoryIndex listado.php index.php index.html
    ErrorLog  /var/log/httpd/perez_error.log
    CustomLog /var/log/httpd/perez_access.log combined
</VirtualHost>
```
```bash
sudo apachectl configtest      # Syntax OK
sudo systemctl restart httpd
```

### 2.6 Evidencia de conectividad (Parte 1 del video)
- `systemctl status httpd named php-fpm` → activos (verde).
- `nslookup www.perez.cl 192.168.1.2`
- En el navegador del servidor: `http://www.perez.cl/info.php`
- (Más adelante) desde el **cliente** Windows: `ping www.perez.cl` y abrir la web.

> Cuando termines de probar, **borra `info.php`** (`sudo rm /var/www/html/info.php`): no dejes `phpinfo()`
> expuesto, y dilo en el video (“por seguridad lo elimino”) → suma puntos de criterio.

---

## 3. PARTE 2 — Windows Server + SQL Server + Cliente Windows

### 3.1 Windows Server (192.168.1.3)
- Instala Windows Server 2019/2022 en una VM (4 GB RAM ideal).
- Configura IP fija en la **red interna** (PowerShell como administrador):

```powershell
# Ajusta "Ethernet 2" al nombre del adaptador de la red interna (ver: Get-NetAdapter)
New-NetIPAddress -InterfaceAlias "Ethernet 2" -IPAddress 192.168.1.3 -PrefixLength 24
Set-DnsClientServerAddress -InterfaceAlias "Ethernet 2" -ServerAddresses 192.168.1.2
```

Reglas de firewall (puerto SQL + permitir ping):
```powershell
New-NetFirewallRule -DisplayName "SQL Server 1433" -Direction Inbound -Protocol TCP -LocalPort 1433 -Action Allow
New-NetFirewallRule -DisplayName "ICMP Permitir Ping" -Protocol ICMPv4 -IcmpType 8 -Direction Inbound -Action Allow
```

### 3.2 Instalar SQL Server (motor) + SSMS
- Descarga SQL Server (Developer o Express) y **SSMS** (las dos cosas en el Windows Server):
  - SQL Server: https://imagine.microsoft.com/es-es (o Express, gratis).
  - SSMS: https://learn.microsoft.com/sql/ssms/download-sql-server-management-studio-ssms
- Durante la instalación de SQL Server elige **modo de autenticación mixto (Mixed Mode)** y define la
  contraseña del usuario **`sa`** (ej. `Passw0rd.2026`). *Esto es obligatorio para que PHP entre con `sa`.*

### 3.3 ⚙️ Habilitar TCP/IP en SQL Server (PASO QUE TODOS OLVIDAN)
SQL Server **no acepta conexiones de red por defecto**. Hay que activar TCP/IP:

1. Abre **SQL Server Configuration Manager**.
2. *SQL Server Network Configuration → Protocols for MSSQLSERVER*.
3. **TCP/IP → clic derecho → Enable**.
4. Doble clic en **TCP/IP → pestaña IP Addresses → baja hasta `IPAll`**:
   - **TCP Dynamic Ports:** déjalo **vacío**.
   - **TCP Port:** `1433`.
5. Reinicia el servicio:
```powershell
Restart-Service MSSQLSERVER
```

Verifica que está escuchando en 1433:
```powershell
Get-NetTCPConnection -LocalPort 1433 -State Listen
netstat -ano | findstr 1433
```

### 3.4 Crear la base de datos `Prueba` y la tabla `Estudiantes`
En SSMS, conéctate (Server name: `localhost` o `.`), abre *New Query* y ejecuta:

```sql
CREATE DATABASE Prueba;
GO
USE Prueba;
GO

CREATE TABLE Estudiantes (
    RUT_Est          VARCHAR(15),
    Nom_Est          VARCHAR(50),
    ApellidoP_Est    VARCHAR(50),
    ApellidoM_Est    VARCHAR(50),
    FechaNac_Est     VARCHAR(20),
    [Año_ingreso_Est] VARCHAR(10),   -- corchetes por la ñ/acento
    Nomcarrera_Est   VARCHAR(80)
);
GO

INSERT INTO Estudiantes VALUES
('20.111.222-3','Juan','Pérez','González','1999-05-12','2018','Ingeniería en Computación'),
('20.333.444-5','María','Rojas','Soto','2000-08-30','2019','Ingeniería Civil Industrial'),
('20.555.666-7','Diego','Vidal','Muñoz','1998-02-21','2017','Ingeniería en Computación'),
('20.777.888-9','Camila','Tapia','Reyes','2001-11-03','2020','Ingeniería en Información');
GO

SELECT * FROM Estudiantes;   -- comprueba que se ven los 4 registros
```

> **Todos los campos son `varchar`** como exige el enunciado. Ingresa los compañeros reales de tu curso
> para que sea fiel al taller (mínimo unos 4–6 registros se ve bien en el video).

### 3.5 Cliente Windows (192.168.1.4)
- VM con Windows 10 (o XP/7/8). IP fija en la red interna y **DNS apuntando al CentOS** (clave para resolver `www.perez.cl`):

```powershell
New-NetIPAddress -InterfaceAlias "Ethernet 2" -IPAddress 192.168.1.4 -PrefixLength 24
Set-DnsClientServerAddress -InterfaceAlias "Ethernet 2" -ServerAddresses 192.168.1.2
```
(En Windows XP: Panel de control → Conexiones de red → TCP/IP → IP `192.168.1.4`, DNS `192.168.1.2`.)

Prueba desde el cliente:
```powershell
ping 192.168.1.2
ping 192.168.1.3
nslookup www.perez.cl       # debe devolver 192.168.1.2
```

---

## 4. PARTE 3 — `listado.php` (conexión a SQL Server) + Trazabilidad

### 4.1 Instalar el driver de SQL Server para PHP en CentOS  ⭐ (núcleo del taller)

> **Método recomendado (oficial Microsoft):** driver `sqlsrv` + `pdo_sqlsrv` sobre el ODBC de Microsoft.
> Funciona en CentOS Stream 9 con PHP 8.x. (Al final hay un método alternativo con FreeTDS.)

```bash
# 1) Repositorio del driver ODBC de Microsoft
curl https://packages.microsoft.com/config/rhel/9/prod.repo | sudo tee /etc/yum.repos.d/mssql-release.repo

# 2) Driver ODBC + herramientas + unixODBC-devel
sudo ACCEPT_EULA=Y dnf install -y msodbcsql18 mssql-tools18 unixODBC-devel

# 3) Dependencias para compilar la extensión PHP
sudo dnf install -y php-pear php-devel gcc make

# 4) Instalar las extensiones sqlsrv y pdo_sqlsrv (acepta los defaults con Enter)
sudo pecl install sqlsrv pdo_sqlsrv

# 5) Activar las extensiones
echo "extension=sqlsrv.so"     | sudo tee /etc/php.d/20-sqlsrv.ini
echo "extension=pdo_sqlsrv.so" | sudo tee /etc/php.d/30-pdo_sqlsrv.ini

# 6) Reiniciar PHP y Apache
sudo systemctl restart php-fpm httpd
```

Comprueba que PHP cargó el driver:
```bash
php -m | grep -i sqlsrv      # debe listar: pdo_sqlsrv  y  sqlsrv
```

### 4.2 🔴 SELinux y firewall (el error “silencioso” que arruina la demo)
Apache/PHP en CentOS, por SELinux, **no puede abrir conexiones de red salientes** salvo que lo permitas.
Si no haces esto, `listado.php` fallará con un error de conexión aunque todo lo demás esté perfecto:

```bash
sudo setsebool -P httpd_can_network_connect 1
sudo setsebool -P httpd_can_network_connect_db 1
```

Verifica desde Linux que **sí llegas** al SQL Server (excelente evidencia para el video):
```bash
# prueba de puerto TCP 1433
sudo dnf install -y nmap-ncat
nc -zv 192.168.1.3 1433          # debe decir: Connected / succeeded

# (opcional) prueba real autenticando con tsql/FreeTDS
sudo dnf install -y freetds
tsql -H 192.168.1.3 -p 1433 -U sa -P 'Passw0rd.2026'
# en el prompt 1> escribe:  USE Prueba; SELECT Nom_Est FROM Estudiantes;  luego  GO   y  exit
```

### 4.3 Crear `test_conexion.php` (diagnóstico) y `listado.php` (entrega)

Copia los dos archivos que están junto a este tutorial (`test_conexion.php` y `listado.php`) a
`/var/www/html/` del servidor. Si los escribes a mano, están al final de esta guía.

Coloca y da permisos:
```bash
sudo cp test_conexion.php listado.php /var/www/html/
sudo chown apache:apache /var/www/html/test_conexion.php /var/www/html/listado.php
sudo restorecon -Rv /var/www/html/
```

**Antes de editar `listado.php`/`test_conexion.php`** cambia la contraseña `sa` por la tuya.

Prueba primero el diagnóstico (te dice exactamente qué falla):
- Navegador del servidor: `http://www.perez.cl/test_conexion.php`
- Debe decir **“Conexión EXITOSA”**. Si falla, ve a la sección 6 (Troubleshooting).

Luego la entrega real, **desde el cliente Windows**:
- `http://www.perez.cl/listado.php` → tabla con los estudiantes. ✅

### 4.4 Trazabilidad de procesos, hilos y puertos  ⭐⭐ (lo más “Sistemas Operativos”)

> Idea clave a explicar en el video (dibújala en la PPT):
>
> ```
> Cliente (192.168.1.4)  --HTTP:80-->  CentOS Apache/PHP (192.168.1.2)  --TDS:1433-->  SQL Server (192.168.1.3)
>      navegador                 proceso httpd + php-fpm (con hilos)              proceso sqlservr.exe (con hilos)
> ```
>
> Es decir: **un proceso** atiende la petición; dentro usa **hilos (threads/LWP)**; y se abren **dos
> sockets/puertos**: el de entrada (80) y el de salida hacia la BD (1433).

**Mientras** recargas `listado.php` desde el cliente, ejecuta en el **servidor CentOS**:

```bash
# --- PROCESOS e HILOS de Apache y PHP ---
ps -ef  | grep -E 'httpd|php-fpm' | grep -v grep      # procesos padre/hijos
ps -eLf | grep php-fpm | grep -v grep                 # -L muestra los HILOS (columna LWP)
systemctl status httpd php-fpm                          # PID principal + Tasks (hilos)
top -H -p $(pgrep -d, php-fpm)                          # ver hilos en vivo (tecla 'q' para salir)

# --- PUERTOS / SOCKETS involucrados ---
ss -tnp | grep ':80'        # conexión ENTRANTE desde el cliente .4 al puerto 80
ss -tnp | grep ':1433'      # conexión SALIENTE hacia el SQL Server .3 puerto 1433
netstat -antp | grep -E ':80|:1433'
```

> **Detalle que da nota máxima:** en CentOS Stream 9, PHP corre como **php-fpm**, así que la conexión
> saliente al `1433` la verás a nombre del proceso **`php-fpm`**, no de `httpd`. Explícalo: “Apache
> recibe en el 80 y delega a php-fpm, que es quien abre el socket al 1433 de SQL Server”.

En el **Windows Server** (SQL), mientras tanto:

```powershell
# PROCESO e HILOS del motor SQL
Get-Process sqlservr | Format-List Name, Id, @{N='Hilos';E={$_.Threads.Count}}
# PUERTO 1433: conexión establecida desde el servidor web 192.168.1.2
Get-NetTCPConnection -LocalPort 1433 -State Established | Format-Table LocalAddress,LocalPort,RemoteAddress,RemotePort,State,OwningProcess
netstat -ano | findstr 1433
```
También muéstralo en el **Administrador de Tareas → Detalles → `sqlservr.exe`** (y en *Analizador de
recursos → Red* la conexión desde `192.168.1.2`).

> Para “congelar” la conexión y alcanzar a verla, en `listado.php` ya se hace una consulta; si va muy
> rápido puedes abrir `tsql`/SSMS con una sesión abierta, o agregar temporalmente un `sleep(15)` en PHP
> y explicarlo. También `SELECT * FROM sys.dm_exec_connections` en SSMS muestra la sesión del web server.

---

## 5. Pruebas finales (cierre de la Parte 3)
1. Desde el **cliente**: `http://www.perez.cl/listado.php` → se ve el listado. ✔
2. Capturas/numeración en vivo de procesos, hilos y puertos en Linux y Windows. ✔
3. Reactiva firewalls y vuelve a probar (demuestra que con las reglas correctas igual funciona). ✔
4. **Respaldo:** exporta cada VM como **OVA** (`Archivo → Exportar servicio virtualizado`) y guarda
   también tus archivos (`listado.php`, zona DNS, scripts). El enunciado lo pide explícitamente.

---

## 6. Troubleshooting (errores típicos y solución)

| Síntoma | Causa probable | Solución |
|---|---|---|
| `listado.php` muestra error de **Login failed for user 'sa'** | SQL no está en modo mixto o clave incorrecta | En SSMS: clic derecho servidor → *Properties → Security → SQL Server and Windows Auth*; reinicia `MSSQLSERVER`; verifica que el login `sa` esté **Enabled** |
| Error **`Could not open connection` / timeout** desde PHP | TCP/IP de SQL deshabilitado, firewall, o **SELinux** | Activa TCP/IP (4.3.3), regla firewall 1433, y `setsebool -P httpd_can_network_connect_db 1` |
| `nc -zv 192.168.1.3 1433` falla | Firewall de Windows o TCP/IP off | Regla 1433 + `Restart-Service MSSQLSERVER` + revisa `IPAll` = 1433 |
| Error **SSL/certificate** con msodbcsql18 | El driver 18 cifra por defecto | En el código ya está `"TrustServerCertificate" => true` (déjalo) |
| `php -m` no muestra `sqlsrv` | Extensión no compilada/activada | Revisa `php-devel` igual versión que PHP, repite `pecl install`, y los `.ini` en `/etc/php.d/` |
| El navegador del cliente no abre `www.perez.cl` | DNS del cliente no apunta a `192.168.1.2` | `Set-DnsClientServerAddress ... 192.168.1.2`; prueba `nslookup www.perez.cl` |
| `named-checkzone` da error | Falta el punto final en FQDN o serial mal | Respeta los `.` finales (`ns1.perez.cl.`) tal cual el ejemplo |
| Ping falla entre VMs | Firewall bloquea ICMP | Agrega reglas ICMP (sección 3.1) o desactiva firewall solo para probar |
| `pecl install` falla al compilar | Faltan `gcc make php-devel unixODBC-devel` | Instálalos y reintenta |

### Método alternativo de conexión (FreeTDS + PDO_DBLIB)
Si en tu versión de CentOS te resulta más fácil FreeTDS:
```bash
sudo dnf install -y epel-release
sudo dnf install -y freetds freetds-devel php-pdo
```
Configura `/etc/freetds.conf`:
```ini
[SQLPRUEBA]
    host = 192.168.1.3
    port = 1433
    tds version = 7.4
```
Y en PHP usarías PDO: `new PDO("dblib:host=192.168.1.3:1433;dbname=Prueba", "sa", "Passw0rd.2026");`
(requiere que tu PHP tenga `pdo_dblib`; si no está, usa el método Microsoft de la sección 4.1, que es
el recomendado).

---

## 7. Cómo grabar los videos para la NOTA MÁXIMA

Reglas del taller: 3 videos (1 por parte) **≤ 20 min**, guiados por **PPT en la teoría** y luego
**solo práctica** (sin PPT mientras implementas), **mostrar el rostro** al inicio de cada parte, subir
**link de YouTube** (privado) a **UCNVirtual**.

### PPT sugerida (3–5 diapositivas por parte, al inicio de cada video)
- **Portada:** Nombre, RUT, asignatura, “Taller 3 – Parte N”.
- **Objetivo de la parte** (1 frase, copiada del enunciado → demuestra que sabes qué evalúan).
- **Diagrama de la topología** (las 3 VMs, IPs, puertos 80 y 1433).
- **Conceptos teóricos** de esa parte:
  - Parte 1: cliente‑servidor, HTTP/Apache, DNS (resolución de nombres), servicios/`systemctl`.
  - Parte 2: motor de BD, SQL Server, autenticación, puerto 1433, modelo relacional (tabla).
  - Parte 3: **proceso vs hilo**, sockets/puertos, cómo PHP (php-fpm) abre una conexión TCP a la BD.

### Guion por video (qué decir / mostrar)
**Video Parte 1 (≈10–15 min)**
1. (Rostro) “Soy *Nombre*, Taller 3 Parte 1.” Muestra PPT objetivo + topología.
2. Práctica: `ip a` (IP .2), `systemctl status httpd named php-fpm`.
3. `nslookup www.perez.cl 192.168.1.2` → resuelve.
4. Navegador → `http://www.perez.cl` funcionando. Menciona el VirtualHost.
5. Ping entre VMs como evidencia de conectividad.

**Video Parte 2 (≈10–15 min)**
1. (Rostro) PPT objetivo + concepto de BD/SQL Server/puerto 1433.
2. IP del Windows Server (.3) y del cliente (.4).
3. SQL Server Configuration Manager → TCP/IP habilitado en 1433 (¡muéstralo!).
4. SSMS → BD `Prueba`, tabla `Estudiantes` con campos `varchar`, `SELECT * FROM Estudiantes`.
5. Regla de firewall 1433. `Get-NetTCPConnection -LocalPort 1433 -State Listen`.

**Video Parte 3 (≈15–20 min) — el más importante**
1. (Rostro) PPT con el diagrama del flujo Cliente→Web→BD y la teoría proceso/hilo/puerto.
2. Muestra el driver: `php -m | grep sqlsrv`, y los `setsebool` (explica SELinux).
3. `nc -zv 192.168.1.3 1433` (Linux llega a la BD) y/o `tsql` con un `SELECT`.
4. Desde el **cliente**: abre `http://www.perez.cl/listado.php` → listado en pantalla. 🎯
5. **Trazabilidad en vivo** (recargando la página):
   - Linux: `ps -eLf | grep php-fpm`, `ss -tnp | grep -E ':80|:1433'`, `top -H`.
   - Windows: `Get-Process sqlservr` (hilos), `Get-NetTCPConnection -LocalPort 1433 -State Established`, Administrador de Tareas.
   - **Narra**: “Este proceso atiende en el 80, php-fpm abre el socket al 1433; en el Windows, sqlservr.exe con N hilos recibe la consulta”.
6. Conclusión (1 min): qué procesos/hilos/puertos participaron.

### Tips que suben la nota
- Di en voz alta **cada requisito que cumples** (“cumplo el punto 5: listado.php conecta a SQL Server”).
- Usa **nombres reales** de tu apellido/curso (no `perez`).
- Pantalla legible (zoom de fuente en la terminal), audio claro, sin tiempos muertos largos.
- Sube los 3 videos como **lista de reproducción** y pega el link en UCNVirtual.
- Respalda las **OVA** y muéstralo/ménciónalo al final.

---

## 8. Anexo — Contenido de los archivos PHP

> Ya te dejé `test_conexion.php` y `listado.php` listos en esta carpeta. Si necesitas reescribirlos,
> aquí está el contenido. **Cambia la contraseña `sa`.**

### `test_conexion.php`
```php
<?php
$serverName = "192.168.1.3,1433";
$opt = array("Database"=>"Prueba","Uid"=>"sa","PWD"=>"Passw0rd.2026",
             "CharacterSet"=>"UTF-8","TrustServerCertificate"=>true);
$conn = sqlsrv_connect($serverName, $opt);
if ($conn === false) { echo "<h2>Conexión FALLIDA</h2><pre>";
  print_r(sqlsrv_errors()); echo "</pre>"; exit; }
echo "<h2 style='color:green'>Conexión EXITOSA a SQL Server (BD Prueba)</h2>";
sqlsrv_close($conn);
```

### `listado.php`
(Ver archivo `listado.php` en esta misma carpeta — contiene la consulta `SELECT` a `Estudiantes`
y la muestra en una tabla HTML con estilo.)
