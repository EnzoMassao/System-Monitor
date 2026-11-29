import streamlit as st
import psutil
import socket
import subprocess
import time
import datetime
import platform
import smtplib
import json
import os
import re
import sys
import html
import hmac
import sqlite3
import ipaddress
import threading
import tomllib
import requests
from concurrent.futures import ThreadPoolExecutor
from email.message import EmailMessage
import pandas as pd

st.set_page_config(
    page_title="System Monitor",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# ESTILO (CSS — MINIMALISTA E SOBRIO)
# ---------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Puxa o conteúdo da barra lateral e do painel para o topo */
    [data-testid="stSidebarHeader"] {
        height: 1rem !important;
        min-height: 1rem !important;
        padding: 0.4rem 1rem 0 1rem !important;
    }
    [data-testid="stSidebarUserContent"] {
        padding-top: 0.25rem !important;
    }
    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1400px;
    }

    /* Botão Home da Marca no topo da Sidebar (sem caixa nem degradê) */
    .st-key-btn_home_brand button {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
        min-height: 0 !important;
        justify-content: flex-start !important;
        text-align: left !important;
    }
    .st-key-btn_home_brand button:hover {
        background: transparent !important;
        opacity: 0.8;
    }
    .st-key-btn_home_brand button p {
        font-size: 1.32rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
        color: #F1F5F9 !important;
        margin: 0 !important;
    }
    .marca-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin: -0.25rem 0 0.85rem 0;
    }

    /* Botões discretos (sem cores neon) */
    button[kind="primary"] {
        background-color: #243242 !important;
        border: 1px solid #384D66 !important;
        color: #F1F5F9 !important;
        font-weight: 500 !important;
        border-radius: 8px !important;
    }
    button[kind="primary"]:hover {
        background-color: #2D3E52 !important;
        border-color: #4A6585 !important;
    }
    button[kind="secondary"] {
        background-color: #151A23 !important;
        border: 1px solid #232B38 !important;
        color: #CBD5E1 !important;
        font-weight: 500 !important;
        border-radius: 8px !important;
    }
    button[kind="secondary"]:hover {
        background-color: #1B222E !important;
        border-color: #333F52 !important;
    }

    /* Alertas da sidebar mais sutis */
    [data-testid="stSidebar"] [data-testid="stAlert"] {
        background-color: #141922 !important;
        border: 1px solid #232B38 !important;
        color: #94A3B8 !important;
        padding: 0.55rem 0.75rem !important;
        border-radius: 8px !important;
    }
    [data-testid="stSidebar"] [data-testid="stAlert"] p {
        font-size: 0.82rem !important;
    }

    /* Cabeçalho Principal Minimalista */
    .hero {
        background: #121721;
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 12px;
        padding: 1.15rem 1.5rem;
        color: #F1F5F9;
        margin-bottom: 1.15rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.85rem;
    }
    .hero-left h1 {
        margin: 0;
        padding: 0;
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #F8FAFC;
    }
    .hero-left p {
        margin: 0.2rem 0 0;
        font-size: 0.86rem;
        color: #94A3B8;
    }
    .hero-pills {
        display: flex;
        gap: 0.45rem;
        flex-wrap: wrap;
        align-items: center;
    }
    .hero-pill {
        background: #181F2C;
        border: 1px solid rgba(148, 163, 184, 0.14);
        padding: 0.3rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 500;
        color: #CBD5E1;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
    }

    /* Cards Base */
    .card {
        background: #121721;
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 12px;
        padding: 1rem 1.15rem;
        height: 100%;
    }

    /* KPI Cards */
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.3rem;
    }
    .kpi-titulo {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
    }
    .kpi-valor {
        font-size: 1.8rem;
        font-weight: 700;
        line-height: 1.15;
        letter-spacing: -0.02em;
        color: #F1F5F9;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 0.28rem;
    }

    /* Recurso Cards */
    .r-topo { display: flex; justify-content: space-between; align-items: center; }
    .r-titulo { font-weight: 600; font-size: 0.9rem; color: #E2E8F0; }
    .r-valor { font-size: 2.1rem; font-weight: 700; line-height: 1.1; margin-top: 0.4rem; letter-spacing: -0.02em; }
    .r-valor span { font-size: 1rem; opacity: 0.55; margin-left: 2px; }
    .r-detalhe { font-size: 0.78rem; color: #94A3B8; margin-top: 0.15rem; }

    /* Barras de Progresso */
    .barra {
        height: 6px;
        background: rgba(148, 163, 184, 0.12);
        border-radius: 999px;
        overflow: hidden;
        margin: 0.6rem 0 0.45rem;
    }
    .barra > div {
        height: 100%;
        border-radius: 999px;
        transition: width 0.45s ease;
    }
    .barra.pequena { height: 5px; margin: 0.25rem 0 0.55rem; }
    .mini-top { display: flex; justify-content: space-between; font-size: 0.8rem; color: #CBD5E1; }

    /* Badges & Status */
    .badge {
        font-size: 0.73rem;
        font-weight: 600;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        white-space: nowrap;
        display: inline-flex;
        align-items: center;
    }
    .dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 6px; }
    .dot.on { background: #3B9E75; }
    .dot.off { background: #C95454; }
    .dot.wait { background: #64748B; }

    /* Alertas */
    .alerta-card {
        background: #121721;
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        margin-bottom: 0.5rem;
    }
    .alerta-titulo { font-size: 0.94rem; font-weight: 600; margin-bottom: 0.18rem; }
    .alerta-meta { font-size: 0.8rem; color: #94A3B8; }

    /* Dispositivos */
    .disp-nome { font-size: 1rem; font-weight: 600; color: #F1F5F9; }
    .disp-sub { font-size: 0.77rem; color: #64748B; margin-top: 0.1rem; }
    .chip {
        display: inline-block;
        padding: 0.24rem 0.7rem;
        border-radius: 999px;
        background: #141922;
        border: 1px solid rgba(148, 163, 184, 0.14);
        font-size: 0.78rem;
        color: #CBD5E1;
        margin: 0 0.35rem 0.55rem 0;
    }

    .row-cell-label {
        font-size: 0.68rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748B;
        margin-bottom: 0.15rem;
    }
    .row-ip {
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.88rem;
        font-weight: 500;
        color: #CBD5E1;
    }
    .ping-pill {
        display: inline-flex;
        align-items: center;
        padding: 0.22rem 0.65rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.84rem;
    }

    /* Títulos de Seção */
    .sec-header {
        font-size: 1rem;
        font-weight: 600;
        color: #E2E8F0;
        margin: 0.3rem 0 0.65rem;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px !important;
        border-color: rgba(148, 163, 184, 0.12) !important;
        background: #121721 !important;
    }

    /* Abas limpas */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        padding: 0.5rem 0.95rem !important;
    }

    .st-key-voltar button {
        border-radius: 8px !important;
        padding: 0.35rem 1.1rem !important;
        font-weight: 500 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# CONSTANTES
# ---------------------------------------------------------------
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_DISP = os.path.join(PASTA, "dispositivos.json")
ARQ_CONFIG = os.path.join(PASTA, "config_alertas.json")
ARQ_BANCO = os.path.join(PASTA, "monitor.db")
ARQ_SEGREDOS = os.path.join(PASTA, ".streamlit", "secrets.toml")

RAIZ_DISCO = os.path.abspath(os.sep)
ROTULO_DISCO = f"Armazenamento ({RAIZ_DISCO.rstrip(chr(92)).rstrip('/') or '/'})"
DIAS_HISTORICO = 7
ID_LOCAL = "__local__"

TIPOS = [
    "Computador",
    "Notebook",
    "Celular",
    "Servidor",
    "Impressora",
    "Roteador/Switch",
    "Outro",
]

# Paleta dessaturada / sóbria
COR = {"normal": "#3B9E75", "atencao": "#C98A3E", "critico": "#C95454"}
ROTULO = {"normal": "Normal", "atencao": "Atenção", "critico": "Crítico"}

PERIODOS = {
    "15 min": 900,
    "1 hora": 3600,
    "6 horas": 21600,
    "24 horas": 86400,
    "7 dias": 604800,
}

CONFIG_PADRAO = {
    "intervalo": 5,
    "lim_atencao": 70,
    "lim_critico": 90,
    "email_ativo": False,
    "destinatarios": "",
    "telegram_ativo": False,
    "telegram_chat_id": "",
    "persistencia": 2,
    "lembrete_min": 30,
    "avisar_normalizou": True,
    "alertar_offline": False,
    "alertar_internet": True,
}


# ---------------------------------------------------------------
# ARQUIVOS: CONFIGURAÇÃO, APARELHOS E SEGREDOS
# ---------------------------------------------------------------
def salvar_json(caminho, dados):
    """Grava em um arquivo temporário e troca, para nunca ficar um arquivo pela metade."""
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(tmp, caminho)


def carregar_config():
    try:
        with open(ARQ_CONFIG, "r", encoding="utf-8") as f:
            cfg = {**CONFIG_PADRAO, **json.load(f)}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        cfg = dict(CONFIG_PADRAO)
    for campo in ("intervalo", "lim_atencao", "lim_critico", "persistencia", "lembrete_min"):
        try:
            cfg[campo] = int(cfg[campo])
        except (TypeError, ValueError):
            cfg[campo] = CONFIG_PADRAO[campo]
    cfg["intervalo"] = min(max(cfg["intervalo"], 2), 30)
    cfg["lim_atencao"] = min(max(cfg["lim_atencao"], 40), 95)
    cfg["lim_critico"] = min(max(cfg["lim_critico"], 50), 100)
    if cfg["lim_critico"] <= cfg["lim_atencao"]:
        cfg["lim_atencao"] = CONFIG_PADRAO["lim_atencao"]
        cfg["lim_critico"] = CONFIG_PADRAO["lim_critico"]
    cfg["persistencia"] = min(max(cfg["persistencia"], 1), 5)
    cfg["lembrete_min"] = min(max(cfg["lembrete_min"], 0), 240)
    return cfg


def salvar_config(cfg):
    salvar_json(ARQ_CONFIG, cfg)


def carregar_dispositivos():
    try:
        with open(ARQ_DISP, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return [d for d in dados if isinstance(d, dict) and d.get("nome") and d.get("ip")]
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def salvar_dispositivos(lista):
    salvar_json(ARQ_DISP, lista)


def segredos():
    """Lê .streamlit/secrets.toml (senhas ficam fora do código)."""
    try:
        with open(ARQ_SEGREDOS, "rb") as f:
            return tomllib.load(f)
    except (FileNotFoundError, tomllib.TOMLDecodeError, OSError):
        return {}


def segredo(secao, chave):
    valor = segredos().get(secao, {})
    return str(valor.get(chave, "") or "") if isinstance(valor, dict) else ""


def ip_valido(texto):
    try:
        ipaddress.IPv4Address(texto)
        return True
    except ValueError:
        return False


def e(texto):
    """Escapa texto antes de colocar em HTML."""
    return html.escape(str(texto))


def gb(bytes_):
    return f"{(bytes_ or 0) / (1024 ** 3):.1f}"


def fmt_data(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%d/%m/%Y %H:%M:%S")


def fmt_duracao(segundos):
    segundos = int(segundos or 0)
    dias, resto = divmod(segundos, 86400)
    horas, resto = divmod(resto, 3600)
    minutos = resto // 60
    if dias:
        return f"{dias}d {horas}h"
    return f"{horas}h {minutos}min"


# ---------------------------------------------------------------
# BANCO DE DADOS (COM AUTO-RECUPERAÇÃO PARA ONEDRIVE)
# ---------------------------------------------------------------
_BANCO_INICIADO = False


def _garantir_tabelas(con):
    global _BANCO_INICIADO
    if _BANCO_INICIADO:
        return
    con.execute("PRAGMA busy_timeout=15000")
    con.execute("PRAGMA journal_mode=DELETE")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("CREATE TABLE IF NOT EXISTS eventos (ts REAL, aparelho TEXT, texto TEXT)")
    con.execute(
        "CREATE TABLE IF NOT EXISTS medicoes "
        "(ts REAL, aparelho TEXT, cpu REAL, ram REAL, disco REAL, down REAL, up REAL)"
    )
    con.execute("CREATE INDEX IF NOT EXISTS idx_med ON medicoes (aparelho, ts)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_ev ON eventos (ts)")
    con.commit()
    _BANCO_INICIADO = True


def executar(sql, parametros=()):
    global _BANCO_INICIADO
    for tentativa in range(2):
        con = sqlite3.connect(ARQ_BANCO, timeout=15)
        try:
            _garantir_tabelas(con)
            con.execute(sql, parametros)
            con.commit()
            return
        except sqlite3.OperationalError:
            _BANCO_INICIADO = False
            if tentativa == 1:
                raise
        finally:
            con.close()


def consultar(sql, parametros=()):
    global _BANCO_INICIADO
    for tentativa in range(2):
        con = sqlite3.connect(ARQ_BANCO, timeout=15)
        try:
            _garantir_tabelas(con)
            return con.execute(sql, parametros).fetchall()
        except sqlite3.OperationalError:
            _BANCO_INICIADO = False
            if tentativa == 1:
                return []
        finally:
            con.close()
    return []


def iniciar_banco():
    global _BANCO_INICIADO
    _BANCO_INICIADO = False
    con = sqlite3.connect(ARQ_BANCO, timeout=15)
    try:
        _garantir_tabelas(con)
    finally:
        con.close()


def renomear_aparelho_banco(nome_antigo, nome_novo):
    if not nome_antigo or not nome_novo or nome_antigo == nome_novo:
        return
    try:
        executar("UPDATE medicoes SET aparelho = ? WHERE aparelho = ?", (nome_novo, nome_antigo))
        executar("UPDATE eventos SET aparelho = ? WHERE aparelho = ?", (nome_novo, nome_antigo))
    except sqlite3.Error:
        pass


def log(texto, aparelho=""):
    try:
        executar("INSERT INTO eventos VALUES (?, ?, ?)", (time.time(), aparelho, texto))
    except sqlite3.Error:
        pass


def gravar_medicoes(linhas):
    global _BANCO_INICIADO
    if not linhas:
        return
    for tentativa in range(2):
        con = sqlite3.connect(ARQ_BANCO, timeout=15)
        try:
            _garantir_tabelas(con)
            con.executemany("INSERT INTO medicoes VALUES (?, ?, ?, ?, ?, ?, ?)", linhas)
            con.commit()
            return
        except sqlite3.OperationalError:
            _BANCO_INICIADO = False
        except sqlite3.Error:
            return
        finally:
            con.close()


def limpar_antigos():
    limite = time.time() - DIAS_HISTORICO * 86400
    try:
        executar("DELETE FROM medicoes WHERE ts < ?", (limite,))
        executar("DELETE FROM eventos WHERE ts < ?", (limite,))
    except sqlite3.Error:
        pass


def ler_eventos(ids=None, limite=10):
    if ids:
        marcas = ",".join("?" * len(ids))
        linhas = consultar(
            f"SELECT ts, aparelho, texto FROM eventos WHERE aparelho IN ({marcas}) ORDER BY ts DESC LIMIT ?",
            (*ids, limite),
        )
    else:
        linhas = consultar("SELECT ts, aparelho, texto FROM eventos ORDER BY ts DESC LIMIT ?", (limite,))
    return pd.DataFrame(
        [
            {
                "Data/Hora": fmt_data(ts),
                "Origem": platform.node() if ap in (ID_LOCAL, "") else ap,
                "Evento": texto,
            }
            for ts, ap, texto in linhas
        ]
    )


def ler_serie(aparelho, segundos):
    balde = max(5, segundos // 300)
    inicio = time.time() - segundos
    linhas = consultar(
        "SELECT CAST(ts / ? AS INTEGER) * ?, AVG(cpu), MAX(cpu), AVG(ram), MAX(ram), "
        "AVG(disco), AVG(down), AVG(up) FROM medicoes "
        "WHERE aparelho = ? AND ts >= ? GROUP BY 1 ORDER BY 1",
        (balde, balde, aparelho, inicio),
    )
    df = pd.DataFrame(
        linhas,
        columns=["ts", "CPU", "CPU pico", "RAM", "RAM pico", "Disco", "Download", "Upload"],
    )
    if df.empty:
        return df
    df["Hora"] = [datetime.datetime.fromtimestamp(t) for t in df["ts"]]
    return df


def ler_resumo(aparelho, segundos):
    inicio = time.time() - segundos
    linhas = consultar(
        "SELECT AVG(cpu), MAX(cpu), AVG(ram), MAX(ram), COUNT(*) FROM medicoes "
        "WHERE aparelho = ? AND ts >= ?",
        (aparelho, inicio),
    )
    if not linhas:
        return None
    linha = linhas[0]
    if not linha or not linha[4]:
        return None
    return {"cpu_med": linha[0], "cpu_max": linha[1], "ram_med": linha[2], "ram_max": linha[3]}


# ---------------------------------------------------------------
# COLETA: INTERNET, PING, AGENTE
# ---------------------------------------------------------------
def testar_internet():
    inicio = time.time()
    try:
        with socket.create_connection(("8.8.8.8", 53), timeout=2):
            return True, round((time.time() - inicio) * 1000)
    except OSError:
        return False, None


def pingar(ip, espera_ms=1000):
    inicio = time.time()
    if platform.system() == "Windows":
        comando = ["ping", "-n", "1", "-w", str(espera_ms), ip]
    else:
        comando = ["ping", "-c", "1", "-W", str(max(1, espera_ms // 1000)), ip]
    try:
        resultado = subprocess.run(
            comando, capture_output=True, timeout=espera_ms / 1000 + 2
        )
        saida = resultado.stdout.decode("latin-1", errors="ignore").upper()
        online = "TTL=" in saida
        return online, (round((time.time() - inicio) * 1000) if online else None)
    except Exception:
        return False, None


def ler_agente(ip, porta):
    token = segredo("agente", "token")
    if not token:
        return None, "Falta o token do agente no secrets.toml"
    try:
        r = requests.get(
            f"http://{ip}:{int(porta)}/dados", headers={"X-Token": token}, timeout=3
        )
        if r.status_code == 401:
            return None, "O agente recusou o token (confira se é o mesmo do agente)"
        if not r.ok:
            return None, f"O agente respondeu com erro {r.status_code}"
        dados = r.json()
        for campo in ("cpu", "ram", "disco"):
            float(dados[campo])
        return dados, ""
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return None, "O agente não respondeu (está ligado? a porta está liberada no firewall?)"


def sondar(disp):
    erro = ""
    if disp.get("agente"):
        inicio = time.time()
        dados, erro = ler_agente(disp["ip"], disp.get("porta", 5000))
        if dados is not None:
            return {"online": True, "ms": round((time.time() - inicio) * 1000),
                    "dados": dados, "erro": ""}
    online, ms = pingar(disp["ip"])
    return {"online": online, "ms": ms, "dados": None, "erro": erro}


def meu_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def nome_do_host(ip):
    try:
        return socket.gethostbyaddr(ip)[0].split(".")[0]
    except OSError:
        return ""


def varrer_rede():
    ip = meu_ip()
    if not ip:
        return []
    rede = ipaddress.ip_network(f"{ip}/24", strict=False)
    alvos = [str(h) for h in rede.hosts() if str(h) != ip]
    with ThreadPoolExecutor(max_workers=64) as pool:
        respostas = list(pool.map(lambda a: pingar(a, 400), alvos))
        achados = [(a, ms) for a, (on, ms) in zip(alvos, respostas) if on]
        nomes = list(pool.map(lambda x: nome_do_host(x[0]), achados))
    return [
        {"ip": a, "ms": ms, "nome": nome or f"Aparelho {a.split('.')[-1]}"}
        for (a, ms), nome in zip(achados, nomes)
    ]


def tabela_discos():
    linhas = []
    for part in psutil.disk_partitions():
        try:
            u = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue
        linhas.append(
            {
                "Unidade": part.device,
                "Sistema": part.fstype,
                "Total (GB)": round(u.total / 1024 ** 3, 1),
                "Usado (%)": u.percent,
            }
        )
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------
# ENVIO DE AVISOS (e-mail e Telegram)
# ---------------------------------------------------------------
def lista_destinos(texto):
    return [x for x in re.split(r"[,;\s]+", texto or "") if x]


def email_valido(texto):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", texto) is not None


def enviar_email(destinos, assunto, corpo, remetente, senha):
    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = remetente
    msg["To"] = ", ".join(destinos)
    msg.set_content(corpo)

    aviso_senha = (
        "O Gmail recusou o login. Use a senha de app (16 letras, gerada em "
        "myaccount.google.com/apppasswords), e não a senha normal da conta."
    )
    ultimo_erro = ""
    for porta in (587, 465):
        etapa = "conectar"
        try:
            if porta == 587:
                servidor = smtplib.SMTP("smtp.gmail.com", 587, timeout=15)
                etapa = "starttls"
                servidor.starttls()
            else:
                servidor = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15)
            with servidor:
                etapa = "login"
                servidor.login(remetente, senha)
                etapa = "enviar"
                servidor.send_message(msg)
            return True, f"E-mail enviado para {len(destinos)} destinatário(s)"
        except smtplib.SMTPAuthenticationError:
            return False, aviso_senha
        except smtplib.SMTPServerDisconnected as erro:
            if etapa == "login":
                return False, aviso_senha
            ultimo_erro = str(erro)
        except (smtplib.SMTPException, OSError) as erro:
            ultimo_erro = str(erro)
    return False, (
        f"Não foi possível enviar o e-mail ({ultimo_erro}). "
        "Confira a internet, o antivírus e o firewall."
    )


def enviar_telegram(token, chat_id, texto):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": texto},
            timeout=10,
        )
        if r.ok:
            return True, "Mensagem enviada no Telegram"
        return False, f"O Telegram recusou o envio (código {r.status_code}). Confira o token e o chat ID."
    except requests.RequestException:
        return False, "Não foi possível falar com o Telegram (sem internet?)"


def enviar_por_canal(canal, assunto, corpo, cfg, cred):
    if canal == "email":
        destinos = lista_destinos(cfg["destinatarios"])
        if not (cred["rem"] and cred["senha"] and destinos):
            return False, "E-mail incompleto: falta o remetente, a senha de app ou o destinatário"
        return enviar_email(destinos, assunto, corpo, cred["rem"], cred["senha"])
    if canal == "telegram":
        chat = str(cfg["telegram_chat_id"]).strip()
        if not (cred["tg"] and chat):
            return False, "Telegram incompleto: falta o token ou o chat ID"
        return enviar_telegram(cred["tg"], chat, f"{assunto}\n\n{corpo}")
    return False, "Canal desconhecido"


def canais_ativos(cfg):
    canais = []
    if cfg["email_ativo"]:
        canais.append("email")
    if cfg["telegram_ativo"]:
        canais.append("telegram")
    return canais


def nivel_de(valor, cfg):
    if valor >= cfg["lim_critico"]:
        return "critico"
    if valor >= cfg["lim_atencao"]:
        return "atencao"
    return "normal"


# ---------------------------------------------------------------
# MOTOR: roda em segundo plano
# ---------------------------------------------------------------
class Motor:
    def __init__(self):
        self.lock = threading.RLock()
        self.parar_ev = threading.Event()
        self.leitura = {}
        self.estado = {}
        self.ativos = {}
        self.ultimo_envio = {}
        self.fila = []
        self.status = {}
        self.rede_anterior = None
        self.cred = {"rem": "", "senha": "", "tg": ""}
        self.pausa_ate = 0.0
        self.ultima_limpeza = 0.0
        self.ultimo_ciclo = 0.0
        self.erro = ""

    def credenciais(self):
        return {
            "rem": (segredo("email", "remetente") or self.cred["rem"]).strip(),
            "senha": (segredo("email", "senha") or self.cred["senha"]).replace(" ", ""),
            "tg": (segredo("telegram", "token") or self.cred["tg"]).strip(),
        }

    def ver(self):
        with self.lock:
            return (
                dict(self.leitura),
                {k: dict(v) for k, v in self.ativos.items()},
                len(self.fila),
                self.pausa_ate,
            )

    def reconhecer(self, chave):
        with self.lock:
            a = self.ativos.get(chave)
            if not a or a["reconhecido"]:
                return
            a["reconhecido"] = datetime.datetime.now().strftime("%H:%M:%S")
            descricao, aparelho = a["descricao"], a["aparelho"]
        log(f"Alerta reconhecido: {descricao}", aparelho)

    def reconhecer_todos(self, aparelho=None):
        hora = datetime.datetime.now().strftime("%H:%M:%S")
        logs_pendentes = []
        with self.lock:
            for a in self.ativos.values():
                if (aparelho is None or a["aparelho"] == aparelho) and not a["reconhecido"]:
                    a["reconhecido"] = hora
                    logs_pendentes.append((a["descricao"], a["aparelho"]))
        for desc, ap in logs_pendentes:
            log(f"Alerta reconhecido: {desc}", ap)

    def pausar(self, minutos):
        with self.lock:
            self.pausa_ate = time.time() + minutos * 60 if minutos > 0 else 0.0
        log(f"Avisos pausados por {minutos} min" if minutos > 0 else "Avisos retomados")

    def loop(self):
        psutil.cpu_percent(interval=None)
        self.parar_ev.wait(0.5)
        while not self.parar_ev.is_set():
            inicio = time.time()
            cfg = carregar_config()
            try:
                self.ciclo(cfg)
                self.erro = ""
            except Exception as erro:
                self.erro = f"{type(erro).__name__}: {erro}"
            self.parar_ev.wait(max(1.0, cfg["intervalo"] - (time.time() - inicio)))

    def ciclo(self, cfg):
        remotos = carregar_dispositivos()
        nome_local = platform.node()

        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        ud = psutil.disk_usage(RAIZ_DISCO)
        conectado, ping = testar_internet()

        rede = psutil.net_io_counters()
        agora = time.time()
        if self.rede_anterior:
            dt = max(agora - self.rede_anterior["t"], 0.001)
            down = (rede.bytes_recv - self.rede_anterior["recv"]) / dt / 1024
            up = (rede.bytes_sent - self.rede_anterior["sent"]) / dt / 1024
        else:
            down = up = 0.0
        self.rede_anterior = {"t": agora, "recv": rede.bytes_recv, "sent": rede.bytes_sent}

        res = {}
        if remotos:
            with ThreadPoolExecutor(max_workers=20) as pool:
                respostas = list(pool.map(sondar, remotos))
            res = {d["nome"]: r for d, r in zip(remotos, respostas)}

        with self.lock:
            self.leitura = {
                "nome": nome_local,
                "cpu": cpu, "ram": mem.percent, "disco": ud.percent,
                "mem_used": mem.used, "mem_total": mem.total, "mem_avail": mem.available,
                "disco_used": ud.used, "disco_total": ud.total, "disco_free": ud.free,
                "conectado": conectado, "ping": ping, "down": down, "up": up,
                "ts": agora, "remotos": res,
            }
            self.ultimo_ciclo = agora

        linhas = [(agora, ID_LOCAL, cpu, mem.percent, ud.percent, down, up)]
        for d in remotos:
            dados = res[d["nome"]]["dados"]
            if dados:
                linhas.append((agora, d["nome"], float(dados["cpu"]), float(dados["ram"]),
                               float(dados["disco"]), None, None))
        gravar_medicoes(linhas)

        for d in remotos:
            online = res[d["nome"]]["online"]
            anterior = self.status.get(d["nome"])
            self.status[d["nome"]] = online
            if anterior is not None and anterior != online:
                log(f"{d['nome']} ficou ONLINE" if online else f"{d['nome']} ficou OFFLINE", d["nome"])

        saidas = []
        self.avaliar(f"{ID_LOCAL}:CPU", f"{nome_local} · CPU", nivel_de(cpu, cfg),
                     f"{cpu:.1f}%", cfg, ID_LOCAL, saidas)
        self.avaliar(f"{ID_LOCAL}:RAM", f"{nome_local} · Memória RAM", nivel_de(mem.percent, cfg),
                     f"{mem.percent:.1f}% ({gb(mem.used)} de {gb(mem.total)} GB)", cfg, ID_LOCAL, saidas)
        self.avaliar(f"{ID_LOCAL}:Disco", f"{nome_local} · {ROTULO_DISCO}", nivel_de(ud.percent, cfg),
                     f"{ud.percent:.1f}% ({gb(ud.used)} de {gb(ud.total)} GB)", cfg, ID_LOCAL, saidas)
        if cfg["alertar_internet"]:
            self.avaliar(f"{ID_LOCAL}:Internet", f"{nome_local} · Internet",
                         "normal" if conectado else "critico",
                         "sem conexão com a internet", cfg, ID_LOCAL, saidas)
        else:
            self.limpar(f"{ID_LOCAL}:Internet")

        cfg_offline = {**cfg, "persistencia": max(cfg["persistencia"], 3)}
        for d in remotos:
            nome, r = d["nome"], res[d["nome"]]
            avisar_off = d.get("alertar_offline", cfg["alertar_offline"] and d.get("tipo") != "Celular")
            if avisar_off:
                self.avaliar(f"{nome}:Offline", f"{nome} offline",
                             "normal" if r["online"] else "critico",
                             f"sem resposta ({d['ip']})", cfg_offline, nome, saidas)
            else:
                self.limpar(f"{nome}:Offline")

            dados = r["dados"]
            if dados:
                self.avaliar(f"{nome}:CPU", f"{nome} · CPU", nivel_de(float(dados["cpu"]), cfg),
                             f"{float(dados['cpu']):.1f}%", cfg, nome, saidas)
                self.avaliar(f"{nome}:RAM", f"{nome} · Memória RAM", nivel_de(float(dados["ram"]), cfg),
                             f"{float(dados['ram']):.1f}% ({gb(dados.get('mem_used') or 0)} de {gb(dados.get('mem_total') or 0)} GB)",
                             cfg, nome, saidas)
                self.avaliar(f"{nome}:Disco", f"{nome} · Armazenamento", nivel_de(float(dados["disco"]), cfg),
                             f"{float(dados['disco']):.1f}% ({gb(dados.get('disco_used') or 0)} de {gb(dados.get('disco_total') or 0)} GB)",
                             cfg, nome, saidas)
            else:
                for rec in ("CPU", "RAM", "Disco"):
                    self.limpar(f"{nome}:{rec}")

        validos = {ID_LOCAL} | {d["nome"] for d in remotos}
        with self.lock:
            for chave in [k for k, est in self.estado.items() if est["aparelho"] not in validos]:
                self.estado.pop(chave, None)
                self.ativos.pop(chave, None)

        for chave, assunto, corpo, minimo in saidas:
            self.notificar(chave, assunto, corpo, cfg, minimo)
        self.processar_fila(cfg, conectado)

        if agora - self.ultima_limpeza > 3600:
            limpar_antigos()
            self.ultima_limpeza = agora

    def limpar(self, chave):
        with self.lock:
            self.estado.pop(chave, None)
            self.ativos.pop(chave, None)

    def avaliar(self, chave, descricao, nivel, detalhe, cfg, aparelho, saidas):
        with self.lock:
            est = self.estado.setdefault(
                chave,
                {
                    "confirmado": "normal",
                    "candidato": "normal",
                    "contagem": 0,
                    "aparelho": aparelho,
                    "foi_critico": False,
                },
            )
            if chave in self.ativos:
                self.ativos[chave]["detalhe"] = detalhe

            mudou = False
            if nivel == est["confirmado"]:
                est["candidato"], est["contagem"] = nivel, 0
            else:
                if nivel == est["candidato"]:
                    est["contagem"] += 1
                else:
                    est["candidato"], est["contagem"] = nivel, 1

                if est["contagem"] >= cfg["persistencia"]:
                    mudou = True
                    anterior = est["confirmado"]
                    est["confirmado"], est["contagem"] = nivel, 0

                    if nivel == "normal":
                        self.ativos.pop(chave, None)
                        log(f"{descricao} voltou ao normal", aparelho)
                        if cfg["avisar_normalizou"] and (anterior == "critico" or est.get("foi_critico")):
                            saidas.append((
                                chave + ":ok",
                                f"System Monitor: {descricao} voltou ao normal",
                                self.corpo(f"{descricao} voltou ao normal.", detalhe, aparelho), 0,
                            ))
                        est["foi_critico"] = False
                    else:
                        if nivel == "critico":
                            est["foi_critico"] = True
                        self.ativos[chave] = {
                            "descricao": descricao, "nivel": nivel, "detalhe": detalhe,
                            "inicio": datetime.datetime.now().strftime("%d/%m %H:%M:%S"),
                            "reconhecido": None, "aparelho": aparelho,
                        }
                        log(f"{descricao} em nível {nivel.upper()} ({detalhe})", aparelho)
                        if nivel == "critico":
                            saidas.append((
                                chave,
                                f"System Monitor: {descricao} CRÍTICO",
                                self.corpo(f"{descricao} atingiu nível CRÍTICO.", detalhe, aparelho), 120,
                            ))

            a = self.ativos.get(chave)
            if (not mudou and a and a["nivel"] == "critico" and not a["reconhecido"]
                    and cfg["lembrete_min"] > 0
                    and time.time() - self.ultimo_envio.get(chave, 0) > cfg["lembrete_min"] * 60):
                saidas.append((
                    chave,
                    f"Lembrete: {descricao} continua CRÍTICO",
                    self.corpo(f"{descricao} continua em nível CRÍTICO e ninguém reconheceu.", a["detalhe"], aparelho), 0,
                ))

    def corpo(self, titulo, detalhe, aparelho=ID_LOCAL):
        l = self.leitura
        linhas = [titulo, "", f"Detalhe: {detalhe}", f"Servidor do painel: {platform.node()}",
                  f"Horário: {fmt_data(time.time())}"]
        if aparelho == ID_LOCAL and l:
            linhas += [
                "", f"Situação de {platform.node()}:",
                f"  CPU: {l['cpu']:.1f}%",
                f"  RAM: {l['ram']:.1f}% ({gb(l['mem_used'])} de {gb(l['mem_total'])} GB)",
                f"  Disco: {l['disco']:.1f}% ({gb(l['disco_used'])} de {gb(l['disco_total'])} GB)",
            ]
        elif l:
            r = l.get("remotos", {}).get(aparelho)
            dados = r.get("dados") if r else None
            if dados:
                linhas += [
                    "", f"Situação de {aparelho}:",
                    f"  CPU: {float(dados['cpu']):.1f}%",
                    f"  RAM: {float(dados['ram']):.1f}% ({gb(dados.get('mem_used') or 0)} de {gb(dados.get('mem_total') or 0)} GB)",
                    f"  Disco: {float(dados['disco']):.1f}% ({gb(dados.get('disco_used') or 0)} de {gb(dados.get('disco_total') or 0)} GB)",
                ]
        linhas += ["", "Abra o System Monitor e clique em 'Reconhecer' para registrar que o problema está sendo tratado."]
        return "\n".join(linhas)

    def notificar(self, chave, assunto, corpo, cfg, minimo=120):
        agora = time.time()
        with self.lock:
            if agora - self.ultimo_envio.get(chave, 0) < minimo:
                return
            self.ultimo_envio[chave] = agora
            pausado = agora < self.pausa_ate
        canais = canais_ativos(cfg)
        if not canais:
            return
        if pausado:
            log(f"Aviso não enviado (avisos pausados): {assunto}")
            return
        cred = self.credenciais()
        for canal in canais:
            ok, msg = enviar_por_canal(canal, assunto, corpo, cfg, cred)
            nome_canal = "E-mail" if canal == "email" else "Telegram"
            if ok:
                log(f"{nome_canal} enviado: {assunto}")
            else:
                log(f"{nome_canal} não enviado ({msg}). Nova tentativa agendada.")
                with self.lock:
                    if len(self.fila) < 20:
                        self.fila.append({
                            "canal": canal,
                            "assunto": assunto,
                            "corpo": corpo,
                            "tentativas": 1,
                            "proximo_envio": time.time() + 60,
                        })

    def processar_fila(self, cfg, conectado):
        with self.lock:
            fila, self.fila = self.fila, []
        if not fila:
            return
        if not conectado:
            with self.lock:
                self.fila = (fila + self.fila)[:20]
            return
        agora = time.time()
        cred = self.credenciais()
        restantes = []
        for item in fila:
            if item["canal"] not in canais_ativos(cfg):
                continue
            if agora < item.get("proximo_envio", 0):
                restantes.append(item)
                continue
            ok, msg = enviar_por_canal(item["canal"], item["assunto"], item["corpo"], cfg, cred)
            if ok:
                log(f"Reenvio concluído: {item['assunto']}")
            else:
                item["tentativas"] += 1
                if item["tentativas"] < 5:
                    item["proximo_envio"] = agora + 60 * item["tentativas"]
                    restantes.append(item)
                else:
                    log(f"Falha definitiva ao enviar: {item['assunto']} ({msg})")
        with self.lock:
            self.fila = (restantes + self.fila)[:20]


@st.cache_resource
def obter_motor():
    antigo = getattr(sys, "_system_monitor_motor", None)
    if antigo is not None:
        antigo.parar_ev.set()
    iniciar_banco()
    novo = Motor()
    sys._system_monitor_motor = novo
    threading.Thread(target=novo.loop, daemon=True, name="system-monitor").start()
    return novo


iniciar_banco()
motor = obter_motor()


# ---------------------------------------------------------------
# PEÇAS VISUAIS (HTML MINIMALISTA)
# ---------------------------------------------------------------
def html_kpi(titulo, valor, subtitulo="", icone="", cor="#F1F5F9"):
    sub_html = f'<div class="kpi-sub">{e(subtitulo)}</div>' if subtitulo else ""
    return (
        f'<div class="card">'
        f'<div class="kpi-top"><span class="kpi-titulo">{e(titulo)}</span></div>'
        f'<div class="kpi-valor" style="color:{cor}">{e(valor)}</div>'
        f'{sub_html}'
        f'</div>'
    )


def html_recurso(icone, titulo, valor, detalhe, nivel):
    cor = COR[nivel]
    return (
        f'<div class="card">'
        f'<div class="r-topo"><span class="r-titulo">{e(titulo)}</span>'
        f'<span class="badge" style="background:{cor}1F;color:{cor}">{ROTULO[nivel]}</span></div>'
        f'<div class="r-valor" style="color:{cor}">{valor:.1f}<span>%</span></div>'
        f'<div class="barra"><div style="width:{min(valor, 100):.1f}%;background:{cor}"></div></div>'
        f'<div class="r-detalhe">{e(detalhe)}</div>'
        f'</div>'
    )


def html_mini(rotulo, valor, cfg, sufixo=""):
    cor = COR[nivel_de(valor, cfg)]
    extra = f" · {e(sufixo)}" if sufixo else ""
    return (
        f'<div class="mini-top"><span>{e(rotulo)}{extra}</span><b>{valor:.1f}%</b></div>'
        f'<div class="barra pequena"><div style="width:{min(valor, 100):.0f}%;background:{cor}"></div></div>'
    )


def badge_status(online):
    if online is None:
        return ('<span class="badge" style="background:#64748B22;color:#94A3B8">'
                '<span class="dot wait"></span>Verificando</span>')
    if online:
        return ('<span class="badge" style="background:#3B9E7522;color:#3B9E75">'
                '<span class="dot on"></span>Online</span>')
    return ('<span class="badge" style="background:#C9545422;color:#C95454">'
            '<span class="dot off"></span>Offline</span>')


def badge_ping(online, ms, is_local=False):
    if is_local:
        return (
            '<span class="ping-pill" style="background:#3B9E751F;color:#3B9E75">'
            'Local (&lt; 1 ms)</span>'
        )
    if online is None:
        return (
            '<span class="ping-pill" style="background:#64748B1F;color:#94A3B8">'
            'Medindo...</span>'
        )
    if not online or ms is None:
        return (
            '<span class="ping-pill" style="background:#C954541F;color:#C95454">'
            'Sem resposta</span>'
        )
    if ms < 50:
        cor = "#3B9E75"
    elif ms < 150:
        cor = "#C98A3E"
    else:
        cor = "#C95454"
    return (
        f'<span class="ping-pill" style="background:{cor}1F;color:{cor}">'
        f'{ms} ms</span>'
    )


def html_topo_disp(disp, online):
    agente = " · agente" if disp.get("agente") else ""
    return (
        f'<div class="r-topo"><div>'
        f'<div class="disp-nome">{e(disp["nome"])}</div>'
        f'<div class="disp-sub">{e(disp["tipo"])} · {e(disp["setor"])}{agente}</div>'
        f'</div>{badge_status(online)}</div>'
    )


def mostrar_eventos(ids=None, limite=15):
    df = ler_eventos(ids, limite)
    if df.empty:
        st.caption("Nenhum evento registrado ainda.")
    else:
        st.dataframe(df, hide_index=True, use_container_width=True)
    return df


def semear(chave, valor):
    if chave not in st.session_state:
        st.session_state[chave] = valor


def apagar_chaves(prefixo):
    for k in [k for k in st.session_state.keys() if str(k).startswith(prefixo)]:
        del st.session_state[k]


# ---------------------------------------------------------------
# ACESSO AO PAINEL
# ---------------------------------------------------------------
_senha_painel = segredo("painel", "senha")
if _senha_painel and not st.session_state.get("autenticado"):
    st.markdown(
        '<div class="hero"><div class="hero-left"><h1>System Monitor</h1>'
        '<p>Digite a senha para abrir o painel.</p></div></div>',
        unsafe_allow_html=True,
    )
    digitada = st.text_input("Senha do painel", type="password")
    if st.button("Entrar", type="primary"):
        if hmac.compare_digest(digitada.encode("utf-8"), _senha_painel.encode("utf-8")):
            st.session_state.autenticado = True
            st.rerun()
        else:
            time.sleep(1)
            st.error("Senha incorreta.")
    st.stop()

if "tela" not in st.session_state:
    st.session_state.tela = None


# ---------------------------------------------------------------
# JANELAS (DIÁLOGOS)
# ---------------------------------------------------------------
def validar_aparelho(nome, ip, lista, ignorar=None):
    nomes = [d["nome"].lower() for d in lista if d["nome"] != ignorar] + [platform.node().lower()]
    ips = [d["ip"] for d in lista if d["nome"] != ignorar]
    if not nome or not ip:
        return "Preencha o nome e o IP."
    if not ip_valido(ip):
        return "IP inválido. Exemplo: 192.168.1.20"
    if nome.lower() in nomes:
        return "Já existe um aparelho com esse nome."
    if ip in ips:
        return "Esse IP já está cadastrado."
    return None


@st.dialog("Adicionar aparelho")
def dialogo_adicionar():
    st.write("Cadastre um aparelho para acompanhar.")
    nome = st.text_input("Nome", placeholder="Ex: Notebook Nicole")
    c1, c2 = st.columns(2)
    tipo = c1.selectbox("Tipo", TIPOS)
    setor = c2.text_input("Setor", placeholder="Ex: Sala")
    ip = st.text_input("Endereço IP", placeholder="Ex: 192.168.1.103")
    agente = st.checkbox("Tem o agente instalado (mostra CPU, RAM e disco)")
    porta = 5000
    if agente:
        porta = st.number_input("Porta do agente", 1, 65535, 5000)
    alertar_off = st.checkbox("Alertar por mensagem se ficar offline", value=(tipo != "Celular"))

    if st.button("Salvar aparelho", type="primary"):
        lista = carregar_dispositivos()
        nome, ip = nome.strip(), ip.strip()
        erro = validar_aparelho(nome, ip, lista)
        if erro:
            st.error(erro)
        else:
            lista.append({
                "nome": nome, "tipo": tipo, "icone": "", "ip": ip,
                "setor": setor.strip() or "Sem setor",
                "agente": bool(agente), "porta": int(porta),
                "alertar_offline": bool(alertar_off),
            })
            salvar_dispositivos(lista)
            st.rerun()


@st.dialog("Editar aparelho")
def dialogo_editar(nome_atual):
    lista = carregar_dispositivos()
    disp = next((d for d in lista if d["nome"] == nome_atual), None)
    if disp is None:
        st.error("Aparelho não encontrado.")
        return
    nome = st.text_input("Nome", value=disp["nome"], key="ed_nome")
    c1, c2 = st.columns(2)
    tipo = c1.selectbox("Tipo", TIPOS, index=TIPOS.index(disp["tipo"]) if disp["tipo"] in TIPOS else 0, key="ed_tipo")
    setor = c2.text_input("Setor", value=disp["setor"], key="ed_setor")
    ip = st.text_input("Endereço IP", value=disp["ip"], key="ed_ip",
                       help="Se o aparelho mudou de IP, corrija aqui.")
    agente = st.checkbox("Tem o agente instalado", value=bool(disp.get("agente")), key="ed_agente")
    porta = st.number_input("Porta do agente", 1, 65535, int(disp.get("porta", 5000)), key="ed_porta")
    off_padrao = disp.get("alertar_offline", disp.get("tipo") != "Celular")
    alertar_off = st.checkbox("Alertar por mensagem se ficar offline", value=bool(off_padrao), key="ed_alertar_off")

    if st.button("Salvar alterações", type="primary"):
        nome, ip = nome.strip(), ip.strip()
        erro = validar_aparelho(nome, ip, lista, ignorar=nome_atual)
        if erro:
            st.error(erro)
        else:
            disp.update({"nome": nome, "tipo": tipo, "icone": "", "ip": ip,
                         "setor": setor.strip() or "Sem setor",
                         "agente": bool(agente), "porta": int(porta),
                         "alertar_offline": bool(alertar_off)})
            salvar_dispositivos(lista)
            if nome != nome_atual:
                renomear_aparelho_banco(nome_atual, nome)
                if nome_atual in motor.status:
                    motor.status[nome] = motor.status.pop(nome_atual)
            st.session_state.tela = nome
            st.rerun()


@st.dialog("Descobrir aparelhos na rede", width="large")
def dialogo_descobrir():
    st.write(
        "Procura aparelhos ligados na mesma rede deste computador. "
        "Leva uns segundos. Aparelhos com ping bloqueado podem não aparecer."
    )
    if st.button("Iniciar busca", type="primary"):
        with st.spinner("Procurando aparelhos..."):
            st.session_state.achados = varrer_rede()

    achados = st.session_state.get("achados")
    if achados is None:
        return
    existentes = {d["ip"] for d in carregar_dispositivos()}
    achados = [a for a in achados if a["ip"] not in existentes]
    if not achados:
        st.info("Nenhum aparelho novo encontrado.")
        return

    df = pd.DataFrame(
        [{"Adicionar": False, "IP": a["ip"], "Nome": a["nome"], "Ping (ms)": a["ms"]} for a in achados]
    )
    editado = st.data_editor(
        df, hide_index=True, key="dlg_achados_ed",
        disabled=["IP", "Ping (ms)"],
        column_config={"Adicionar": st.column_config.CheckboxColumn("Adicionar")},
    )
    c1, c2 = st.columns(2)
    tipo = c1.selectbox("Tipo dos selecionados", TIPOS, key="dlg_achados_tipo")
    setor = c2.text_input("Setor", key="dlg_achados_setor")

    if st.button("Adicionar os selecionados", type="primary"):
        lista = carregar_dispositivos()
        erros = []
        for _, linha in editado[editado["Adicionar"]].iterrows():
            nome, ip = str(linha["Nome"]).strip(), linha["IP"]
            erro = validar_aparelho(nome, ip, lista)
            if erro:
                erros.append(f"{ip}: {erro}")
                continue
            lista.append({"nome": nome, "tipo": tipo, "icone": "", "ip": ip,
                          "setor": setor.strip() or "Sem setor", "agente": False, "porta": 5000,
                          "alertar_offline": (tipo != "Celular")})
        salvar_dispositivos(lista)
        if erros:
            st.error(" | ".join(erros))
        else:
            st.session_state.pop("achados", None)
            st.rerun()


def ler_formulario():
    ss = st.session_state
    motor.cred["rem"] = ss.get("dlg_rem", motor.cred["rem"])
    motor.cred["senha"] = ss.get("dlg_senha", motor.cred["senha"])
    motor.cred["tg"] = ss.get("dlg_token", motor.cred["tg"])
    cfg = carregar_config()
    cfg.update({
        "email_ativo": ss.dlg_email_ativo,
        "destinatarios": ss.dlg_destinos.strip(),
        "telegram_ativo": ss.dlg_tg_ativo,
        "telegram_chat_id": ss.dlg_tg_chat.strip(),
        "persistencia": int(ss.dlg_persist),
        "lembrete_min": int(ss.dlg_lembrete),
        "avisar_normalizou": ss.dlg_normalizou,
        "alertar_offline": ss.dlg_offline,
        "alertar_internet": ss.dlg_internet,
    })
    return cfg


@st.dialog("Configurar alertas", width="large")
def dialogo_alertas():
    cfg = carregar_config()
    semear("dlg_email_ativo", cfg["email_ativo"])
    semear("dlg_destinos", cfg["destinatarios"])
    semear("dlg_tg_ativo", cfg["telegram_ativo"])
    semear("dlg_tg_chat", cfg["telegram_chat_id"])
    semear("dlg_persist", cfg["persistencia"])
    semear("dlg_lembrete", cfg["lembrete_min"])
    semear("dlg_normalizou", cfg["avisar_normalizou"])
    semear("dlg_offline", cfg["alertar_offline"])
    semear("dlg_internet", cfg["alertar_internet"])
    semear("dlg_rem", motor.cred["rem"])
    semear("dlg_senha", motor.cred["senha"])
    semear("dlg_token", motor.cred["tg"])

    st.markdown("#### E-mail")
    st.toggle("Enviar alertas por e-mail", key="dlg_email_ativo")
    st.text_input("Quem recebe os alertas", key="dlg_destinos",
                  placeholder="ti@empresa.com, chefe@empresa.com",
                  help="Para vários destinatários, separe por vírgula.")
    if segredo("email", "remetente") and segredo("email", "senha"):
        st.success(f"Conta de envio: {segredo('email', 'remetente')} (lida do secrets.toml)")
    else:
        st.text_input("Gmail que envia os alertas", key="dlg_rem")
        st.text_input("Senha de app do Gmail", type="password", key="dlg_senha")
        st.caption("Essas informações ficam só na memória e somem ao desligar o painel. "
                   "Para guardar com segurança, veja o guia abaixo.")

    st.markdown("#### Telegram (opcional)")
    st.toggle("Enviar alertas pelo Telegram", key="dlg_tg_ativo")
    st.text_input("Chat ID", key="dlg_tg_chat", placeholder="Ex: 123456789")
    if segredo("telegram", "token"):
        st.success("Token do bot lido do secrets.toml")
    else:
        st.text_input("Token do bot", type="password", key="dlg_token")

    st.markdown("#### Regras")
    st.slider("Confirmar o problema após quantas leituras seguidas", 1, 5, key="dlg_persist",
              help="Evita alarme falso com picos rápidos.")
    st.number_input("Repetir o aviso a cada (minutos) enquanto ninguém reconhecer. Use 0 para desligar.",
                    0, 240, key="dlg_lembrete")
    st.checkbox("Avisar também quando o problema acabar", key="dlg_normalizou")
    st.checkbox("Alertar quando a internet cair", key="dlg_internet")
    st.checkbox("Alertar quando um aparelho cadastrado ficar offline", key="dlg_offline")

    b1, b2 = st.columns(2)
    if b1.button("Salvar configurações", type="primary"):
        novo = ler_formulario()
        destinos = lista_destinos(novo["destinatarios"])
        invalidos = [x for x in destinos if not email_valido(x)]
        if novo["email_ativo"] and not destinos:
            st.error("Informe ao menos um e-mail para receber os alertas.")
        elif invalidos:
            st.error(f"E-mail inválido: {', '.join(invalidos)}")
        else:
            salvar_config(novo)
            st.success("Configurações salvas.")

    if b2.button("Enviar mensagem de teste"):
        novo = ler_formulario()
        canais = canais_ativos(novo)
        if not canais:
            st.warning("Ative o e-mail ou o Telegram para poder testar.")
        for canal in canais:
            with st.spinner("Enviando..."):
                ok, msg = enviar_por_canal(
                    canal, "Teste do System Monitor",
                    "Este é um teste do System Monitor. Se você recebeu, os alertas estão funcionando.",
                    novo, motor.credenciais(),
                )
            if ok:
                st.success(f"{msg}. Confira a caixa de entrada (e o spam).")
            else:
                st.error(msg)

    with st.expander("Como gerar a senha de app do Gmail"):
        st.markdown(
            "1. Ative a **verificação em duas etapas** na conta Google.\n"
            "2. Abra `myaccount.google.com/apppasswords`.\n"
            "3. Crie uma com o nome *System Monitor* e copie as **16 letras**.\n"
            "4. Cole no campo acima. Não é a senha normal do Gmail."
        )
    with st.expander("Como guardar senhas com segurança (recomendado)"):
        st.markdown("Crie o arquivo `.streamlit/secrets.toml` dentro da pasta do projeto:")
        st.code(
            '[email]\nremetente = "seuemail@gmail.com"\nsenha = "abcdefghijklmnop"\n\n'
            '[telegram]\ntoken = "123456:ABC-DEF..."\n\n'
            '[agente]\ntoken = "token-que-o-agente-mostrou"\n\n'
            '[painel]\nsenha = "senha-para-abrir-o-painel"',
            language="toml",
        )
        st.markdown(
            "Reinicie o painel depois. A parte `[painel]` é opcional e pede senha para abrir o site. "
            "**Não envie esse arquivo para o GitHub.**"
        )
    with st.expander("Como configurar o Telegram"):
        st.markdown(
            "1. No Telegram, procure **@BotFather**, envie `/newbot` e siga os passos. Ele entrega o **token**.\n"
            "2. Abra a conversa com o seu bot e envie qualquer mensagem (ex.: *oi*).\n"
            "3. No navegador, abra `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates` "
            "e procure `\"chat\":{\"id\":`. Esse número é o **Chat ID**.\n"
            "4. Preencha acima e clique em **Enviar mensagem de teste**."
        )
    st.caption("O monitor roda em segundo plano enquanto o terminal do painel estiver aberto e o computador ligado. "
               "Não precisa deixar o navegador aberto.")


# ---------------------------------------------------------------
# BARRA LATERAL
# ---------------------------------------------------------------
cfg = carregar_config()


def salvar_limites():
    ss = st.session_state
    atual = carregar_config()
    atual["intervalo"] = int(ss.sld_int)
    if int(ss.sld_cr) > int(ss.sld_at):
        atual["lim_atencao"] = int(ss.sld_at)
        atual["lim_critico"] = int(ss.sld_cr)
    salvar_config(atual)


if st.sidebar.button("System Monitor", key="btn_home_brand", use_container_width=True, help="Voltar para o início"):
    st.session_state.tela = None
    st.rerun()
st.sidebar.markdown('<div class="marca-sub">Monitoramento de aparelhos</div>', unsafe_allow_html=True)

if st.sidebar.button("Adicionar aparelho", type="primary", use_container_width=True):
    dialogo_adicionar()
if st.sidebar.button("Descobrir aparelhos na rede", use_container_width=True):
    apagar_chaves("dlg_achados")
    st.session_state.pop("achados", None)
    dialogo_descobrir()
if st.sidebar.button("Configurar alertas", use_container_width=True):
    apagar_chaves("dlg_")
    dialogo_alertas()

_canais = [n for n, ativo in (("E-mail", cfg["email_ativo"]), ("Telegram", cfg["telegram_ativo"])) if ativo]
if _canais:
    st.sidebar.info("Avisos ativos: " + " + ".join(_canais))
else:
    st.sidebar.info("Avisos por mensagem desligados")

with st.sidebar.expander("Limites e atualização", expanded=True):
    semear("sld_int", cfg["intervalo"])
    semear("sld_at", cfg["lim_atencao"])
    semear("sld_cr", cfg["lim_critico"])
    st.slider("Atualizar a cada (segundos)", 2, 30, key="sld_int", on_change=salvar_limites)
    st.slider("Limite de atenção (%)", 40, 95, key="sld_at", on_change=salvar_limites)
    st.slider("Limite crítico (%)", 50, 100, key="sld_cr", on_change=salvar_limites)
    if st.session_state.sld_cr <= st.session_state.sld_at:
        st.warning("O limite crítico precisa ser maior que o de atenção. Ele não foi salvo.")

with st.sidebar.expander("Manutenção"):
    st.caption("Pausa o envio de e-mail e Telegram. Os alertas continuam registrados na aba Alertas.")
    minutos = st.selectbox("Pausar por", [15, 30, 60, 120], format_func=lambda m: f"{m} min", key="pausa_min")
    p1, p2 = st.columns(2)
    p1.button("Pausar", on_click=motor.pausar, args=(minutos,), use_container_width=True)
    p2.button("Retomar", on_click=motor.pausar, args=(0,), use_container_width=True)

cfg = carregar_config()
intervalo = cfg["intervalo"]


# ---------------------------------------------------------------
# ABA 2: APARELHOS EM FILEIRAS COM PING
# ---------------------------------------------------------------
@st.fragment(run_every=intervalo)
def aba_aparelhos():
    l, _, _, _ = motor.ver()
    if not l:
        st.info("Coletando os primeiros dados...")
        return
    cfg = carregar_config()
    remotos = carregar_dispositivos()
    res = l["remotos"]

    def estado(d):
        r = res.get(d["nome"])
        return None if r is None else r["online"]

    local = {
        "nome": l["nome"],
        "tipo": "Computador",
        "setor": "Este computador",
        "local": True,
        "ip": meu_ip() or "127.0.0.1",
    }
    todos = [local] + remotos
    setores = ["Todos os setores"] + sorted({d["setor"] for d in todos})

    f1, f2, f3, f4 = st.columns([2.8, 1.1, 1.3, 1.3])
    busca = f1.text_input(
        "Buscar",
        placeholder="Filtrar por nome ou IP...",
        label_visibility="collapsed",
        key="tab_ap_busca",
    )
    filtro_status = f2.selectbox(
        "Status",
        ["Todos", "Online", "Offline"],
        label_visibility="collapsed",
        key="tab_ap_status",
    )
    filtro_setor = f3.selectbox(
        "Setor",
        setores,
        label_visibility="collapsed",
        key="tab_ap_setor",
    )
    ordenar = f4.selectbox(
        "Ordenar",
        ["Status / Nome", "Menor Ping", "Maior Ping"],
        label_visibility="collapsed",
        key="tab_ap_ordem",
    )

    visiveis = []
    for d in todos:
        is_loc = bool(d.get("local"))
        est = True if is_loc else estado(d)
        r = None if is_loc else res.get(d["nome"])
        ms = 0 if is_loc else (r["ms"] if (r and r["online"] and r["ms"] is not None) else None)

        if busca and busca.lower() not in (d["nome"] + " " + d["ip"]).lower():
            continue
        if filtro_status == "Online" and est is not True:
            continue
        if filtro_status == "Offline" and est is not False:
            continue
        if filtro_setor != "Todos os setores" and d["setor"] != filtro_setor:
            continue
        visiveis.append((d, est, r, ms))

    if ordenar == "Menor Ping":
        visiveis.sort(key=lambda x: (x[3] is None, x[3] if x[3] is not None else 999999, x[0]["nome"].lower()))
    elif ordenar == "Maior Ping":
        visiveis.sort(key=lambda x: (x[3] is None, -(x[3] if x[3] is not None else -1), x[0]["nome"].lower()))
    else:
        visiveis.sort(key=lambda x: (0 if x[0].get("local") else 1, x[1] is not True, x[0]["nome"].lower()))

    if not visiveis:
        st.info("Nenhum aparelho encontrado com esses filtros.")
        return

    st.write("")
    for idx, (disp, est, r, ms) in enumerate(visiveis):
        is_loc = bool(disp.get("local"))
        with st.container(border=True):
            c_nome, c_ip, c_ping, c_rec, c_st, c_btn = st.columns([2.2, 1.3, 1.3, 2.2, 1.0, 1.1])

            agente_tag = " · agente" if disp.get("agente") else ""
            c_nome.markdown(
                f'<div class="disp-nome">{e(disp["nome"])}</div>'
                f'<div class="disp-sub">{e(disp["tipo"])} · {e(disp["setor"])}{agente_tag}</div>',
                unsafe_allow_html=True,
            )

            c_ip.markdown(
                f'<div class="row-cell-label">Endereço IP</div>'
                f'<div class="row-ip">{e(disp["ip"])}</div>',
                unsafe_allow_html=True,
            )

            c_ping.markdown(
                f'<div class="row-cell-label">Latência (Ping)</div>'
                f'{badge_ping(est, ms, is_loc)}',
                unsafe_allow_html=True,
            )

            if is_loc:
                c_rec.markdown(
                    html_mini("CPU", l["cpu"], cfg) + html_mini("RAM", l["ram"], cfg),
                    unsafe_allow_html=True,
                )
            elif r and r["dados"]:
                d_ = r["dados"]
                c_rec.markdown(
                    html_mini("CPU", float(d_["cpu"]), cfg) + html_mini("RAM", float(d_["ram"]), cfg),
                    unsafe_allow_html=True,
                )
            elif r and r["online"]:
                c_rec.markdown(
                    '<div class="row-cell-label">Monitoramento</div>'
                    '<div class="disp-sub" style="margin-top:0.25rem">ICMP Ping ativo (sem agente)</div>',
                    unsafe_allow_html=True,
                )
            elif r:
                c_rec.markdown(
                    '<div class="row-cell-label">Monitoramento</div>'
                    '<div class="disp-sub" style="color:#C95454;margin-top:0.25rem">Sem resposta na rede</div>',
                    unsafe_allow_html=True,
                )
            else:
                c_rec.markdown(
                    '<div class="row-cell-label">Monitoramento</div>'
                    '<div class="disp-sub" style="margin-top:0.25rem">Verificando...</div>',
                    unsafe_allow_html=True,
                )

            c_st.markdown(
                f'<div class="row-cell-label">Status</div>{badge_status(est)}',
                unsafe_allow_html=True,
            )

            chave_btn = "row_abrir_local" if is_loc else f"row_abrir_{idx}_{disp['nome']}"
            c_btn.write("")
            if c_btn.button("Detalhes", key=chave_btn, use_container_width=True):
                st.session_state.tela = ID_LOCAL if is_loc else disp["nome"]
                st.rerun()

    if not remotos:
        st.caption("Use **Adicionar aparelho** ou **Descobrir aparelhos na rede** na barra lateral para monitorar mais dispositivos.")


# ---------------------------------------------------------------
# ABA 3: CENTRAL DE ALERTAS
# ---------------------------------------------------------------
@st.fragment(run_every=intervalo)
def aba_alertas(aparelho=None):
    """Exibe todos os alertas ativos e eventos em uma aba dedicada."""
    _, ativos, fila, pausa_ate = motor.ver()

    if motor.erro:
        st.warning(f"O monitor teve um problema e vai tentar de novo: {motor.erro}")
    if time.time() < pausa_ate:
        st.info(f"Envios pausados até {datetime.datetime.fromtimestamp(pausa_ate):%H:%M}.")
    if fila:
        st.warning(f"{fila} aviso(s) aguardando reenvio.")

    visiveis = {k: a for k, a in ativos.items() if aparelho is None or a["aparelho"] == aparelho}
    criticos = sum(1 for a in visiveis.values() if a["nivel"] == "critico")
    atencoes = sum(1 for a in visiveis.values() if a["nivel"] == "atencao")
    pendentes = sum(1 for a in visiveis.values() if not a["reconhecido"])

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(html_kpi("Alertas ativos", len(visiveis), "Total monitorado", "",
                         COR["critico"] if criticos else (COR["atencao"] if atencoes else COR["normal"])),
                unsafe_allow_html=True)
    c2.markdown(html_kpi("Críticos", criticos, "Ação imediata", "",
                         COR["critico"] if criticos else "#F1F5F9"), unsafe_allow_html=True)
    c3.markdown(html_kpi("Em atenção", atencoes, "Acima do limite", "",
                         COR["atencao"] if atencoes else "#F1F5F9"), unsafe_allow_html=True)
    c4.markdown(html_kpi("Não reconhecidos", pendentes, "Aguardando resposta", "",
                         COR["atencao"] if pendentes else COR["normal"]), unsafe_allow_html=True)

    st.write("")

    if not visiveis:
        st.info("Nenhum alerta ativo no momento. Todos os sistemas estão operando dentro dos limites.")
    else:
        topo_l, topo_r = st.columns([4, 1.3])
        topo_l.markdown('<div class="sec-header">Alertas em andamento</div>', unsafe_allow_html=True)
        if pendentes > 0:
            if topo_r.button("Reconhecer todos", key=f"ack_all_{aparelho}", type="primary", use_container_width=True):
                motor.reconhecer_todos(aparelho)
                st.rerun()

        ordenados = sorted(
            visiveis.items(),
            key=lambda item: (0 if item[1]["nivel"] == "critico" else 1, item[1]["inicio"]),
        )
        for chave, a in ordenados:
            cor = COR[a["nivel"]]
            tag_nivel = "CRÍTICO" if a["nivel"] == "critico" else "ATENÇÃO"
            status_rec = f" · Reconhecido às {a['reconhecido']}" if a["reconhecido"] else " · Aguardando reconhecimento"
            col_info, col_btn = st.columns([5.2, 1.3])
            col_info.markdown(
                f'<div class="alerta-card" style="border-left: 3px solid {cor};">'
                f'<div class="alerta-titulo" style="color:{cor}">[{tag_nivel}] {e(a["descricao"])}</div>'
                f'<div class="alerta-meta">{e(a["detalhe"])} · Desde {e(a["inicio"])}{e(status_rec)}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if not a["reconhecido"]:
                col_btn.write("")
                col_btn.button(
                    "Reconhecer",
                    key=f"ack_{aparelho}_{chave}",
                    on_click=motor.reconhecer,
                    args=(chave,),
                    use_container_width=True,
                )

    st.write("")
    st.markdown('<div class="sec-header">Registro de eventos e notificações</div>', unsafe_allow_html=True)
    ids = None if aparelho is None else (aparelho, "" if aparelho == ID_LOCAL else aparelho)
    mostrar_eventos(ids, 25)


# ---------------------------------------------------------------
# ABA 1: DASHBOARD PRINCIPAL
# ---------------------------------------------------------------
@st.fragment(run_every=intervalo)
def dashboard_principal():
    l, ativos, _, _ = motor.ver()
    if not l:
        st.info("Coletando os primeiros dados...")
        return
    cfg = carregar_config()
    remotos = carregar_dispositivos()
    res = l["remotos"]

    def estado(d):
        r = res.get(d["nome"])
        return None if r is None else r["online"]

    total = 1 + len(remotos)
    n_off = sum(1 for d in remotos if estado(d) is False)
    n_on = 1 + sum(1 for d in remotos if estado(d) is True)
    qtd_alertas = len(ativos)
    criticos = sum(1 for a in ativos.values() if a["nivel"] == "critico")

    # 1. Linha de KPIs Executivos
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        html_kpi(
            "Aparelhos Online",
            f"{n_on} / {total}",
            f"{n_off} offline" if n_off else "Todos respondendo",
            "",
            COR["normal"] if n_off == 0 else COR["atencao"],
        ),
        unsafe_allow_html=True,
    )
    k2.markdown(
        html_kpi(
            "Alertas Ativos",
            qtd_alertas,
            "Veja detalhes na aba Alertas" if qtd_alertas else "Tudo operando normal",
            "",
            COR["critico"] if criticos else (COR["atencao"] if qtd_alertas else COR["normal"]),
        ),
        unsafe_allow_html=True,
    )
    k3.markdown(
        html_kpi(
            f"Carga {l['nome']}",
            f"{l['cpu']:.0f}% CPU",
            f"RAM {l['ram']:.1f}% · Disco {l['disco']:.0f}%",
            "",
            COR[nivel_de(max(l["cpu"], l["ram"]), cfg)],
        ),
        unsafe_allow_html=True,
    )
    k4.markdown(
        html_kpi(
            "Conexão Internet",
            f"{l['ping']} ms" if l["conectado"] else "Offline",
            f"Down {l['down']:.0f} KB/s · Up {l['up']:.0f} KB/s" if l["conectado"] else "Sem resposta externa",
            "",
            COR["normal"] if l["conectado"] else COR["critico"],
        ),
        unsafe_allow_html=True,
    )

    st.write("")

    # 2. Painel de Telemetria do Computador Principal + Gráfico Ao Vivo
    col_pc, col_chart = st.columns([1.15, 1.45])
    with col_pc.container(border=True):
        topo_l, topo_r = st.columns([3, 1.3])
        topo_l.markdown(
            f'<div class="disp-nome">{e(l["nome"])}</div>'
            f'<div class="disp-sub">Servidor do painel · Ligado há {fmt_duracao(time.time() - psutil.boot_time())}</div>',
            unsafe_allow_html=True,
        )
        if topo_r.button("Detalhes", key="dash_abrir_local", use_container_width=True):
            st.session_state.tela = ID_LOCAL
            st.rerun()

        st.write("")
        st.markdown(
            html_mini("Processador (CPU)", l["cpu"], cfg, f"{psutil.cpu_count(logical=True)} threads")
            + html_mini("Memória RAM", l["ram"], cfg, f"{gb(l['mem_used'])} / {gb(l['mem_total'])} GB")
            + html_mini(ROTULO_DISCO, l["disco"], cfg, f"{gb(l['disco_used'])} / {gb(l['disco_total'])} GB"),
            unsafe_allow_html=True,
        )

    with col_chart.container(border=True):
        st.markdown(
            f'<div class="r-topo"><span class="disp-nome">Uso de CPU e RAM (Última 1h)</span>'
            f'<span class="disp-sub">Atualizado às {datetime.datetime.fromtimestamp(l["ts"]):%H:%M:%S}</span></div>',
            unsafe_allow_html=True,
        )
        serie = ler_serie(ID_LOCAL, 3600)
        if serie.empty:
            st.caption("Coletando histórico para exibir o gráfico...")
        else:
            st.area_chart(
                serie.set_index("Hora")[["CPU", "RAM"]],
                color=["#5278A8", "#7E74A8"],
                height=195,
            )


# ---------------------------------------------------------------
# ABA 4: HISTÓRICO & DESEMPENHO GERAL
# ---------------------------------------------------------------
def aba_historico_geral():
    seg = st.radio("Período de análise", list(PERIODOS), horizontal=True, key="per_geral", index=1)
    segundos = PERIODOS[seg]
    resumo = ler_resumo(ID_LOCAL, segundos)
    serie = ler_serie(ID_LOCAL, segundos)

    if resumo is None or serie.empty:
        st.info("Ainda não há medições suficientes neste período.")
        return

    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(html_kpi("CPU média", f"{resumo['cpu_med']:.1f}%", seg), unsafe_allow_html=True)
    m2.markdown(html_kpi("CPU pico", f"{resumo['cpu_max']:.1f}%", seg), unsafe_allow_html=True)
    m3.markdown(html_kpi("RAM média", f"{resumo['ram_med']:.1f}%", seg), unsafe_allow_html=True)
    m4.markdown(html_kpi("RAM pico", f"{resumo['ram_max']:.1f}%", seg), unsafe_allow_html=True)

    st.write("")
    c1, c2 = st.columns(2)
    with c1.container(border=True):
        st.markdown('<div class="disp-nome">Histórico de CPU e RAM (%)</div>', unsafe_allow_html=True)
        st.area_chart(serie.set_index("Hora")[["CPU", "RAM"]], color=["#5278A8", "#7E74A8"], height=280)
    with c2.container(border=True):
        st.markdown('<div class="disp-nome">Tráfego de Rede (KB/s)</div>', unsafe_allow_html=True)
        st.area_chart(serie.set_index("Hora")[["Download", "Upload"]], color=["#4A8B9C", "#B8844C"], height=280)

    st.download_button(
        "Exportar histórico completo (CSV)",
        serie.drop(columns=["ts"]).to_csv(index=False).encode("utf-8"),
        file_name="historico_sistema.csv",
        mime="text/csv",
        key="csv_geral",
    )


# ---------------------------------------------------------------
# TELA DO COMPUTADOR DO PAINEL (DETALHES)
# ---------------------------------------------------------------
@st.cache_data(ttl=10, show_spinner=False)
def top_processos(total_bytes):
    agrupado = {}
    for p in psutil.process_iter(["name", "memory_info"]):
        try:
            mi = p.info["memory_info"]
            if mi is None:
                continue
            item = agrupado.setdefault(p.info["name"] or "?", {"mem": 0, "qtd": 0})
            item["mem"] += mi.rss
            item["qtd"] += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    linhas = [
        {"Programa": nome, "Processos": it["qtd"], "RAM (GB)": round(it["mem"] / 1024 ** 3, 2),
         "% da RAM": round(it["mem"] / total_bytes * 100, 1)}
        for nome, it in agrupado.items()
    ]
    linhas.sort(key=lambda x: x["RAM (GB)"], reverse=True)
    return linhas[:10]


def seletor_periodo(chave):
    escolha = st.radio("Período", list(PERIODOS), horizontal=True, key=chave, index=1)
    return PERIODOS[escolha]


@st.fragment(run_every=intervalo)
def painel_pc():
    l, _, _, _ = motor.ver()
    if not l:
        st.info("Coletando os primeiros dados...")
        return
    cfg = carregar_config()
    cpu, ram, disco = l["cpu"], l["ram"], l["disco"]

    nucleos = psutil.cpu_count(logical=False)
    threads = psutil.cpu_count(logical=True)
    freq = psutil.cpu_freq()
    texto_cpu = f"{nucleos} núcleos / {threads} threads"
    if freq:
        texto_cpu += f" · {freq.current / 1000:.1f} GHz"
    texto_ram = f"{gb(l['mem_used'])} GB usados de {gb(l['mem_total'])} GB · {gb(l['mem_avail'])} GB livres"
    texto_disco = f"{gb(l['disco_used'])} GB usados de {gb(l['disco_total'])} GB · {gb(l['disco_free'])} GB livres"

    uptime = time.time() - psutil.boot_time()
    st.markdown(
        f'<span class="chip">{e(l["nome"])}</span>'
        f'<span class="chip">{e(platform.system())} {e(platform.release())}</span>'
        f'<span class="chip">Ligado há {fmt_duracao(uptime)}</span>'
        f'<span class="chip">Atualizado às {datetime.datetime.fromtimestamp(l["ts"]):%H:%M:%S}</span>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.markdown(html_recurso("", "CPU", cpu, texto_cpu, nivel_de(cpu, cfg)), unsafe_allow_html=True)
    c2.markdown(html_recurso("", "Memória RAM", ram, texto_ram, nivel_de(ram, cfg)), unsafe_allow_html=True)
    c3.markdown(html_recurso("", ROTULO_DISCO, disco, texto_disco, nivel_de(disco, cfg)), unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="sec-header">Unidades de disco</div>', unsafe_allow_html=True)
    discos = tabela_discos()
    if not discos.empty:
        st.dataframe(
            discos, hide_index=True, use_container_width=True,
            column_config={"Usado (%)": st.column_config.ProgressColumn(
                "Usado (%)", min_value=0, max_value=100, format="%.0f%%")},
        )


def secao_pc_extras():
    l, _, _, _ = motor.ver()
    if not l:
        return
    aba_des, aba_proc, aba_rede, aba_al = st.tabs(
        ["Desempenho", "Processos", "Rede", "Alertas"]
    )
    with aba_des:
        seg = seletor_periodo("per_pc")
        resumo = ler_resumo(ID_LOCAL, seg)
        serie = ler_serie(ID_LOCAL, seg)
        if resumo is None or serie.empty:
            st.caption("Ainda não há medições neste período.")
        else:
            m1, m2, m3, m4 = st.columns(4)
            m1.markdown(html_kpi("CPU média", f"{resumo['cpu_med']:.1f}%"), unsafe_allow_html=True)
            m2.markdown(html_kpi("CPU pico", f"{resumo['cpu_max']:.1f}%"), unsafe_allow_html=True)
            m3.markdown(html_kpi("RAM média", f"{resumo['ram_med']:.1f}%"), unsafe_allow_html=True)
            m4.markdown(html_kpi("RAM pico", f"{resumo['ram_max']:.1f}%"), unsafe_allow_html=True)
            st.write("")
            st.area_chart(serie.set_index("Hora")[["CPU", "RAM"]], color=["#5278A8", "#7E74A8"], height=300)
            st.download_button(
                "Exportar este período (CSV)",
                serie.drop(columns=["ts"]).to_csv(index=False).encode("utf-8"),
                file_name="historico_pc.csv", mime="text/csv", key="csv_pc",
            )
    with aba_proc:
        st.caption("Programas que mais usam memória (processos com o mesmo nome são somados).")
        st.dataframe(
            pd.DataFrame(top_processos(l["mem_total"])), hide_index=True, use_container_width=True,
            column_config={"% da RAM": st.column_config.ProgressColumn(
                "% da RAM", min_value=0, max_value=100, format="%.1f%%")},
        )
    with aba_rede:
        r1, r2, r3 = st.columns(3)
        if l["conectado"]:
            r1.markdown(html_kpi("Internet", f"Conectado · {l['ping']} ms", "", "", COR["normal"]), unsafe_allow_html=True)
        else:
            r1.markdown(html_kpi("Internet", "Sem conexão", "", "", COR["critico"]), unsafe_allow_html=True)
        r2.markdown(html_kpi("Download", f"{l['down']:.1f} KB/s"), unsafe_allow_html=True)
        r3.markdown(html_kpi("Upload", f"{l['up']:.1f} KB/s"), unsafe_allow_html=True)
        st.write("")
        seg = seletor_periodo("per_rede")
        serie = ler_serie(ID_LOCAL, seg)
        if not serie.empty:
            st.area_chart(serie.set_index("Hora")[["Download", "Upload"]],
                          color=["#4A8B9C", "#B8844C"], height=280)
    with aba_al:
        aba_alertas(ID_LOCAL)


# ---------------------------------------------------------------
# TELA DE APARELHO REMOTO (DETALHES)
# ---------------------------------------------------------------
@st.fragment(run_every=intervalo)
def painel_remoto_status(disp):
    l, _, _, _ = motor.ver()
    if not l:
        st.info("Coletando os primeiros dados...")
        return
    cfg = carregar_config()
    r = l["remotos"].get(disp["nome"])
    if r is None:
        st.info("Primeira verificação em instantes...")
        return

    online, dados = r["online"], r["dados"]
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(html_kpi("Status", "Online" if online else "Offline", "", "",
                         COR["normal"] if online else COR["critico"]), unsafe_allow_html=True)
    k2.markdown(html_kpi("Resposta", f"{r['ms']} ms" if online else "—"), unsafe_allow_html=True)
    k3.markdown(html_kpi("Endereço IP", disp["ip"]), unsafe_allow_html=True)
    k4.markdown(html_kpi("Setor", disp["setor"]), unsafe_allow_html=True)
    st.write("")

    if not disp.get("agente"):
        st.info(
            "Este aparelho é monitorado só por ping. Para ver CPU, RAM e disco, "
            "instale o **agente** nele (`agente.py`) e marque **Tem o agente instalado** em Editar aparelho."
        )
        return

    if not dados:
        st.warning(r["erro"] or "O agente não respondeu.")
        return

    cpu, ram, disco = float(dados["cpu"]), float(dados["ram"]), float(dados["disco"])
    st.markdown(
        f'<span class="chip">{e(dados.get("nome", disp["nome"]))}</span>'
        f'<span class="chip">{e(dados.get("sistema", "?"))}</span>'
        f'<span class="chip">Ligado há {fmt_duracao(dados.get("uptime") or 0)}</span>',
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    c1.markdown(html_recurso("", "CPU", cpu, "Uso do processador", nivel_de(cpu, cfg)), unsafe_allow_html=True)
    c2.markdown(html_recurso("", "Memória RAM", ram,
                             f"{gb(dados.get('mem_used') or 0)} GB usados de {gb(dados.get('mem_total') or 0)} GB",
                             nivel_de(ram, cfg)), unsafe_allow_html=True)
    c3.markdown(html_recurso("", "Armazenamento", disco,
                             f"{gb(dados.get('disco_used') or 0)} GB usados de {gb(dados.get('disco_total') or 0)} GB",
                             nivel_de(disco, cfg)), unsafe_allow_html=True)


def secao_remoto_extras(disp):
    aba_hist, aba_al = st.tabs(["Histórico", "Alertas"])
    with aba_hist:
        if not disp.get("agente"):
            st.caption("Histórico de CPU/RAM disponível apenas para aparelhos com o agente instalado.")
        else:
            seg = seletor_periodo(f"per_{disp['nome']}")
            resumo = ler_resumo(disp["nome"], seg)
            serie = ler_serie(disp["nome"], seg)
            if resumo is None or serie.empty:
                st.caption("Ainda não há medições neste período.")
            else:
                m1, m2, m3, m4 = st.columns(4)
                m1.markdown(html_kpi("CPU média", f"{resumo['cpu_med']:.1f}%"), unsafe_allow_html=True)
                m2.markdown(html_kpi("CPU pico", f"{resumo['cpu_max']:.1f}%"), unsafe_allow_html=True)
                m3.markdown(html_kpi("RAM média", f"{resumo['ram_med']:.1f}%"), unsafe_allow_html=True)
                m4.markdown(html_kpi("RAM pico", f"{resumo['ram_max']:.1f}%"), unsafe_allow_html=True)
                st.write("")
                st.area_chart(serie.set_index("Hora")[["CPU", "RAM"]], color=["#5278A8", "#7E74A8"], height=280)
    with aba_al:
        aba_alertas(disp["nome"])


def remover_aparelho(nome):
    salvar_dispositivos([d for d in carregar_dispositivos() if d["nome"] != nome])
    st.session_state.tela = None


# ---------------------------------------------------------------
# NAVEGAÇÃO ENTRE AS TELAS
# ---------------------------------------------------------------
tela = st.session_state.tela

if tela is not None:
    if st.button("← Voltar ao dashboard", key="voltar", type="secondary"):
        st.session_state.tela = None
        st.rerun()

if tela is None:
    hoje = datetime.datetime.now().strftime("%d/%m/%Y")
    _, _, _, pausa_ate = motor.ver()
    dot_cls = "wait" if time.time() < pausa_ate else "on"
    status_txt = "Avisos pausados" if time.time() < pausa_ate else "Monitoramento ativo"
    st.markdown(
        f'<div class="hero">'
        f'<div class="hero-left"><h1>System Monitor</h1>'
        f'<p>Visão unificada de infraestrutura, servidores e dispositivos na rede</p></div>'
        f'<div class="hero-pills">'
        f'<span class="hero-pill"><span class="dot {dot_cls}" style="margin-right:0"></span>{status_txt}</span>'
        f'<span class="hero-pill">{e(platform.node())}</span>'
        f'<span class="hero-pill">{hoje}</span>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    tab_dash, tab_aparelhos, tab_alertas, tab_hist = st.tabs(
        ["Dashboard", "Aparelhos", "Alertas", "Histórico"]
    )
    with tab_dash:
        dashboard_principal()
    with tab_aparelhos:
        aba_aparelhos()
    with tab_alertas:
        aba_alertas(None)
    with tab_hist:
        aba_historico_geral()

elif tela == ID_LOCAL:
    st.markdown(
        f'<div class="hero"><div class="hero-left"><h1>{e(platform.node())}</h1>'
        f'<p>Este computador, onde o painel está rodando</p></div></div>',
        unsafe_allow_html=True,
    )
    painel_pc()
    st.write("")
    secao_pc_extras()

else:
    escolhido = next((d for d in carregar_dispositivos() if d["nome"] == tela), None)
    if escolhido is None:
        st.session_state.tela = None
        st.rerun()
    st.markdown(
        f'<div class="hero"><div class="hero-left"><h1>{e(escolhido["nome"])}</h1>'
        f'<p>{e(escolhido["tipo"])} · {e(escolhido["setor"])}</p></div></div>',
        unsafe_allow_html=True,
    )
    painel_remoto_status(escolhido)
    st.write("")
    secao_remoto_extras(escolhido)

    st.divider()
    if st.button("Editar aparelho"):
        apagar_chaves("ed_")
        dialogo_editar(escolhido["nome"])
    with st.expander("Remover este aparelho"):
        confirmar = st.checkbox("Sim, quero remover este aparelho do monitoramento")
        if st.button("Remover", disabled=not confirmar):
            remover_aparelho(escolhido["nome"])
            st.rerun()

st.divider()
st.caption("System Monitor · Python, Psutil & Streamlit")
#py -m streamlit run app.py