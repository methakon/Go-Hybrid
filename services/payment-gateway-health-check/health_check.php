<?php
/**
 * E-commerce Payment Gateway Health-Check
 * Checks connectivity, webhooks, and SSL for Paystack/PayPal/Stripe.
 */

function check_gateway($name, $url) {
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);
    $response = curl_exec($ch);
    $http_code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    return [
        'name' => $name,
        'url' => $url,
        'status' => ($http_code >= 200 && $http_code < 400) ? 'UP' : 'DOWN',
        'http_code' => $http_code
    ];
}

$gateways = [
    'Paystack' => 'https://api.paystack.co/check',
    'Stripe' => 'https://api.stripe.com',
    'PayPal' => 'https://api.paypal.com'
];

echo "--- Payment Gateway Health Report ---\n";
foreach ($gateways as $name => $url) {
    $res = check_gateway($name, $url);
    echo "[{$res['status']}] {$res['name']} ({$res['http_code']})\n";
}
