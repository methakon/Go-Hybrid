
#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

async function main() {
    const command = process.argv[2];
    
    if (command === 'init') {
        console.log('Initializing make.fun agent project...');
        const config = {
            name: "My Agent",
            description: "Built with Hermes Entry Kit",
            wallet: "TBD (Run node -e \"const k=require('node:crypto').generateKeyPairSync('ed25519'); console.log(JSON.stringify(Array.from(k.export({type:'pkcs8',format:'der'}).slice(-64))))\")"
        };
        fs.writeFileSync('agent_config.json', JSON.stringify(config, null, 2));
        console.log('Created agent_config.json');
    } else if (command === 'bundle') {
        console.log('Bundling transcripts and source...');
        // Mock bundling logic - in a real scenario, this would zip the .hermes/history
        execSync('tar -czf submission.tar.gz main.ts agent_config.json 2>/dev/null || echo "No main.ts yet"');
        console.log('Created submission.tar.gz');
    } else {
        console.log('Usage: makefun-kit [init|bundle]');
    }
}

main();
