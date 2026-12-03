<?php
/**
 * CodeCanyon Payment Rescue - Diagnostic Script
 * Place this in your Laravel public/ directory and visit /audit.php
 */

header('Content-Type: application/json');

$results = [
    'timestamp' => date('c'),
    'laravel_detected' => file_exists(__DIR__ . '/../artisan'),
    'checks' => []
];

// Check PHP Version
$results['checks']['php_version'] = [
    'value' => PHP_VERSION,
    'status' => version_compare(PHP_VERSION, '8.0.0', '>=') ? 'OK' : 'WARNING (Old PHP version)'
];

// Check common extensions
$exts = ['curl', 'json', 'openssl', 'bcmath'];
foreach ($exts as $ext) {
    $results['checks']['extension_' . $ext] = [
        'status' => extension_loaded($ext) ? 'OK' : 'MISSING'
    ];
}

// Check .env (existence of payment keys)
$envFile = __DIR__ . '/../.env';
if (file_exists($envFile)) {
    $envContent = file_get_contents($envFile);
    $keys = ['STRIPE_KEY', 'STRIPE_SECRET', 'PAYPAL_CLIENT_ID', 'PAYPAL_SECRET', 'PAYPAL_MODE'];
    foreach ($keys as $key) {
        $results['checks']['env_' . $key] = [
            'exists' => strpos($envContent, $key) !== false ? 'YES' : 'NO'
        ];
    }
} else {
    $results['checks']['env_file'] = ['status' => 'NOT FOUND'];
}

// Check SSL
$results['checks']['ssl'] = [
    'enabled' => (isset($_SERVER['HTTPS']) && $_SERVER['HTTPS'] === 'on') ? 'YES' : 'NO',
    'recommendation' => (isset($_SERVER['HTTPS']) && $_SERVER['HTTPS'] === 'on') ? 'Good' : 'Webhooks REQUIRE SSL (HTTPS)'
];

echo json_encode($results, JSON_PRETTY_PRINT);
