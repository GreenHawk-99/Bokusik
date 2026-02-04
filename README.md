# Bokusik 🎵

Bokusik is a simple, lightweight tool that bridges your YouTube and YouTube Music activity to your Discord profile using Discord's "Rich Presence". It consists of a small browser extension and a local "companion" app.

## How it Works

1.  **The Browser Extension:** Watches what you're listening to on YouTube or YouTube Music.
2.  **The Companion App:** A small server running on your computer that receives info from the extension and tells Discord to update your status.

---

## Prerequisites (Setup for first-time use)

### 1. Discord Application (Developer Side)
To show up on Discord, the app needs its own "identity" on Discord's system.
1.  Go to the [Discord Developer Portal](https://discord.com/developers/applications).
2.  Click **"New Application"** and give it a name (e.g., "Bokusik").
3.  On the **General Information** page, copy your **Client ID**.
4.  *(Optional)* Go to **Rich Presence -> Art Assets**:
    - Upload an image (like a YouTube logo).
    - Give it the name `youtube`. This is what will show up as the big icon in your status.

### 2. Configuration
The app needs to know which Discord Application to talk to.
1. Create a file named `.env` in the project root (the same folder as `run.py`).
2. Add the following line to the file, replacing `YOUR_ID` with the Client ID you copied:
   ```text
   DISCORD_CLIENT_ID=YOUR_ID
   ```

---

## Installation Guide

### For Everyone (Non-Developers)

#### 1. Start the Companion App
This app must be running for your Discord status to update.
1. Make sure you have [Python](https://www.python.org/downloads/) installed.
2. Open a terminal (Command Prompt or PowerShell on Windows).
3. Navigate to the project folder.
4. Install the necessary "parts" (dependencies):
   ```bash
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python run.py
   ```
   *Keep this window open while you want your status to update!*

#### 2. Install the Browser Extension
1. Open Google Chrome, Microsoft Edge, or any Chromium-based browser.
2. Go to `chrome://extensions/`.
3. Turn on **Developer mode** (usually a toggle in the top right).
4. Click **Load unpacked**.
5. Select the `extension` folder from inside the Bokusik project folder.

---

## Usage

1.  Open **Discord** on your desktop.
2.  Run the **Companion App** (`python run.py`).
3.  Open **YouTube** or **YouTube Music** and play something!
4.  Check your Discord profile—you should see your music playing!

---

## Troubleshooting

-   **"Status not showing":**
    -   Is Discord running on your computer? (Web Discord doesn't work for this).
    -   Is your status set to "Invisible"? Change it to "Online".
    -   Did you put the correct `DISCORD_CLIENT_ID` in your `.env` file?
-   **"Connection Error" in extension console:**
    -   Make sure the `run.py` script is still running in your terminal.
-   **"Port 5000 is in use":**
    -   Another app is using the same connection point. Try closing other development tools or restarting your computer.

---

## For Developers

### API Endpoints
- `POST /api/music`: Updates the Discord presence.
    - **Payload Fields:**
        - `song` (string, required): Title of the track.
        - `artist` (string): Name of the artist.
        - `url` (string): Link to the track on YouTube.
        - `paused` (boolean): Whether playback is currently paused.
        - `position_ms` (integer): Current playback position in milliseconds.
        - `duration_ms` (integer): Total track length in milliseconds.
        - `timestamp` (integer, legacy): Used as `position_ms` if provided and small.
- `GET /auth/health`: Returns 200 OK if the server is alive.
- `GET /auth/version`: Returns the current version of Bokusik.

### Discord Rich Presence Notes
- **Timestamps:** Bokusik calculates `start` and `end` times based on `position_ms` and `duration_ms` so Discord shows a real-time progress bar.
- **Buttons:** A "Listen on YouTube" button is added if a valid `http(s)` URL is provided. Discord limits activities to a maximum of 2 buttons.
- **Assets:** The app uses the `youtube` asset key for the large image. You must upload an image with this key in your Discord Developer Portal for it to appear.
- **Requirements:** Discord Rich Presence requires the **Discord Desktop App** to be running on the same machine. It does not work with Discord in a web browser.
- **Loop Detection:** If the same track is played again or seeked backwards, the timer will automatically reset.

### Project Structure
- `bokusik/`: Main Python package (Flask server).
- `extension/`: Chrome extension source code.
- `run.py`: Entry point for the server.

### Testing
Run tests using pytest:
```bash
python -m pytest
```

---

## Change log

| Version | Changes                                                                                                                              |
|--------:|:-------------------------------------------------------------------------------------------------------------------------------------|
|   0.1.0 | Initialisation                                                                                                                       |
|   0.2.0 | Project stabilization: Single entrypoint (run.py), corrected Discord RPC mechanism, fixed Auth routes, and configuration hygiene.    |
|   1.0.0 | Roadmap Implementation: Added Discord RPC service, robust API validation, Chromium extension MVP, and local-only security hardening. |
