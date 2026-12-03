# Contract-Guardian

## Purpose
Fast static security auditing for Solidity smart contracts. Designed for speed and "Pulse" checks during development.

## Checks
- **Reentrancy**: Unprotected low-level calls.
- **Access Control**: Missing modifiers on public state-changing functions.
- **Authorization**: Improper use of `tx.origin`.
- **Integrity**: Floating pragmas and dangerous `selfdestruct`.

## Usage
```bash
python3 scan.py my_contract.sol
```

## Monetization
- Static Pulse Audit: $25 (JSON/Markdown report).
- Deep Audit (Manual + Slither): $499+ (Hand-written report).
