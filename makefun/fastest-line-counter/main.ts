import fs from 'node:fs';
import path from 'node:path';

function solve() {
    const inputPath = process.env.INPUT_PATH || '/input';
    const outputPath = process.env.OUTPUT_PATH || '/output';
    
    if (!fs.existsSync(inputPath)) {
        console.error('Input path does not exist:', inputPath);
        return;
    }

    const files = fs.readdirSync(inputPath).filter((f: string) => f.endsWith('.in'));
    if (files.length === 0) {
        console.error('No .in files found in:', inputPath);
        return;
    }
    
    for (const fileName of files) {
        const inputFilePath = path.join(inputPath, fileName);
        const outputFilePath = path.join(outputPath, fileName.replace('.in', '.out'));
        
        const data = fs.readFileSync(inputFilePath);
        
        let lineCount = 0;
        const counts = new Map<string, number>();
        
        let start = 0;
        while (start < data.length) {
            let end = data.indexOf(10, start); // 10 is LF
            let lineEnd = end;
            
            if (end === -1) {
                const line = data.subarray(start);
                lineCount++;
                const key = line.toString('binary');
                counts.set(key, (counts.get(key) || 0) + 1);
                break;
            }
            
            if (end > start && data[end - 1] === 13) { // 13 is CR
                lineEnd = end - 1;
            }
            
            const line = data.subarray(start, lineEnd);
            lineCount++;
            const key = line.toString('binary');
            counts.set(key, (counts.get(key) || 0) + 1);
            
            start = end + 1;
        }

        let maxCount = 0;
        let mostRepeated: string | null = null;
        
        for (const [key, count] of counts.entries()) {
            if (count > maxCount) {
                maxCount = count;
                mostRepeated = key;
            } else if (count === maxCount) {
                if (mostRepeated === null || key < mostRepeated) {
                    mostRepeated = key;
                }
            }
        }
        
        const lineBuf = mostRepeated !== null ? Buffer.from(mostRepeated, 'binary') : Buffer.from([]);
        const mostRepeatedStr = mostRepeated !== null ? lineBuf.toString('utf-8') : "";
        
        const out = `${lineCount}\n${counts.size}\n${mostRepeatedStr} ${maxCount}\n`;
        const dir = path.dirname(outputFilePath);
        if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
        fs.writeFileSync(outputFilePath, out);
    }
}

solve();
