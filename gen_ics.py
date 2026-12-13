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

# Rotina de estudos 2027: seg a sex 7h30-8h30, sábado bloco de 2h (dia inteiro, sem horário fixo)
FASES = [
    ("2026-12-14", "2027-03-31", "Fundamentos, ética e SUAS"),
    ("2027-04-01", "2027-06-30", "Políticas sociais"),
    ("2027-07-01", "2027-09-30", "Questões FGV e Cesgranrio"),
    ("2027-10-01", "2027-12-31", "Revisão + edital aberto"),
]
for i, (ini, fim, tema) in enumerate(FASES):
    until = d8(fim) + "T235959Z"
    first = dt.date.fromisoformat(ini)
    def first_wd(wd):  # 0=seg
        return first + dt.timedelta(days=(wd - first.weekday()) % 7)
    s = first_wd(0)
    ev(f"rotina-ss-{i}", f"📚 SS · {tema}", s.strftime("%Y%m%d") + "T073000", s.strftime("%Y%m%d") + "T083000",
       rrule=f"FREQ=WEEKLY;BYDAY=MO,TU,WE;UNTIL={until}", desc="20 min de teoria + 40 min de questões.\n" + SITE + "estudos.html",
       alarm="-PT10M")
    s = first_wd(3)
    ev(f"rotina-leg-{i}", "⚖️ Legislação social (SUAS, LOAS, ECA, 8.662)", s.strftime("%Y%m%d") + "T073000", s.strftime("%Y%m%d") + "T083000",
       rrule=f"FREQ=WEEKLY;BYDAY=TH;UNTIL={until}", desc=SITE + "estudos.html", alarm="-PT10M")
    s = first_wd(4)
    ev(f"rotina-pt-{i}", "✍️ Português", s.strftime("%Y%m%d") + "T073000", s.strftime("%Y%m%d") + "T083000",
       rrule=f"FREQ=WEEKLY;BYDAY=FR;UNTIL={until}", desc=SITE + "estudos.html", alarm="-PT10M")
    s = first_wd(5)
    ev(f"rotina-sab-{i}", "🧪 Bloco de 2h: prova antiga + correção", s.strftime("%Y%m%d"), (s + dt.timedelta(days=1)).strftime("%Y%m%d"),
       allday=True, rrule=f"FREQ=WEEKLY;BYDAY=SA;UNTIL={until}", desc="Sem horário fixo. Cronometre e corrija os erros.\n" + SITE + "estudos.html",
       alarm="PT9H")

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
