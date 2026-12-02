import os
import sys

def check_n_plus_one(path):
    print(f"Scanning {path} for potential N+1 query patterns...")
    # Simplified check for loops containing query patterns
    patterns = ['foreach', 'while', 'for']
    query_indicators = ['->get()', '->first()', '::all()', '::where']
    findings = []
    
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith('.php'):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', errors='ignore') as f:
                    content = f.read()
                    for p in patterns:
                        if p in content:
                            for q in query_indicators:
                                if q in content:
                                    findings.append(f"Potential N+1 in {file_path}")
    return findings

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 optimizer_tool.py <path_to_laravel_project>")
    else:
        results = check_n_plus_one(sys.argv[1])
        for r in results:
            print(r)