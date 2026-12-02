import os
import re
import sys

# Common AI signatures and debt patterns
PATTERNS = [
    (r"As an AI assistant", "Explicit AI signature"),
    (r"I am a large language model", "Explicit AI signature"),
    (r"Here is the updated code", "Chat transcript leakage"),
    (r"```[a-z]*\n", "Markdown code block leakage"),
    (r"// TODO: Implement actual logic", "AI placeholder"),
    (r"// TODO: Handle this error", "AI-suggested error handling omission"),
    (r"Your_API_Key_Here", "Hardcoded placeholder"),
    (r"examplestripekey", "Generic test credential"),
    (r"function\(\) \{\s*// Code goes here\s*\}", "Empty function body"),
    (r"// This is a generic implementation", "Generic code warning"),
    (r"try \{\s*.*?\s*\} catch \(Exception \$e\) \{\s*// ignore\s*\}", "Empty catch block (swallowed exception)"),
    (r"die\(['\"]here['\"]\);", "Lazy debug statement"),
    (r"var_dump\(", "Development-only debug statement in production path"),
    (r"print_r\(", "Development-only debug statement in production path"),
]

def scan_file(filepath):
    findings = []
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            for pattern, description in PATTERNS:
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    line_no = content.count('\n', 0, match.start()) + 1
                    findings.append({
                        "file": filepath,
                        "line": line_no,
                        "description": description,
                        "match": match.group(0).strip()
                    })
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
    return findings

def main(target_dir):
    all_findings = []
    for root, _, files in os.walk(target_dir):
        if 'vendor' in root or 'node_modules' in root or '.git' in root:
            continue
        for file in files:
            if file.endswith(('.php', '.js', '.vue', '.html', '.blade.php', '.json', '.yml')):
                path = os.path.join(root, file)
                all_findings.extend(scan_file(path))
    
    if not all_findings:
        print("No AI debt signatures found.")
        return

    print(f"--- AI Technical Debt Report for {target_dir} ---")
    print(f"Found {len(all_findings)} potential issues.\n")
    for f in all_findings:
        print(f"[{f['description']}] {f['file']}:{f['line']} -> {f['match'][:50]}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scanner.py <directory>")
    else:
        main(sys.argv[1])
