<?php
/*
 * listado.php  -  Entrega Parte 3, Taller 3 - Sistemas Operativos (UCN)
 * Página web que conecta a SQL Server (en el Windows Server) y muestra el
 * listado de la tabla Estudiantes de la base de datos "Prueba".
 *
 * Sube este archivo a /var/www/html/ del servidor CentOS.
 * Acceso desde el cliente Windows:  http://www.perez.cl/listado.php
 * Cambia la IP, el usuario y la CONTRASEÑA por los tuyos.
 */

// ---------- 1. Conexión a SQL Server ----------
$serverName = "192.168.1.3,1433";          // IP del Windows Server + puerto 1433
$opt = array(
    "Database"               => "Prueba",
    "Uid"                    => "sa",
    "PWD"                    => "Passw0rd.2026",   // <-- CAMBIA esta contraseña
    "CharacterSet"           => "UTF-8",
    "TrustServerCertificate" => true               // necesario con msodbcsql18
);

$conn = sqlsrv_connect($serverName, $opt);

// ---------- 2. Consulta ----------
$sql = "SELECT RUT_Est, Nom_Est, ApellidoP_Est, ApellidoM_Est,
               FechaNac_Est, [Año_ingreso_Est] AS Anio_ingreso_Est, Nomcarrera_Est
        FROM Estudiantes
        ORDER BY ApellidoP_Est";
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Listado de Estudiantes - Sistemas Operativos</title>
    <style>
        body   { font-family: Arial, Helvetica, sans-serif; background:#f4f6f8; margin:0; padding:30px; }
        h1     { color:#1f3a5f; }
        .sub   { color:#555; margin-bottom:20px; }
        table  { border-collapse:collapse; width:100%; background:#fff; box-shadow:0 1px 4px rgba(0,0,0,.15); }
        th     { background:#1f3a5f; color:#fff; padding:10px 12px; text-align:left; }
        td     { padding:8px 12px; border-bottom:1px solid #e1e5ea; }
        tr:nth-child(even) td { background:#f0f3f7; }
        tr:hover td { background:#dde8f5; }
        .err   { color:#c0392b; font-weight:bold; }
        footer { margin-top:20px; color:#888; font-size:13px; }
    </style>
</head>
<body>
    <h1>Listado de Estudiantes</h1>
    <p class="sub">Servicio Web Apache-PHP (CentOS) consultando SQL Server (Windows Server) — Taller 3, Sistemas Operativos</p>

<?php
if ($conn === false) {
    echo "<p class='err'>Error de conexión a la base de datos:</p><pre>";
    print_r(sqlsrv_errors());
    echo "</pre>";
} else {
    $stmt = sqlsrv_query($conn, $sql);
    if ($stmt === false) {
        echo "<p class='err'>Error en la consulta:</p><pre>";
        print_r(sqlsrv_errors());
        echo "</pre>";
    } else {
        echo "<table>";
        echo "<tr>
                <th>RUT</th><th>Nombre</th><th>Apellido Paterno</th><th>Apellido Materno</th>
                <th>Fecha Nac.</th><th>Año Ingreso</th><th>Carrera</th>
              </tr>";
        while ($row = sqlsrv_fetch_array($stmt, SQLSRV_FETCH_ASSOC)) {
            echo "<tr>";
            echo "<td>" . htmlspecialchars($row['RUT_Est'])           . "</td>";
            echo "<td>" . htmlspecialchars($row['Nom_Est'])           . "</td>";
            echo "<td>" . htmlspecialchars($row['ApellidoP_Est'])     . "</td>";
            echo "<td>" . htmlspecialchars($row['ApellidoM_Est'])     . "</td>";
            echo "<td>" . htmlspecialchars($row['FechaNac_Est'])      . "</td>";
            echo "<td>" . htmlspecialchars($row['Anio_ingreso_Est'])  . "</td>";
            echo "<td>" . htmlspecialchars($row['Nomcarrera_Est'])    . "</td>";
            echo "</tr>";
        }
        echo "</table>";
        sqlsrv_free_stmt($stmt);
    }
    sqlsrv_close($conn);
}
?>
    <footer>Generado por el servidor web Apache-PHP en CentOS (192.168.1.2).</footer>
</body>
</html>
