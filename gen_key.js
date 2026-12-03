
const crypto = require('node:crypto');
const { publicKey, privateKey } = crypto.generateKeyPairSync('ed25519');
const seed = privateKey.export({type:'pkcs8', format:'der'}).slice(16, 48);
const pub = publicKey.export({type:'spki', format:'der'}).slice(12, 44);
const secretKey = Buffer.concat([seed, pub]);
process.stdout.write(JSON.stringify(Array.from(secretKey)));
