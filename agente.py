import hmac
import json
import os
import platform
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import psutil

HOST = "0.0.0.0"
PORTA = 5000
TOKEN = os.environ.get("SYSTEM_MONITOR_TOKEN", "enzo2004")

RAIZ_DISCO = os.path.abspath(os.sep)
_LOCK = threading.Lock()


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def coletar_metricas():
    with _LOCK:
        cpu = psutil.cpu_percent(interval=0.2)
    mem = psutil.virtual_memory()
    disco = psutil.disk_usage(RAIZ_DISCO)
    return {
        "nome": platform.node(),
        "sistema": f"{platform.system()} {platform.release()}",
        "uptime": int(time.time() - psutil.boot_time()),
        "cpu": round(float(cpu), 1),
        "ram": round(float(mem.percent), 1),
        "mem_used": int(mem.used),
        "mem_total": int(mem.total),
        "disco": round(float(disco.percent), 1),
        "disco_used": int(disco.used),
        "disco_total": int(disco.total),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _responder_json(self, status, payload):
        corpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        caminho = self.path.split("?", 1)[0]
        if caminho != "/dados":
            self._responder_json(404, {"erro": "Rota não encontrada"})
            return

        token_recebido = self.headers.get("X-Token", "")
        if not TOKEN or not hmac.compare_digest(
            token_recebido.encode("utf-8"), TOKEN.encode("utf-8")
        ):
            self._responder_json(401, {"erro": "Token inválido"})
            return

        try:
            self._responder_json(200, coletar_metricas())
        except Exception as erro:
            self._responder_json(500, {"erro": str(erro)})


def main():
    if not TOKEN or TOKEN == "troque-por-sua-senha-aqui":
        print("AVISO: Altere a variável TOKEN no topo do agente.py para a mesma senha do secrets.toml!")

    psutil.cpu_percent(interval=None)
    servidor = ThreadingHTTPServer((HOST, PORTA), Handler)
    ip = ip_local()
    print("==============================================")
    print("  System Monitor - Agente Remoto Ativo")
    print(f"  Computador : {platform.node()}")
    print(f"  IP na rede : {ip}")
    print(f"  Porta      : {PORTA}")
    print(f"  Endpoint   : http://{ip}:{PORTA}/dados")
    print("  Pressione Ctrl + C para encerrar.")
    print("==============================================")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando agente...")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
