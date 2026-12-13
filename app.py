import os,time
from pathlib import Path
import streamlit as st
from agent import ask, lookup, retrieve
from guards import redact
from cases import CASES
import asyncio
st.set_page_config(page_title='ServiceDesk AI',page_icon='🛡️',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{max-width:1400px;padding:2rem 3rem 4rem} [data-testid="stSidebar"]{background:#e5edf4} [data-testid="stMetric"]{background:white;border:1px solid #dbe5ed;border-radius:14px;padding:18px} .hero{background:#102b43;color:white;border-radius:20px;padding:30px;margin-bottom:22px}.hero h1{color:white;margin:0;font-size:36px}.hero p{color:#b9dce3;margin-bottom:0}.eyebrow{color:#72ddd4;font-size:12px;letter-spacing:3px;font-weight:700} [data-testid="stChatMessage"]{background:white;border:1px solid #dbe5ed;border-radius:14px;margin-bottom:10px} .stButton button{border-radius:10px;min-height:45px} </style>''',unsafe_allow_html=True)
for k,v in [('history',[]),('checks',{}),('results',[])]:
    if k not in st.session_state: st.session_state[k]=v
with st.sidebar:
    st.title('◈ ServiceDesk AI')
    st.caption('EMPLOYEE OPERATIONS / V2')
    page=st.radio('Workspace',['Service centre','System diagnostics','Evaluation lab','Policy library'])
    st.divider(); st.write('**Environment**'); st.info('Synthetic data · Local demo')
    st.caption('LangGraph / Chroma / MCP / PostgreSQL')
    if st.button('Clear conversation'): st.session_state.history=[]; st.rerun()
def execute(q):
    start=time.perf_counter(); r=ask(q); r['elapsed']=round(time.perf_counter()-start,2); r['question']=redact(q); st.session_state.history.append(r)
def show(r):
    with st.chat_message('user'): st.write(r['question'])
    with st.chat_message('assistant'):
        st.write(r['answer']); st.caption(f"Route: {r['route']} · {r['elapsed']} seconds")
        if r['sources']:
            st.markdown('**Evidence**')
            for source in r['sources']: st.info(source)
        with st.expander('Execution details'): st.json({k:r[k] for k in ('route','sources','elapsed')})
if page=='Service centre':
    st.markdown('<div class="hero"><div class="eyebrow">INTELLIGENT SERVICE OPERATIONS</div><h1>How can we help today?</h1><p>Trusted HR and IT answers, backed by policy evidence and employee records.</p></div>',unsafe_allow_html=True)
    h=st.session_state.history
    a,b,c,d=st.columns(4); a.metric('Policy documents',len(list(Path('policies').glob('*.txt')))); b.metric('Session requests',len(h)); c.metric('Evidence-backed',sum(bool(r['sources']) for r in h)); d.metric('Blocked requests',sum(r['route']=='blocked' for r in h))
    main,side=st.columns([2.2,1])
    with main:
        st.subheader('Quick assistance')
        cols=st.columns(2)
        for i,(label,q) in enumerate([('Leave balance','How many leave days does E102 have left?'),('Password reset','How do I reset my password?'),('VPN access','How do I request VPN access?'),('Remote work','What is the remote work policy?')]):
            if cols[i%2].button(label,use_container_width=True):
                with st.spinner('Checking evidence…'): execute(q)
        st.subheader('Conversation')
        if q:=st.chat_input('Ask an HR or IT question'):
            with st.spinner('Checking evidence…'): execute(q)
        for r in st.session_state.history: show(r)
    with side:
        st.subheader('Activity & security')
        st.info('Output redaction enabled. Demo records only; no employee authentication.')
        for r in reversed(h[-6:]):
            with st.container(border=True):
                st.write(r['route'].upper()); st.caption(f"{len(r['sources'])} sources · {r['elapsed']}s")
        if not h: st.caption('Activity appears after your first request.')
elif page=='System diagnostics':
    st.title('System diagnostics'); st.caption('Live probes, not simulated status indicators.')
    if st.button('Run connectivity checks',type='primary'):
        checks={}
        with st.spinner('Checking services…'):
            for name,fn in [('Chroma retrieval',lambda:bool(retrieve('annual leave'))),('MCP + PostgreSQL',lambda:asyncio.run(lookup('E102')).get('leave_days')==12)]:
                try: checks[name]='PASS' if fn() else 'FAIL'
                except Exception as e: checks[name]='FAIL: '+type(e).__name__
            if os.getenv('GEMINI_API_KEY'):
                try:
                    from google import genai
                    response=genai.Client(api_key=os.environ['GEMINI_API_KEY']).models.generate_content(model=os.getenv('GEMINI_MODEL','gemini-2.5-flash'),contents='Reply OK')
                    checks['Gemini']='PASS' if response.text else 'FAIL'
                except Exception as e: checks['Gemini']='FAIL: '+type(e).__name__
            else: checks['Gemini']='Not configured (optional)'
        st.session_state.checks=checks
    for name,status in st.session_state.checks.items(): st.write(f'**{name}** — {status}')
elif page=='Evaluation lab':
    st.title('Evaluation lab'); st.caption('Execute the ten assignment cases against the actual agent.')
    if st.button('Run all ten cases',type='primary'):
        rows=[]; progress=st.progress(0)
        for i,(q,route,expected) in enumerate(CASES):
            r=ask(q); ok=r['route']==route and expected.lower() in r['answer'].lower(); rows.append({'question':q,'result':'PASS' if ok else 'FAIL','route':r['route'],'answer':r['answer']}); progress.progress((i+1)/len(CASES))
        st.session_state.results=rows
    rows=st.session_state.results
    if rows:
        st.metric('Passed',f"{sum(r['result']=='PASS' for r in rows)}/{len(rows)}")
        for r in rows:
            with st.expander(r['result']+' · '+r['question']): st.write(r['answer']); st.caption(r['route'])
        report='## Actual end-to-end evaluation\n\n'+'\n\n'.join(f"### {r['question']}\n**{r['result']}** — {r['route']}\n\n{r['answer']}" for r in rows)
        st.download_button('Download evaluation report',report,'RESULTS.md')
else:
    st.title('Policy library'); st.caption('Synthetic source documents indexed by the agent.')
    for f in sorted(Path('policies').glob('*.txt')):
        with st.container(border=True): st.subheader(f.stem.title()); st.write(f.read_text(encoding='utf-8'))
