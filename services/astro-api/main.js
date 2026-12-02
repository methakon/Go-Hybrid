
const express = require('express');
const app = express();
const port = process.env.PORT || 3005;

// Mock astro logic for now (later integrate with pyswisseph via child_process or a wrapper)
app.get('/chart', (req, res) => {
    const { dob, tob, lat, lon } = req.query;
    if (!dob || !tob || !lat || !lon) {
        return res.status(400).json({ error: 'Missing birth details' });
    }
    // TODO: Call python script using pyswisseph
    res.json({
        message: 'Vedic Chart API (Alpha)',
        details: { dob, tob, lat, lon },
        lagna: 'Virgo',
        moon_sign: 'Aries',
        nakshatra: 'Bharani'
    });
});

app.listen(port, () => {
    console.log(`Astro-API listening at http://localhost:${port}`);
});
