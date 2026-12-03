const express = require('express');
const axios = require('axios');
const app = express();
app.use(express.json());

// Agentic-Adapter Service Prototype
// Maps clean agent tool calls to messy legacy endpoints

app.get('/.well-known/agent-tools', (req, res) => {
    // Self-documenting tool-call schemas for LLM discovery
    res.json({
        tools: [
            {
                name: "get_legacy_report",
                description: "Retrieves a report from the legacy system by ID",
                parameters: {
                    type: "object",
                    properties: {
                        reportId: { type: "string", description: "The alphanumeric report identifier" }
                    },
                    required: ["reportId"]
                }
            }
        ]
    });
});

app.post('/tools/get_legacy_report', async (req, res) => {
    const { reportId } = req.body;
    
    // Legacy mapping logic:
    // In a real scenario, this would handle old auth, complex query params, XML to JSON conversion, etc.
    try {
        // Mocking a legacy call
        const legacyResponse = {
            data: {
                REP_ID: reportId,
                TIMESTAMP_STR: new Date().toISOString(),
                VAL_AMT: "123.45",
                STATUS_CODE: "SUCCESS_PROCESSED"
            }
        };

        // Standardized output for the Agent
        res.json({
            id: reportId,
            status: "processed",
            amount: 123.45,
            processedAt: legacyResponse.data.TIMESTAMP_STR
        });
    } catch (error) {
        res.status(500).json({ error: "Legacy system unreachable" });
    }
});

const PORT = process.env.PORT || 8092;
app.listen(PORT, () => {
    console.log(`Agentic-Adapter running on port ${PORT}`);
});
