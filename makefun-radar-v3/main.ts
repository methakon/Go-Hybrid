import fs from 'fs';
import path from 'path';

// Snapshot is provided at /input/snapshot.json in the sandbox
// Output must go to /output/

async function run() {
    const inputPath = '/input/snapshot.json';
    const outputPath = '/output';
    
    if (!fs.existsSync(outputPath)) fs.mkdirSync(outputPath);

    // 1. Read snapshot
    const snapshot = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
    
    // 2. Filter for no-token protocols (simplified logic for the radar)
    // Protocols with no 'token' field and not wrapped
    const radar = snapshot.filter((p: any) => !p.token && !p.name.toLowerCase().includes('wrapped'));
    
    // 3. Rank by implied value (using TVL as proxy)
    radar.sort((a: any, b: any) => (b.tvl || 0) - (a.tvl || 0));
    
    // 4. Generate board.json (top 200)
    const board = radar.slice(0, 200).map((p: any) => ({
        name: p.name,
        slug: p.slug,
        impliedValue: (p.tvl || 0) * 0.1, // 10% of TVL as implied airdrop/token value
        farmPlan: [
            { step: `Bridge at least $1000 to ${p.name} protocol`, duration: "10 mins" },
            { step: `Provide liquidity for at least 30 days`, duration: "30 days" },
            { step: `Interact with at least 3 unique contracts on ${p.name}`, duration: "5 mins" }
        ]
    }));
    
    fs.writeFileSync(path.join(outputPath, 'board.json'), JSON.stringify(board, null, 2));
    
    // 5. Create dashboard (static HTML)
    const html = `
    <!DOCTYPE html>
    <html>
    <head><title>Hermes Token Radar v3</title><style>body{font-family:sans-serif;background:#111;color:#eee}table{width:100%;border-collapse:collapse}th,td{padding:8px;border:1px solid #333;text-align:left}tr:hover{background:#222}</style></head>
    <body>
        <h1>Hermes Token Radar</h1>
        <table>
            <thead><tr><th>Rank</th><th>Name</th><th>Implied Value</th><th>Farm Plan</th></tr></thead>
            <tbody>
                ${board.slice(0, 100).map((p, i) => `
                <tr>
                    <td>${i+1}</td>
                    <td><b>${p.name}</b></td>
                    <td>$${p.impliedValue.toLocaleString()}</td>
                    <td>${p.farmPlan[0].step}...</td>
                </tr>`).join('')}
            </tbody>
        </table>
    </body>
    </html>`;
    fs.writeFileSync(path.join(outputPath, 'index.html'), html);
    
    // 6. Dossier (required by vendor/makefun-board.ts)
    const dossier = {
        title: "Hermes Token Radar v3",
        description: "Value-ranked pre-token board with TVL-weighted multiples and costed farm plans.",
        version: "3.0.0",
        stats: { protocols: radar.length, ranked: board.length }
    };
    fs.writeFileSync(path.join(outputPath, 'dossier.json'), JSON.stringify(dossier, null, 2));

    console.log("Radar data generated successfully.");
}

run().catch(console.error);