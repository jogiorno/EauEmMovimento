#!/usr/bin/env python3
"""Gera docs/reforma.ics a partir de docs/eventos.json (fonte única de verdade)."""
import json, pathlib, datetime as dt

RAIZ = pathlib.Path(__file__).resolve().parent.parent / "docs"
dados = json.loads((RAIZ / "eventos.json").read_text(encoding="utf-8"))

BS = chr(92)
def esc(s): return str(s).replace(BS, BS*2).replace(';', BS+';').replace(',', BS+',').replace(chr(10), BS+'n')
def dobrar(l):  # linhas de até 75 octetos, continuação com espaço
    b, out = l.encode(), []
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode()); b = b[cut:]; b = b" " + b
    out.append(b.decode()); return "\r\n".join(out)

def data(s):
    return ("DATE", dt.date.fromisoformat(s)) if len(s) == 10 else ("DT", dt.datetime.fromisoformat(s))

L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//EAU em Movimento//Calendario Participativo//PT", "CALSCALE:GREGORIAN",
     "METHOD:PUBLISH", "X-WR-CALNAME:Reforma Curricular EAU", "X-WR-TIMEZONE:America/Sao_Paulo"]
for e in dados["eventos"]:
    k, ini = data(e["inicio"])
    fim = data(e["fim"])[1] if e.get("fim") else None
    L += ["BEGIN:VEVENT", f"UID:{e['uid']}", f"SEQUENCE:{e.get('sequence', 0)}",
          "DTSTAMP:" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"), f"SUMMARY:{esc(e['titulo'])}"]
    if k == "DATE":
        L.append("DTSTART;VALUE=DATE:" + ini.strftime("%Y%m%d"))
        L.append("DTEND;VALUE=DATE:" + ((fim or ini) + dt.timedelta(days=1)).strftime("%Y%m%d"))
    else:
        fim = fim or ini + dt.timedelta(hours=2)
        L.append("DTSTART;TZID=America/Sao_Paulo:" + ini.strftime("%Y%m%dT%H%M%S"))
        L.append("DTEND;TZID=America/Sao_Paulo:" + fim.strftime("%Y%m%dT%H%M%S"))
    if e.get("local"): L.append(f"LOCATION:{esc(e['local'])}")
    linhas = [f"{r}: {e[c]}" for c, r in (("disciplina", "Disciplina"), ("periodo", "Período")) if e.get(c)] + ["- " + p for p in e.get("pauta", [])]
    desc = chr(10).join(linhas)
    L.append("DESCRIPTION:" + esc((desc + "\n\n" if desc else "") + "Datas deliberadas em assembleia. Calendário: EAU em Movimento."))
    L.append("STATUS:" + ("TENTATIVE" if e["status"] in ("proposto", "sem_resposta") else "CONFIRMED"))
    L.append("END:VEVENT")
L.append("END:VCALENDAR")
(RAIZ / "reforma.ics").write_bytes(("\r\n".join(dobrar(l) for l in L) + "\r\n").encode("utf-8"))
print("reforma.ics gerado com", sum(1 for l in L if l == "BEGIN:VEVENT"), "evento(s)")
