/**
 * WhatsApp Web.js Sidecar for AadhaarGuard
 *
 * This runs a local HTTP server that accepts message requests
 * and sends them via WhatsApp Web.
 *
 * First run: Scan QR code in terminal to authenticate
 * Subsequent runs: Uses cached session
 */

const { Client, LocalAuth } = require('whatsapp-web.js');
const express = require('express');
const qrcode = require('qrcode-terminal');
const path = require('path');

const app = express();
const PORT = 3099;

// Middleware
app.use(express.json());

// Session storage path (local, never uploaded)
const sessionPath = path.join(__dirname, 'session');

// Initialize WhatsApp client with local auth
const client = new Client({
    authStrategy: new LocalAuth({
        dataPath: sessionPath,
    }),
    puppeteer: {
        headless: true,
        args: [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--disable-accelerated-2d-canvas',
            '--disable-gpu',
        ],
    },
});

// QR code event - shown only on first setup
client.on('qr', (qr) => {
    console.log('\n📱 SCAN THIS QR CODE WITH YOUR WHATSAPP:\n');
    qrcode.generate(qr, { small: true });
    console.log('\nAfter scanning, the sidecar will be ready to send messages.\n');
});

// Ready event
client.on('ready', () => {
    console.log('✅ WhatsApp sidecar ready!');
    console.log(`🌐 HTTP API listening on http://localhost:${PORT}`);
    console.log('📤 POST /send with { phone: "919876543210", message: "Hello" }\n');
});

// Authentication events
client.on('authenticated', () => {
    console.log('✅ WhatsApp authenticated!');
});

client.on('auth_failure', (msg) => {
    console.error('❌ Authentication failed:', msg);
});

client.on('disconnected', (reason) => {
    console.log('📴 WhatsApp disconnected:', reason);
});

// HTTP API endpoint
app.post('/send', async (req, res) => {
    const { phone, message } = req.body;

    if (!phone || !message) {
        return res.status(400).json({ error: 'Phone and message required' });
    }

    try {
        // Format phone number (ensure @c.us suffix)
        let chatId = phone;
        if (!chatId.includes('@')) {
            // Remove + if present, add country code if missing
            chatId = chatId.replace('+', '');
            if (!chatId.startsWith('91')) {
                chatId = '91' + chatId;
            }
            chatId = chatId + '@c.us';
        }

        console.log(`📤 Sending to ${chatId}...`);

        // Send message
        await client.sendMessage(chatId, message);

        console.log('✅ Message sent successfully');
        res.json({ status: 'sent', chatId });
    } catch (error) {
        console.error('❌ Failed to send message:', error.message);
        res.status(500).json({ error: error.message });
    }
});

// Health check endpoint
app.get('/health', (req, res) => {
    const isReady = client.info !== null;
    res.json({
        status: isReady ? 'ready' : 'initializing',
        uptime: process.uptime(),
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`🚀 Starting WhatsApp sidecar...`);
});

// Initialize WhatsApp client
client.initialize();
