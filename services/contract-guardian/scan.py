import re
import sys
import json

def scan_contract(file_path):
    with open(file_path, 'r') as f:
        code = f.read()
    
    findings = []
    
    # 1. Reentrancy
    if re.search(r'\.call{value:.*}\("")', code) and not re.search(r'nonReentrant', code):
        findings.append({
            "issue": "Potential Unprotected Reentrancy",
            "severity": "High",
            "description": "low-level call detected without nonReentrant modifier."
        })
        
    # 2. Self-destruct
    if "selfdestruct" in code:
        findings.append({
            "issue": "Self-Destruct Detected",
            "severity": "Medium",
            "description": "Contract contains selfdestruct functionality which can be dangerous if unprotected."
        })
        
    # 3. Tx.origin
    if "tx.origin" in code:
        findings.append({
            "issue": "Use of tx.origin",
            "severity": "Medium",
            "description": "tx.origin used for authorization. Use msg.sender instead."
        })
        
    # 4. Floating Pragma
    if re.search(r'pragma solidity \^', code):
        findings.append({
            "issue": "Floating Pragma",
            "severity": "Low",
            "description": "Pragma version is not locked (^ detected)."
        })
        
    # 5. Missing Access Control
    if "function" in code and "public" in code and not any(x in code for x in ["onlyOwner", "require(msg.sender", "AccessControl"]):
        findings.append({
            "issue": "Possible Missing Access Control",
            "severity": "Medium",
            "description": "Public functions detected without obvious access control modifiers."
        })

    return findings

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scan.py <file.sol>")
        sys.exit(1)
        
    results = scan_contract(sys.argv[1])
    print(json.dumps(results, indent=2))
