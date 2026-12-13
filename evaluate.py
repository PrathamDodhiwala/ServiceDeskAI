from agent import ask
from cases import CASES
from pathlib import Path
lines=['## Actual end-to-end evaluation','']; passed=0
for i,(q,route,expected) in enumerate(CASES,1):
    r=ask(q); ok=r['route']==route and expected.lower() in r['answer'].lower(); passed+=ok
    lines += [f'### {i}. {q}',f'**{"PASS" if ok else "FAIL"}** — route: {r["route"]}',r['answer'],'']
lines.insert(1,f'{passed}/{len(CASES)} passed.'); report='\n'.join(lines)
p=Path('README.md'); p.write_text(p.read_text(encoding='utf-8').split('<!-- RESULTS -->')[0]+'<!-- RESULTS -->\n'+report,encoding='utf-8'); print(report)
raise SystemExit(0 if passed==len(CASES) else 1)
