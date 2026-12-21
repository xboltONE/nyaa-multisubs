#!/usr/bin/env python3
"""Rotacao de chaves Gemini do executor da VM (regra fila 167, 2026-12-21).

Diego colou 6 chaves em ~/vm-exec/chaves/gemini1..6.key (chmod 600).
Regra: erro Gemini testa outra chave; 3 tentativas nas 6 desiste.
Nunca imprime, regista nem devolve valores de chave: so indices (1..6).
Stdlib apenas. Uso pelo executor:

    from gemini_rotacao import chamar_gemini
    texto, indice = chamar_gemini(prompt)   # levanta GeminiFalhou apos 3

Verificacao sem gastar quota nem mostrar segredos:
    python3 gemini_rotacao.py --verificar   # existe? permissoes 600? tamanho>0?
"""
import json
import os
import stat
import sys
import urllib.error
import urllib.request

PASTA_CHAVES = os.path.expanduser("~/vm-exec/chaves")
MAX_TENTATIVAS = 3
MODELO = "gemini-flash-lite-latest"
URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
       + MODELO + ":generateContent")


class GeminiFalhou(Exception):
    """3 tentativas esgotadas; mensagem so com indices e codigos HTTP."""


def caminhos_chaves(pasta=PASTA_CHAVES):
    return [os.path.join(pasta, "gemini%d.key" % i) for i in range(1, 7)]


def verificar(pasta=PASTA_CHAVES):
    """Estado de cada ficheiro sem ler o conteudo para fora."""
    estado = []
    for i, caminho in enumerate(caminhos_chaves(pasta), 1):
        try:
            st = os.stat(caminho)
            estado.append({
                "indice": i, "existe": True,
                "permissoes_600": stat.S_IMODE(st.st_mode) == 0o600,
                "tamanho_positivo": st.st_size > 0,
            })
        except OSError:
            estado.append({"indice": i, "existe": False,
                           "permissoes_600": False,
                           "tamanho_positivo": False})
    return estado


def _ler_chave(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read().strip()


def _chamada_http(chave, prompt, timeout):
    corpo = json.dumps(
        {"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(
        URL, data=corpo, method="POST",
        headers={"Content-Type": "application/json",
                 "x-goog-api-key": chave})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dados = json.loads(resp.read().decode("utf-8"))
    return dados["candidates"][0]["content"]["parts"][0]["text"]


def chamar_gemini(prompt, pasta=PASTA_CHAVES, timeout=60, chamada=None):
    """Tenta chaves por ordem; erro passa a seguinte; maximo 3 tentativas.

    Devolve (texto, indice_da_chave). `chamada(chave, prompt, timeout)`
    e injetavel para testes; por omissao faz o pedido HTTPS real.
    """
    if chamada is None:
        chamada = _chamada_http
    erros = []
    tentativas = 0
    for i, caminho in enumerate(caminhos_chaves(pasta), 1):
        if tentativas >= MAX_TENTATIVAS:
            break
        try:
            chave = _ler_chave(caminho)
        except OSError:
            erros.append("chave %d: ficheiro ilegivel" % i)
            continue
        if not chave:
            erros.append("chave %d: vazia" % i)
            continue
        tentativas += 1
        try:
            return chamada(chave, prompt, timeout), i
        except urllib.error.HTTPError as e:
            erros.append("chave %d: HTTP %d" % (i, e.code))
        except Exception as e:  # rede, timeout, resposta inesperada
            erros.append("chave %d: %s" % (i, type(e).__name__))
    raise GeminiFalhou(
        "Gemini desistiu apos %d tentativas (%s)"
        % (tentativas, "; ".join(erros)))


if __name__ == "__main__":
    if "--verificar" in sys.argv:
        estado = verificar()
        print(json.dumps(estado))
        ok = all(e["existe"] and e["permissoes_600"]
                 and e["tamanho_positivo"] for e in estado)
        print("GEMINI_CHAVES_OK" if ok else "GEMINI_CHAVES_PROBLEMA")
        sys.exit(0 if ok else 2)
    print("uso: gemini_rotacao.py --verificar", file=sys.stderr)
    sys.exit(2)
