#!/usr/bin/env python3
"""Gera agenda.ics a partir de data/concursos.json + rotina de estudos.
Uso: python3 gen_ics.py   (roda na raiz do repo)"""
import json, datetime as dt

D = json.load(open("data/concursos.json"))
TZ = "America/Sao_Paulo"
NOW = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
SITE = "https://littlepequeno.github.io/radar-ss-rj/"
L = []

def esc(s): return str(s).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
def d8(s): return s.replace("-", "")
def nextday(s): return (dt.date.fromisoformat(s) + dt.timedelta(days=1)).strftime("%Y%m%d")

def ev(uid, summary, start, end, allday=False, rrule=None, desc="", url="", alarm=None):
    L.append("BEGIN:VEVENT")
    L.append(f"UID:{uid}@radar-ss-rj")
    L.append(f"DTSTAMP:{NOW}")
    if allday:
        L.extend([f"DTSTART;VALUE=DATE:{start}", f"DTEND;VALUE=DATE:{end}"])
    else:
        L.extend([f"DTSTART;TZID={TZ}:{start}", f"DTEND;TZID={TZ}:{end}"])
    if rrule: L.append(f"RRULE:{rrule}")
    L.append(f"SUMMARY:{esc(summary)}")
    if desc: L.append(f"DESCRIPTION:{esc(desc)}")
    if url: L.append(f"URL:{url}")
    if alarm:
        L.extend(["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(summary)}", f"TRIGGER:{alarm}", "END:VALARM"])
    L.append("END:VEVENT")

L += ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Radar SS-RJ//PT-BR", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
      "X-WR-CALNAME:Radar SS·RJ", f"X-WR-TIMEZONE:{TZ}", "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
      "BEGIN:VTIMEZONE", f"TZID:{TZ}", "BEGIN:STANDARD", "DTSTART:19700101T000000",
      "TZOFFSETFROM:-0300", "TZOFFSETTO:-0300", "TZNAME:-03", "END:STANDARD", "END:VTIMEZONE"]

# Rotina de estudos: plano ideal da fila do curso (data/curso.json), sem faltas, a partir de 14/12/2026.
# O app usa fila (aula não vista espera); o calendário mostra o plano ideal.
CUR = json.load(open("data/curso.json"))
filas = {f: [b for b in CUR["blocos"] if b["fila"] == f] for f in ("ss", "pt", "sab")}
idx = {"ss": 0, "pt": 0, "sab": 0}
fast = lambda mi: max(5, round(mi / CUR.get("velocidade", 1.5)))
dia, fim = dt.date(2026, 12, 14), dt.date(2027, 12, 31)
while dia <= fim:
    w = dia.weekday()  # 0=seg
    f = "ss" if w <= 3 else "pt" if w == 4 else "sab" if w == 5 else None
    if f:
        b = filas[f][idx[f]] if idx[f] < len(filas[f]) else None
        idx[f] += 1
        if b:
            a = b["aulas"]
            tit = a[0]["aula"] + (f" + {len(a)-1}" if len(a) > 1 else "")
            desc = f"Módulo {a[0]['mod']} · {a[0]['modulo']}\n" + "\n".join(f"• {x['aula']} ({fast(x['min'])} min em 1,5x)" for x in a) + "\nResto da sessão: questões.\n" + SITE + "foco.html"
        else:
            tit = {"ss": "Questões de revisão", "pt": "Português: prova antiga", "sab": "Prova antiga cronometrada"}[f]
            desc = "Banco de Provas do curso.\n" + SITE + "foco.html"
        emoji = {"ss": "📚", "pt": "✍️", "sab": "🧪"}[f]
        ds = dia.strftime("%Y%m%d")
        if f == "sab":
            ev(f"plano-{ds}", f"{emoji} {tit}", ds, (dia + dt.timedelta(days=1)).strftime("%Y%m%d"), allday=True, desc="Bloco de 2h, sem horário fixo.\n" + desc, alarm="PT9H")
        else:
            ev(f"plano-{ds}", f"{emoji} {tit}", ds + "T073000", ds + "T083000", desc=desc, alarm="-PT10M")
    dia += dt.timedelta(days=1)

# Prazos e alertas dos concursos
for c in D["concursos"]:
    relevante = c.get("quero") or c.get("trilha", "ss") == "ss" or (c.get("filtro", {}).get("veredito") in ("sim", "talvez"))
    if not relevante: continue
    star = "★ " if c.get("quero") else ""
    if c.get("inscricoes_ate"):
        ev(f"insc-{c['id']}", f"⏳ {star}Último dia de inscrição: {c['nome']}", d8(c["inscricoes_ate"]), nextday(c["inscricoes_ate"]),
           allday=True, desc=c.get("link", ""), url=c.get("link", ""), alarm="-P3D")
    if c.get("prova"):
        ev(f"prova-{c['id']}", f"📝 {star}Prova: {c['nome']}", d8(c["prova"]), nextday(c["prova"]),
           allday=True, desc=c.get("link", ""), url=c.get("link", ""), alarm="-P7D")
    if c.get("quero"):
        for e in c.get("eventos", []):
            if e["status"] == "aberto":
                ev(f"edital-{c['id']}-{d8(e['data'])}", f"🚨 Edital publicado: {c['nome']}", d8(e["data"]), nextday(e["data"]),
                   allday=True, desc=e["texto"] + "\n" + e.get("fonte", ""), url=e.get("fonte", ""), alarm="PT9H")

L.append("END:VCALENDAR")
# linhas longas: dobra em 75 octetos (RFC 5545)
out = []
for line in L:
    b = line.encode("utf-8")
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode("utf-8")); b = b" " + b[cut:]
    out.append(b.decode("utf-8"))
open("agenda.ics", "w", newline="").write("\r\n".join(out) + "\r\n")
print("agenda.ics:", sum(1 for x in L if x == "BEGIN:VEVENT"), "eventos")
