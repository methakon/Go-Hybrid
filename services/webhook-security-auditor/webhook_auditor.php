<?php
/**
 * Webhook Security Auditor (Proof of Concept)
 * Searches for missing signature verification in common webhook controllers.
 */

$patterns = [
    'Stripe' => ['signature', 'constructEvent'],
    'PayPal' => ['verifyIPN', 'webhook-id'],
    'LemonSqueezy' => ['X-Lemon-Squeezy-Signature']
];

$files = glob('app/Http/Controllers/*.php');
$results = [];

foreach ($files as $file) {
    $content = file_get_contents($file);
    if (stripos($content, 'webhook') !== false) {
        $verified = false;
        foreach ($patterns as $platform => $keywords) {
            foreach ($keywords as $kw) {
                if (stripos($content, $kw) !== false) {
                    $verified = true;
                    break 2;
                }
            }
        }
        $results[$file] = $verified ? 'Verified/Check' : 'POTENTIALLY INSECURE';
    }
}

echo "Webhook Security Audit Results:\n";
foreach ($results as $file => $status) {
    echo "$file: $status\n";
}
