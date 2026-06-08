<?php
/*
 * test_conexion.php  -  Diagnóstico de conexión PHP -> SQL Server
 * Taller 3 - Sistemas Operativos (UCN)
 * Sube este archivo a /var/www/html/ del servidor CentOS.
 * Cambia la IP, el usuario y la CONTRASEÑA por los tuyos.
 * Ábrelo en:  http://www.perez.cl/test_conexion.php
 */

$serverName = "192.168.1.3,1433";   // IP del Windows Server con SQL, puerto 1433
$opt = array(
    "Database"               => "Prueba",
    "Uid"                    => "sa",
    "PWD"                    => "Passw0rd.2026",   // <-- CAMBIA esta contraseña
    "CharacterSet"           => "UTF-8",
    "TrustServerCertificate" => true               // necesario con msodbcsql18
);

echo "<html><head><meta charset='UTF-8'><title>Test conexión SQL Server</title></head><body style='font-family:sans-serif'>";
echo "<h1>Diagnóstico de conexión a SQL Server</h1>";

$conn = sqlsrv_connect($serverName, $opt);

if ($conn === false) {
    echo "<h2 style='color:#c0392b'>❌ Conexión FALLIDA</h2>";
    echo "<p>Revisa: TCP/IP de SQL habilitado (puerto 1433), firewall de Windows, ";
    echo "modo de autenticación mixto y SELinux (setsebool httpd_can_network_connect_db on).</p>";
    echo "<pre>";
    print_r(sqlsrv_errors());
    echo "</pre>";
    echo "</body></html>";
    exit;
}

echo "<h2 style='color:#27ae60'>✅ Conexión EXITOSA al SQL Server (base de datos 'Prueba')</h2>";

// Comprobamos también que la consulta funciona
$sql  = "SELECT COUNT(*) AS total FROM Estudiantes";
$stmt = sqlsrv_query($conn, $sql);
if ($stmt !== false && ($row = sqlsrv_fetch_array($stmt, SQLSRV_FETCH_ASSOC))) {
    echo "<p>La tabla <b>Estudiantes</b> tiene <b>" . $row['total'] . "</b> registros.</p>";
}

sqlsrv_close($conn);
echo "</body></html>";
?>
