
const readline = require('readline');

async function solve() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    const lines = [];
    for await (const line of rl) {
        lines.push(line.trim());
    }

    const totalLines = lines.length;
    const distinctLines = new Set(lines).size;

    if (lines.length === 0) {
        console.log(`0\n0\n\n0`);
        return;
    }

    const lineCounts = {};
    for (const line of lines) {
        lineCounts[line] = (lineCounts[line] || 0) + 1;
    }

    let mostRepeatedLine = '';
    let maxCount = 0;
    let tiedLines = [];

    for (const line in lineCounts) {
        if (lineCounts[line] > maxCount) {
            maxCount = lineCounts[line];
            mostRepeatedLine = line;
            tiedLines = [line];
        } else if (lineCounts[line] === maxCount) {
            tiedLines.push(line);
        }
    }

    // Handle ties for most repeated line by choosing the smallest in byte order
    if (tiedLines.length > 1) {
        tiedLines.sort();
        mostRepeatedLine = tiedLines[0];
    }

    console.log(`${totalLines}\n${distinctLines}\n${mostRepeatedLine}\n${maxCount}`);
}

solve();
