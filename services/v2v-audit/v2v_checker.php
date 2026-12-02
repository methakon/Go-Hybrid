<?php
/**
 * V2V Sanity Checker (Proof of Concept)
 * Detects common AI-generated artifacts in PHP/Laravel.
 */

$patterns = [
    'placeholder' => '/\/\/.*placeholder/i',
    'implement_here' => '/\/\/.*implement.*here/i',
    'todo' => '/\/\/.*TODO/i',
    'fixme' => '/\/\/.*FIXME/i',
    'hallucinated_package' => '/use.*\\(PackageName|SampleName)\\/'
];

$files = glob('app/**/*.php', GLOB_BRACE);
$results = [];

foreach ($files as $file) {
    if (is_dir($file)) continue;
    $content = file_get_contents($file);
    foreach ($patterns as $name => $regex) {
        if (preg_match($regex, $content, $matches)) {
            $results[$file][] = $name . ": " . trim($matches[0]);
        }
    }
}

echo "V2V Sanity Audit Results:\n";
if (empty($results)) {
    echo "No obvious AI artifacts found.\n";
} else {
    foreach ($results as $file => $issues) {
        echo "$file:\n  - " . implode("\n  - ", $issues) . "\n";
    }
}
