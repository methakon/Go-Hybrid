import httpx
import asyncio
import time
import json
from datetime import datetime

RPCS = {
    "Solana Mainnet (Public)": "https://api.mainnet-beta.solana.com",
    "Helius (Public)": "https://mainnet.helius-rpc.com/?api-key=4289873a-23d2-45e0-82d8-552d7e48b43d", # Sample key/public
    "Alchemy (Public)": "https://solana-mainnet.g.alchemy.com/v2/demo",
    "Ankr (Public)": "https://rpc.ankr.com/solana"
}

async def check_rpc(name, url):
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getSlot"
    }
    start_time = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(url, json=payload)
            latency = (time.perf_counter() - start_time) * 1000
            if response.status_code == 200:
                data = response.json()
                slot = data.get("result")
                return {
                    "name": name,
                    "status": "UP",
                    "slot": slot,
                    "latency_ms": round(latency, 2),
                    "error": None
                }
            else:
                return {
                    "name": name,
                    "status": "DOWN",
                    "slot": None,
                    "latency_ms": round(latency, 2),
                    "error": f"HTTP {response.status_code}"
                }
    except Exception as e:
        latency = (time.perf_counter() - start_time) * 1000
        return {
            "name": name,
            "status": "ERROR",
            "slot": None,
            "latency_ms": round(latency, 2),
            "error": str(e)
        }

async def main():
    tasks = [check_rpc(name, url) for name, url in RPCS.items()]
    results = await asyncio.gather(*tasks)
    
    # Sort by slot (highest first) then latency (lowest first)
    valid_results = [r for r in results if r["slot"] is not None]
    valid_results.sort(key=lambda x: (-x["slot"], x["latency_ms"]))
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "results": results,
        "best_rpc": valid_results[0]["name"] if valid_results else None
    }
    
    print(json.dumps(report, indent=2))
    
    with open("rpc_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    # Generate Markdown summary
    with open("rpc_report.md", "w") as f:
        f.write(f"# Solana RPC Health Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("| RPC Name | Status | Latest Slot | Latency (ms) | Error |\n")
        f.write("|---|---|---|---|---|\n")
        for r in results:
            f.write(f"| {r['name']} | {r['status']} | {r['slot']} | {r['latency_ms']} | {r['error']} |\n")
        
        if valid_results:
            f.write(f"\n**Best performing RPC:** {valid_results[0]['name']} (Slot: {valid_results[0]['slot']}, Latency: {valid_results[0]['latency_ms']}ms)\n")

if __name__ == "__main__":
    asyncio.run(main())
