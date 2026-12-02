#!/usr/bin/env python3
import os
import re
import json
import argparse

class VibeCheck:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.results = {
            "critical_vulnerabilities": [],
            "performance_risks": [],
            "maintenance_technical_debt": [],
            "summary": {
                "files_scanned": 0,
                "score": 100
            }
        }
        self.patterns = {
            "hardcoded_secret": re.compile(r'(sk_live_[a-zA-Z0-9]{20,}|AI_KEY\s*=\s*["\'][a-zA-Z0-9_-]{20,})'),
            "dangerous_eval": re.compile(r'(eval\(|exec\(|shell_exec\()'),
            "missing_error_handling": re.compile(r'public function [a-zA-Z0-9_]+\s*\(.*?\)\s*\{(?![^{]*try)'),
            "raw_db_query": re.compile(r'DB::raw\(|SELECT \* FROM'),
            "missing_csrf": re.compile(r'<form(?![^>]*@csrf)'),
            "debug_mode": re.compile(r'APP_DEBUG\s*=\s*true')
        }

    def scan(self):
        for root, dirs, files in os.walk(self.root_dir):
            if any(d in root for d in ['vendor', 'node_modules', '.git', 'storage']):
                continue
            
            for file in files:
                if file.endswith(('.php', '.js', '.vue', '.env')):
                    self.results["summary"]["files_scanned"] += 1
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            self._check_content(file_path, content)
                    except Exception as e:
                        pass

    def _check_content(self, path, content):
        rel_path = os.path.relpath(path, self.root_dir)
        
        # Secrets
        if "hardcoded_secret" in self.patterns:
            matches = self.patterns["hardcoded_secret"].findall(content)
            for m in matches:
                self.results["critical_vulnerabilities"].append({
                    "file": rel_path,
                    "type": "Hardcoded Secret",
                    "detail": f"Found pattern: {m[:10]}..."
                })
                self.results["summary"]["score"] -= 10

        # Eval
        matches = self.patterns["dangerous_eval"].findall(content)
        for m in matches:
            self.results["critical_vulnerabilities"].append({
                "file": rel_path,
                "type": "Dangerous Execution",
                "detail": f"Usage of {m}"
            })
            self.results["summary"]["score"] -= 15

        # Error handling (simple heuristic for PHP controllers)
        if path.endswith('Controller.php'):
            if self.patterns["missing_error_handling"].search(content):
                self.results["maintenance_technical_debt"].append({
                    "file": rel_path,
                    "type": "Missing Error Handling",
                    "detail": "Public controller method found without try-catch block."
                })
                self.results["summary"]["score"] -= 5

        # CSRF
        if path.endswith(('.blade.php', '.php')):
            if '<form' in content and '@csrf' not in content and 'method="GET"' not in content.upper():
                 self.results["critical_vulnerabilities"].append({
                    "file": rel_path,
                    "type": "Missing CSRF Protection",
                    "detail": "Form found without @csrf directive."
                })
                 self.results["summary"]["score"] -= 10

        # Debug Mode in Env
        if path.endswith('.env'):
            if self.patterns["debug_mode"].search(content):
                 self.results["performance_risks"].append({
                    "file": rel_path,
                    "type": "Debug Mode Enabled",
                    "detail": "APP_DEBUG=true found in environment file."
                })
                 self.results["summary"]["score"] -= 20

    def generate_report(self, output_path):
        self.results["summary"]["score"] = max(0, self.results["summary"]["score"])
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        # Markdown summary
        md_path = output_path.replace('.json', '.md')
        with open(md_path, 'w') as f:
            f.write(f"# Vibe-to-Verifiable (V2V) Audit Report\n\n")
            f.write(f"**Overall Health Score: {self.results['summary']['score']}/100**\n")
            f.write(f"Files Scanned: {self.results['summary']['files_scanned']}\n\n")
            
            if self.results["critical_vulnerabilities"]:
                f.write("## 🚨 Critical Vulnerabilities\n")
                for v in self.results["critical_vulnerabilities"]:
                    f.write(f"- **{v['type']}**: `{v['file']}` - {v['detail']}\n")
                f.write("\n")
            
            if self.results["performance_risks"]:
                f.write("## ⚠️ Performance Risks\n")
                for v in self.results["performance_risks"]:
                    f.write(f"- **{v['type']}**: `{v['file']}` - {v['detail']}\n")
                f.write("\n")

            if self.results["maintenance_technical_debt"]:
                f.write("## 🛠 Technical Debt\n")
                for v in self.results["maintenance_technical_debt"]:
                    f.write(f"- **{v['type']}**: `{v['file']}` - {v['detail']}\n")
                f.write("\n")
            
            f.write("---\n*Generated by EarnMoney V2V Audit Tool*")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dir", help="Directory to scan")
    parser.add_argument("--output", default="audit_report.json", help="Output JSON path")
    args = parser.parse_args()
    
    checker = VibeCheck(args.dir)
    checker.scan()
    checker.generate_report(args.output)
    print(f"Scan complete. Report generated at {args.output} and {args.output.replace('.json', '.md')}")
