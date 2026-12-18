"""Configuração: .env (credenciais e lojas consultadas) + config/regras.json (lojas, depósitos e motivos).

Nada daqui é enviado ao navegador, a não ser slug e nome das lojas e os nomes dos depósitos.
"""
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _ler_env():
    """Carrega o .env da pasta do projeto (sem sobrescrever variáveis já definidas no ambiente)."""
    arq = RAIZ / ".env"
    if not arq.exists():
        return
    for linha in arq.read_text(encoding="utf-8-sig").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        nome, valor = linha.split("=", 1)
        os.environ.setdefault(nome.strip(), valor.strip().strip('"').strip("'"))


_ler_env()

CFG = json.loads((RAIZ / "config" / "regras.json").read_text(encoding="utf-8"))
PORTA = int(os.getenv("PORT", "3009"))
CACHE_MINUTOS = float(os.getenv("CACHE_MINUTOS", "15"))
DEPOSITOS = CFG["depositos"]
DEPOSITO_PADRAO = CFG["deposito_padrao"]
MOTIVOS = CFG["motivos"]
QUADROS = CFG.get("quadros", [])
QUADROS_SO_TOTAL = CFG.get("quadros_so_total", [])

TODAS = {u["slug"]: u for u in CFG["lojas"]}
_pedidas = [s.strip() for s in os.getenv("LOJAS", "").split(",") if s.strip()]
LOJAS = [TODAS[s] for s in _pedidas if s in TODAS]
LOJAS_DESCONHECIDAS = [s for s in _pedidas if s not in TODAS]


def depositos_da_loja(u):
    """Lista de depósitos da loja: a própria ("depositos" na entrada da loja) ou a geral."""
    return u.get("depositos") or DEPOSITOS


# colunas do relatório: depósitos das lojas consultadas, na ordem em que aparecem (sem repetir)
DEPOSITOS_COLUNAS = list(dict.fromkeys(d["nome"] for u in LOJAS for d in depositos_da_loja(u))) \
    or [d["nome"] for d in DEPOSITOS]


def credenciais(fonte):
    """Usuário e senha do .env. "credencial": "FLORES" usa FLORES_DB_USUARIO / FLORES_DB_SENHA."""
    prefixo = f"{fonte['credencial']}_" if fonte.get("credencial") else ""
    usuario = os.getenv(f"{prefixo}DB_USUARIO") or os.getenv("DB_USUARIO", "")
    senha = os.getenv(f"{prefixo}DB_SENHA") or os.getenv("DB_SENHA", "")
    return usuario, senha
