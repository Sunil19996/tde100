# MT5 Trade Replicator Webapp

A lightweight Flask webapp to replicate trade signals to a MetaTrader 5 demo account.

## What it does
- Connects to your MT5 demo account
- Shows basic account connection status
- Sends market orders for Buy/Sell symbols

## Setup
1. Install Python 3.10+.
2. Install MetaTrader 5 and make sure the terminal can run on your machine.
3. Create a `.env` file from the example and set your MT5 credentials.

```bash
cp .env.example .env
```

4. Edit `.env` and enter your account details.
5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the app:

```bash
python app.py
```

7. Open `http://localhost:5000` in your browser.

## Configuration
Set values in `.env`:

- `MT5_LOGIN` — your demo login
- `MT5_PASSWORD` — your demo password
- `MT5_SERVER` — VantageInternational-Demo
- `MT5_PATH` — path to the MT5 terminal executable
- `FLASK_SECRET_KEY` — a random secret for Flask session security

## Important note
This app connects to MetaTrader 5 through the local `MetaTrader5` Python package. You must have MT5 installed and accessible from the machine that runs this webapp.

## Websocket-based UI
The client and server now communicate over websocket. The mobile browser form uses a websocket event named `replicate_trade` so trades are sent without a standard HTTP POST.

## Server deployment
MetaTrader 5 only works on a Windows host, so deploy this app to a Windows server or VPS rather than a Linux-only environment.

Steps:
1. Provision a Windows server or VPS.
2. Install Python 3.10+ on that server.
3. Install MetaTrader 5 and log in to `VantageInternational-Demo` at least once.
4. Clone your Git repository on the server:
   ```bash
git clone <your-repo-url>
cd <repo-folder>
```
5. Copy `.env.example` to `.env` and fill in your MT5 credentials.
6. Install dependencies:
   ```bash
pip install -r requirements.txt
```
7. Run the app:
   ```bash
python app.py
```
8. Open the web UI in a browser using the server address and port `5000`.

## Mobile use
To use the app from your mobile phone:
- Run the server on a Windows machine that has MT5 installed.
- Open the app in a phone browser using the server's IP address, for example: `http://192.168.1.10:5000`.
- The page connects via websocket and sends trade commands directly over the socket.

> You cannot deploy this app successfully to most Linux-only Git hosting platforms because the `MetaTrader5` package requires a Windows MT5 terminal.

## Security
Do not commit your real account credentials to version control. Keep `.env` private.
