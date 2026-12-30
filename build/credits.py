#!/usr/bin/env python3
"""Reads CREDITS.md and writes it into dead-ends.jsx as CRED6, so the credits in the game always match. Run by build.sh."""
import json, re, sys
md, jsx = "CREDITS.md", "dead-ends.jsx"
c = open(md, encoding="utf-8").read()
plain = lambda s: re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s).replace("**", "").replace("*", "").strip()
role = lambda s: re.sub(r"\s*\(`art[^)]*\)", "", plain(s))
def rows(head):
    part = c.split("\n## " + head, 1)[1].split("\n## ", 1)[0]; out = []
    for l in part.split("\n"):
        if l.startswith("|") and not re.match(r"\|\s*(---|In the game)", l): out.append([q.strip() for q in l.strip().strip("|").split("|")])
    return out
lic = lambda s: (re.search(r"CC0|CC BY(?:-[A-Z]+)*(?: \d\.\d)?", s) or [""])[0]
music, sounds = [], []
for r in rows("Music"):
    t = re.split(r"\. Non-commercial only", plain(r[1]))[0] 
    for q in re.split(r"(?<=\)) and ", t): # "title by somebody (license), what was done to it"
        m = re.match(r"(.+) by (.+?) \((CC[^)]*)\)(.*)$", q); music.append([role(r[0]), m[2], m[1].replace('"', "").replace(".aiff", ""), m[3] + m[4]] if m else [role(r[0]), q, "", ""])
for r in rows("Sounds"):
    r += [""] * (4 - len(r)); who = plain(r[2]); t = re.sub(r"\.(wav|mp3|flac|aiff|m4a)$", "", re.sub(r" \(Freesound \d+\)", "", plain(r[1])), flags=re.I)
    if not who: who, t = t, ""
    sounds.append([role(r[0]).replace(", some pitched up", ""), who, t, "CC BY 4.0 or CC BY-SA 4.0" if "says both" in r[3] else lic(plain(r[3]))])
assert len(music) > 10 and len(sounds) > 60, (len(music), len(sounds))
s = open(jsx, encoding="utf-8").read()
new, n = re.subn(r"/\*CRED6\*/.*?/\*END6\*/", lambda m: "/*CRED6*/" + json.dumps({"music": music, "sounds": sounds}, ensure_ascii=False) + "/*END6*/", s, flags=re.S)
assert n == 1, n
if new != s: open(jsx, "w", encoding="utf-8").write(new); print("credits in the game updated from CREDITS.md")
