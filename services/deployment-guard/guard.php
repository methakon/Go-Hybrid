<?php
/**
 * Laravel Deployment Guard v1.0
 * Checks system readiness before/after production deployment.
 */

echo "--- Laravel Deployment Guard ---" . PHP_EOL;

$checks = [
    'Composer' => 'composer --version',
    'PHP Version' => 'php -v',
    'Artisan' => 'php artisan --version',
    'Env File' => 'test -f .env',
    'Storage Writable' => 'test -w storage',
    'Cache Writable' => 'test -w bootstrap/cache',
];

$results = [];
foreach ($checks as $name => $cmd) {
    exec($cmd . " 2>&1", $output, $return_var);
    $status = ($return_var === 0) ? "PASS" : "FAIL";
    $results[$name] = $status;
    echo "[$status] $name" . PHP_EOL;
}

if (in_array("FAIL", $results)) {
    echo "!!! CRITICAL: System not ready for deployment." . PHP_EOL;
    exit(1);
}

echo ">>> SUCCESS: All checks passed." . PHP_EOL;
