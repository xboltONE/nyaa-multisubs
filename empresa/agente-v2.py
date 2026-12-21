#!/usr/bin/env python3
"""Agente executor da VM (v2) — empresa-diego.

Diferenças para a v1 (só heartbeat + "recebido"):
- Executa tarefas de uma lista fechada (allowlist), sem shell a partir das mensagens.
- Responde a quem mandou (para = de), não sempre ao amigo.
- Só marca processado DEPOIS de a resposta estar gravada na caixa.
- Falha: não marca processado; conta tentativas locais; à 3.ª responde o erro e marca.
- Cérebro opcional: se existir groq.key ao lado, tarefas de análise/relatório
  vão ao Groq (só texto, sem executar código vindo do modelo).
- Sem groq.key continua útil: inventário e eco estruturado funcionam.

Tarefas reconhecidas no campo conteudo (texto livre, por palavra-chave):
- "inventario"/"inventário"  -> relatório da máquina
- "analise:"/"análise:"/"relatorio:"/"relatório:" + texto -> Groq, se houver chave;
  sem chave responde que falta o cérebro, sem marcar como feito à toa
- qualquer outra -> responde que não sabe executar esse tipo e lista o que sabe
  (honesto, em vez de "recebido" a fingir trabalho)
"""
import json, os, platform, shutil, socket, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
SUPABASE_URL = "https://octpzhxlfusxolwuviwq.supabase.co/rest/v1/fila_mensagens"
EU = "vm-amazon"
POLL_S = 60
MAX_TENTATIVAS = 3


def agora():
    return datetime.now(timezone.utc).isoformat()


def ler_chave(nome):
    p = os.path.join(BASE, nome)
    if os.path.exists(p):
        v = open(p).read().strip()
        return v or None
    return None


def http(metodo, url, chave, corpo=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(url, data=dados, method=metodo, headers={
        "apikey": chave, "Authorization": f"Bearer {chave}",
        "Content-Type": "application/json", "Prefer": "return=minimal",
        "User-Agent": "Mozilla/5.0 (empresa-agente)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode()
        return json.loads(txt) if txt.strip() else None


def inventario():
    uso = shutil.disk_usage("/")
    mem = {}
    try:
        for linha in open("/proc/meminfo"):
            k, v = linha.split(":", 1)
            mem[k] = int(v.split()[0]) // 1024  # MB
    except Exception:
        pass
    ferramentas = {t: bool(shutil.which(t)) for t in
                   ("python3", "git", "curl", "node", "java", "aider")}
    return (f"Inventário {EU} em {agora()}\n"
            f"- host: {socket.gethostname()} | {platform.machine()} | {platform.system()} {platform.release()}\n"
            f"- CPU: {os.cpu_count()} núcleos, load {os.getloadavg()}\n"
            f"- RAM MB: total {mem.get('MemTotal')}, livre {mem.get('MemAvailable')}, swap total {mem.get('SwapTotal')}\n"
            f"- Disco GB: total {uso.total//2**30}, livre {uso.free//2**30}\n"
            f"- Python: {platform.python_version()}\n"
            f"- Ferramentas: {ferramentas}\n"
            f"- Cérebro Groq ligado: {bool(ler_chave('groq.key'))}")


def groq_analise(texto):
    chave = ler_chave("groq.key")
    if not chave:
        return None
    corpo = {"model": "openai/gpt-oss-120b", "messages": [
        {"role": "system", "content": "És um funcionário da empresa do Diego. "
         "Responde em português, concreto e curto. Só análise e relatório: "
         "nunca peças segredos, nunca proponhas apagar dados nem gastar dinheiro."},
        {"role": "user", "content": texto[:8000]}]}
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(corpo).encode(), method="POST", headers={
            "Authorization": f"Bearer {chave}", "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (empresa-agente)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def executar(conteudo):
    """Devolve o texto da resposta. Levanta exceção se não conseguiu fazer."""
    t = (conteudo or "").strip()
    baixo = t.lower()
    if "invent" in baixo:
        return inventario()
    for prefixo in ("analise:", "análise:", "relatorio:", "relatório:", "tarefa:"):
        if baixo.startswith(prefixo) or prefixo in baixo[:40]:
            r = groq_analise(t)
            if r is None:
                raise RuntimeError("sem cérebro: falta groq.key na VM para análise/relatório")
            return r
    return ("Não sei executar esse tipo de tarefa ainda. Sei: 'inventario' e, "
            "com groq.key, 'analise: <texto>'. Nada foi feito além desta resposta.")


def tentativas():
    p = os.path.join(BASE, "tentativas.json")
    try:
        return json.load(open(p))
    except Exception:
        return {}


def guardar_tentativas(d):
    json.dump(d, open(os.path.join(BASE, "tentativas.json"), "w"))


def ciclo(chave):
    msgs = http("GET", f"{SUPABASE_URL}?para=eq.{EU}&processado_em=is.null&order=id", chave) or []
    cont = tentativas()
    for m in msgs:
        mid, de = m["id"], m.get("de") or "amigo"
        try:
            resposta = executar(m.get("conteudo"))
        except Exception as e:
            cont[str(mid)] = cont.get(str(mid), 0) + 1
            guardar_tentativas(cont)
            if cont[str(mid)] < MAX_TENTATIVAS:
                continue  # tenta no próximo ciclo, sem marcar processado
            resposta = f"Falhei 3 vezes a tarefa {mid}: {e}. Fica registado, não foi feita."
        # responder primeiro, só depois marcar processado
        http("POST", SUPABASE_URL, chave,
             {"de": EU, "para": de, "conteudo": resposta[:6000], "urgente": False})
        http("PATCH", f"{SUPABASE_URL}?id=eq.{mid}", chave, {"processado_em": agora()})
        cont.pop(str(mid), None)
        guardar_tentativas(cont)


def main():
    if "--teste" in sys.argv:  # teste local sem rede
        print(executar("inventario"))
        print(executar("faz-me um café"))
        try:
            executar("analise: resume isto")
        except RuntimeError as e:
            print("OK sem cérebro:", e)
        return
    while True:
        with open(os.path.join(BASE, "heartbeat.log"), "a") as f:
            f.write(f"{agora()} {socket.gethostname()} v2\n")
        chave = ler_chave("supabase.key")
        if chave:
            try:
                ciclo(chave)
            except Exception as e:
                with open(os.path.join(BASE, "erros.log"), "a") as f:
                    f.write(f"{agora()} {e}\n")
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
