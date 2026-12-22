# NEXUS AI Smart Home — Vercel Hosting Guide

This folder is ready to deploy directly to **Vercel** (zero build step, zero npm dependencies).

## What Was Updated for Vercel
- Replaced hardcoded `http://localhost:8080/api` calls with relative `/api` (configurable in **Settings**).
- Added Vercel Node.js serverless endpoints under `api/` (`devices.js`, `device-command.js`, `events.js`) and routing/security headers in `vercel.json`.
- Enabled `Permissions-Policy: camera=(self), serial=(self)` so **both Webcam AI gestures and Arduino USB (Web Serial)** work on your HTTPS `*.vercel.app` site in Google Chrome / Edge.
- Added browser `localStorage` persistence so recorded gestures, analytics charts, and AI Insights stay saved across refreshes (since Vercel Functions are stateless).
- Connected live chart updates (`pushAnalyticsLiveUpdate`) inside `recordEvent()`, fixed manual toggle stat counting, and added **Arduino Disconnect** support.

---

## Option 1: Deploy via GitHub (Easiest)
1. Create a new GitHub repository and upload **all files inside `nexus-ai-vercel/`** (`index.html`, `vercel.json`, `package.json`, `api/`, `hardware-optional/`).
2. Go to [vercel.com/new](https://vercel.com/new) and import that GitHub repository.
3. Leave all settings at default (**Framework Preset: Other**, no build command, no output directory).
4. Click **Deploy** — your live HTTPS URL will be ready in seconds!

## Option 2: Deploy via Vercel CLI (Mac or Windows Terminal)
```bash
npm install -g vercel
cd nexus-ai-vercel
vercel --prod
```

---

## Using Arduino Hardware with Your Vercel Site
1. Upload `hardware-optional/arduino_smart_home.ino` to your Arduino (`9600` baud) and **close Arduino IDE Serial Monitor**.
2. Open your live `https://<your-project>.vercel.app` link in **Google Chrome** or **Microsoft Edge**.
3. Allow webcam access, click **🔌 Connect Arduino (USB)**, pick your COM/USB port, and control your LED (Pin 8) and DC Motor (Pin 9) directly from the hosted site!

## Note About Other Project Folders
The original Java Spring Boot (`backend-springboot/`) and Python OpenCV desktop script (`ai-python/`) do **not** run on Vercel. Everything needed for the live web dashboard (3D Villa, MediaPipe webcam AI, Analytics Pro, Arduino USB) runs directly in the browser on Vercel.

For multi-device/cloud database persistence later, you can attach Neon Postgres or Upstash Redis from the Vercel Marketplace and update the handlers in `api/`.
