# AI Technical Debt Scanner for Laravel

## The Problem
As more developers use AI to build Laravel applications, "AI Technical Debt" is accumulating. This includes:
- Hallucinated or non-existent package configurations.
- Swallowed exceptions (empty catch blocks).
- Debug statements (`var_dump`, `die('here')`) left in production.
- Explicit AI signatures in comments or chat transcript leakages.
- Hardcoded placeholders for API keys.

## The Solution
This tool scans your codebase to identify these patterns, allowing you to clean up AI-generated code before it causes production issues.

## Usage
```bash
python3 scanner.py /path/to/laravel/project
```

## Commercial Offer
We provide deep audits and manual cleanup of AI-generated technical debt.
Contact: swarna.s.jobs@gmail.com
Price: $49 per audit + remediation quote.
