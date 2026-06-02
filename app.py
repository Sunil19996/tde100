import os
from flask import Flask, render_template, request
from dotenv import load_dotenv
from flask_socketio import SocketIO, emit

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret")
socketio = SocketIO(app, cors_allowed_origins="*")

MT5_LOGIN = os.getenv("MT5_LOGIN")
MT5_PASSWORD = os.getenv("MT5_PASSWORD")
MT5_SERVER = os.getenv("MT5_SERVER")
MT5_PATH = os.getenv("MT5_PATH")

try:
    import MetaTrader5 as mt5
except ImportError:
    mt5 = None


def init_mt5():
    if mt5 is None:
        return False, "MetaTrader5 package is not installed. Run `pip install MetaTrader5`."

    init_args = {}
    if MT5_PATH:
        init_args["path"] = MT5_PATH
    if MT5_LOGIN:
        init_args["login"] = int(MT5_LOGIN)
    if MT5_PASSWORD:
        init_args["password"] = MT5_PASSWORD
    if MT5_SERVER:
        init_args["server"] = MT5_SERVER

    if not mt5.initialize(**init_args):
        return False, f"MT5 initialize failed: {mt5.last_error()}"

    return True, None


def shutdown_mt5():
    if mt5 is not None:
        mt5.shutdown()


def get_account_info():
    connected, error = init_mt5()
    if not connected:
        return None, error

    info = mt5.account_info()
    if info is None:
        shutdown_mt5()
        return None, f"Failed to get account info: {mt5.last_error()}"

    account_info = info._asdict()
    shutdown_mt5()
    return account_info, None


def send_trade(symbol, order_type, volume, sl, tp, deviation, comment):
    connected, error = init_mt5()
    if not connected:
        return None, error

    symbol = symbol.upper().strip()

    if not mt5.symbol_select(symbol, True):
        shutdown_mt5()
        return None, f"Symbol {symbol} is not available or could not be selected."

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        shutdown_mt5()
        return None, f"Could not get tick data for {symbol}."

    price = float(tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "sl": float(sl) if sl else 0.0,
        "tp": float(tp) if tp else 0.0,
        "deviation": int(deviation),
        "magic": 20240601,
        "comment": comment or "MT5 web replicate",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    result = mt5.order_send(request)
    shutdown_mt5()

    if result is None:
        return None, "Order send returned no result."

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        return None, f"Trade failed: {result.retcode} - {result.comment}"

    return result, None


@app.route("/")
def index():
    return render_template(
        "index.html",
        mt5_path=MT5_PATH,
        mt5_server=MT5_SERVER,
        mt5_login=MT5_LOGIN,
        host_url=request.host_url,
    )


@socketio.on("connect")
def handle_connect():
    account_info, account_error = get_account_info()
    emit("account_status", {"info": account_info, "error": account_error})


@socketio.on("replicate_trade")
def handle_replicate_trade(data):
    symbol = data.get("symbol", "").strip()
    direction = data.get("direction", "buy")
    volume = data.get("volume", "0.01")
    sl = data.get("sl", "0")
    tp = data.get("tp", "0")
    comment = data.get("comment", "")
    deviation = data.get("deviation", "20")

    if not symbol:
        emit("trade_result", {"success": False, "message": "Symbol is required."})
        return

    order_type = mt5.ORDER_TYPE_BUY if direction == "buy" else mt5.ORDER_TYPE_SELL
    result, error = send_trade(symbol, order_type, volume, sl, tp, deviation, comment)

    if error:
        emit("trade_result", {"success": False, "message": error})
    else:
        emit(
            "trade_result",
            {
                "success": True,
                "message": f"Trade placed successfully: ticket={result.order}",
                "trade": {
                    "symbol": symbol,
                    "direction": direction,
                    "volume": volume,
                    "sl": sl,
                    "tp": tp,
                    "comment": comment,
                },
            },
        )


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
