
import sys
import re
import os

def analyze_sql(query):
    issues = []
    
    # Check for SELECT *
    if re.search(r"SELECT\s+\*", query, re.IGNORECASE):
        issues.append("Found SELECT * - Prefer explicit column selection for performance and clarity.")
        
    # Check for missing LIMIT on likely large queries
    if re.search(r"SELECT", query, re.IGNORECASE) and not re.search(r"LIMIT", query, re.IGNORECASE):
        issues.append("Missing LIMIT clause - Risk of memory exhaustion on large tables.")
        
    # Check for OR conditions without indexes
    if re.search(r"WHERE.*OR", query, re.IGNORECASE):
        issues.append("OR condition detected - Can bypass indexes; consider UNION or individual queries.")
        
    # Check for LIKE with leading wildcard
    if re.search(r"LIKE\s+['"]%", query, re.IGNORECASE):
        issues.append("Leading wildcard in LIKE ('%term') - Forces a full table scan.")
        
    return issues

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scanner.py <path_to_sql_or_source_file>")
        return

    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"File {path} not found.")
        return

    with open(path, "r") as f:
        content = f.read()

    # Simple regex to find likely SQL queries in code
    queries = re.findall(r"(SELECT.*?FROM.*?;)", content, re.DOTALL | re.IGNORECASE)
    queries += re.findall(r"['"](SELECT.*?FROM.*?)['"]", content, re.DOTALL | re.IGNORECASE)

    if not queries:
        print("No SQL queries detected.")
        return

    print(f"--- SQL Optimization Audit: {path} ---")
    for i, q in enumerate(queries):
        q_clean = q.strip()
        issues = analyze_sql(q_clean)
        if issues:
            print(f"Query {i+1}: {q_clean[:100]}...")
            for issue in issues:
                print(f"  [!] {issue}")
            print()

if __name__ == "__main__":
    main()
