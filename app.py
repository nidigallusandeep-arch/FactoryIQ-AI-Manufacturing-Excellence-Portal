"""FactoryIQ - exam-ready manufacturing portal. Run: streamlit run app.py."""
import io
import os
import zipfile
from pathlib import Path
import pandas as pd
import streamlit as st
from database import load_data, CUSTOMERS, DEMO_DATE
from assistant import answer_question,choose_route
from rag_pipeline import Retriever
from llm import get_llm

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='FactoryIQ | Manufacturing Excellence',page_icon='🏭',layout='wide',initial_sidebar_state='expanded')
st.markdown("""<style>
.block-container {padding-top:1.6rem; padding-bottom:2rem; max-width:1350px}
[data-testid="stMetric"] {background:rgba(127,155,167,.09); border:1px solid rgba(127,155,167,.22); border-radius:12px; padding:14px}
[data-testid="stSidebar"] {border-right:1px solid rgba(127,155,167,.25)}
</style>""",unsafe_allow_html=True)

@st.cache_data
def data_for(customer): return load_data(customer)

@st.cache_resource(show_spinner=False)
def get_retriever(mode): return Retriever(mode)

def ratio(num,den):
    return f'{100*num/den:.1f}%' if den else 'N/A'

def table(df,label,key):
    st.caption(f'{len(df):,} records')
    st.dataframe(df,hide_index=True,width="stretch")
    st.download_button('Download CSV',df.to_csv(index=False).encode('utf-8'),f'{label}.csv','text/csv',key=key)

def filter_table(df, key):
    c1,c2=st.columns([2,1])
    q=c1.text_input('Search records',key=key+'search',placeholder='Search ID, product, status…')
    allowed=[c for c in ('site','status','health','lifecycle','severity','customer','stage') if c in df.columns]
    if allowed:
        col=allowed[0]
        vals=['All']+sorted(df[col].astype(str).unique().tolist())
        selection=c2.selectbox(col.replace('_',' ').title(),vals,key=key+'filter')
        if selection!='All': df=df.loc[df[col].astype(str)==selection]
    if q.strip():
        matches=df.astype(str).apply(lambda s:s.str.contains(q.strip(),case=False,regex=False)).any(axis=1)
        df=df.loc[matches]
    return df

def stat(c,label,value,help=None): c.metric(label,value,help=help)

def alert_frame(t):
    out=[]
    for _,r in t['projects'].query("status == 'Delayed'").iterrows():
        out.append(('Project delay',r.project_id,r.site,r.delay_reason,'High'))
    for _,r in t['inventory'].query("available_units < min_stock").iterrows():
        out.append(('Low stock',r.lot_id,r.site,f'{r.available_units} available / {r.min_stock} minimum','Medium'))
    for _,r in t['quality_events'].query("severity == 'High' and status != 'Closed'").iterrows():
        out.append(('Open high-severity NCR',r.ncr_id,r.site,r.issue,'High'))
    for _,r in t['certifications'].query("status != 'Valid'").iterrows():
        out.append(('Certification',r.cert_id,r.site,r.status+' • '+r.expiry_date,'High' if r.status=='Expired' else 'Medium'))
    for _,r in t['shipments'].query("status == 'Exception'").iterrows():
        out.append(('Shipment exception',r.shipment_id,r.origin_site,r.exception_reason,'High'))
    return pd.DataFrame(out,columns=['Alert','Record','Site','Reason','Priority'])

with st.sidebar:
    st.title('FactoryIQ')
    st.caption('Manufacturing Excellence Portal')
    page=st.radio('Navigate',['Overview','Program Tracking','Production','Quality & Compliance','Supply Chain','After-Sales','Documents','Risk & Reports','AI Assistant'],label_visibility='collapsed')
    st.divider()
    role=st.selectbox('Role preview',['Internal operations','Customer preview'])
    customer=st.selectbox('Customer account',CUSTOMERS) if role=='Customer preview' else None
    st.caption('Demo role switch, not secure authentication.')
    st.divider()
    st.caption('Snapshot: 22 Dec 2026 • fictional data')
    st.caption('Developed by Nidigallu Sandeep')

t=data_for(customer)
p=t['projects']; prod=t['production']; q=t['quality_events']; inv=t['inventory']; cases=t['service_cases']
if st.session_state.get('scope') != (role,customer):
    st.session_state['scope']=(role,customer)
    st.session_state['history']=[]

st.title(page)
st.caption(f'{customer or "All demo programs"}  |  Sample manufacturing data  |  {DEMO_DATE}')

if page=='Overview':
    c=st.columns(4)
    stat(c[0],'Programs',len(p))
    stat(c[1],'Delayed projects',int((p.status=='Delayed').sum()))
    stat(c[2],'Output attainment',ratio(prod.output_units.sum(),prod.target_units.sum()),'Output units ÷ target units')
    stat(c[3],'Yield proxy',ratio((prod.output_units-prod.defect_units).sum(),prod.output_units.sum()),'Output excluding defective units ÷ output units')
    l,r=st.columns([3,2])
    with l:
        st.subheader('Output vs plan')
        daily=prod.groupby('production_date')[['target_units','output_units']].sum().rename(columns={'target_units':'Planned','output_units':'Actual'})
        st.bar_chart(daily)
    with r:
        st.subheader('Project health')
        health=p.health.value_counts().reindex(['Green','Yellow','Red'],fill_value=0)
        st.bar_chart(health.rename('Projects'))
    c=st.columns(3)
    stat(c[0],'Open quality events',int((q.status!='Closed').sum()))
    stat(c[1],'Low-stock lots',int((inv.available_units<inv.min_stock).sum()))
    stat(c[2],'Open service cases',int((cases.status!='Resolved').sum()))
    st.subheader('Attention required')
    table(alert_frame(t).head(15),'overview_alerts','overview_alerts')
elif page=='Program Tracking':
    c=st.columns(3)
    stat(c[0],'Programs',len(p)); stat(c[1],'At risk',int((p.status=='At Risk').sum())); stat(c[2],'Delayed',int((p.status=='Delayed').sum()))
    a,b,c,d=st.tabs(['Portfolio','Milestones','Work orders','Engineering artifacts'])
    with a: table(filter_table(p,'pr'),'projects','projects')
    with b:
        ms=t['milestones'].copy()
        ms['overdue']=(ms.planned_date<DEMO_DATE)&(ms.status!='Complete')
        table(filter_table(ms,'ms'),'milestones','milestones')
    with c: table(filter_table(t['work_orders'],'wo'),'work_orders','work_orders')
    with d: table(filter_table(t['artifacts'],'art'),'artifacts','artifacts')
elif page=='Production':
    site=st.selectbox('Site',['All']+sorted(prod.site.unique().tolist()),key='prodsite')
    f=prod if site=='All' else prod.loc[prod.site==site]
    c=st.columns(4)
    stat(c[0],'Output units',f'{f.output_units.sum():,}')
    stat(c[1],'Plan attainment',ratio(f.output_units.sum(),f.target_units.sum()))
    stat(c[2],'Yield proxy',ratio((f.output_units-f.defect_units).sum(),f.output_units.sum()))
    stat(c[3],'Capacity utilization',ratio(f.output_units.sum(),f.capacity_units.sum()))
    l,r=st.columns(2)
    with l:
        st.subheader('Output by date')
        st.line_chart(f.groupby('production_date')[['target_units','output_units']].sum())
    with r:
        st.subheader('Defect units by machine')
        st.bar_chart(f.groupby('machine').defect_units.sum().sort_values(ascending=False))
    table(filter_table(f,'prod'),'production','production')
elif page=='Quality & Compliance':
    a,b,c=st.tabs(['Inspections','NCR / CAPA','Certificates'])
    with a:
        ins=t['inspections']; x=st.columns(3)
        stat(x[0],'Inspected units',int(ins.inspected_units.sum()))
        stat(x[1],'Defective units',int(ins.defect_units.sum()))
        stat(x[2],'Unit pass proxy',ratio((ins.inspected_units-ins.defect_units).sum(),ins.inspected_units.sum()))
        st.subheader('Defect mode counts')
        st.bar_chart(ins.loc[ins.defect_units>0].groupby('defect_mode').defect_units.sum().sort_values(ascending=False))
        table(filter_table(ins,'ins'),'inspections','inspections')
    with b:
        table(filter_table(q,'qe'),'quality_events','quality_events')
    with c:
        cert=t['certifications']
        if customer: st.info('Global certification records are internal-only in this preview.')
        else: table(filter_table(cert,'cert'),'certifications','certifications')
elif page=='Supply Chain':
    c=st.columns(3)
    stat(c[0],'Available units',f'{inv.available_units.sum():,}'); stat(c[1],'Low-stock lots',int((inv.available_units<inv.min_stock).sum()))
    stat(c[2],'Shipment exceptions',int((t['shipments'].status=='Exception').sum()))
    a,b,c,d=st.tabs(['Inventory','Purchase orders','Suppliers','Shipments'])
    with a:
        view=inv.assign(low_stock=inv.available_units<inv.min_stock)
        if st.checkbox('Low stock only'): view=view.loc[view.low_stock]
        table(filter_table(view,'inv'),'inventory','inventory')
    with b: table(filter_table(t['purchase_orders'],'po'),'purchase_orders','purchase_orders')
    with c:
        if customer: st.info('Supplier scorecards are internal-only in this preview.')
        else: table(filter_table(t['suppliers'],'sup'),'suppliers','suppliers')
    with d: table(filter_table(t['shipments'],'shp'),'shipments','shipments')
elif page=='After-Sales':
    c=st.columns(3)
    stat(c[0],'RMA cases',len(cases)); stat(c[1],'Unresolved cases',int((cases.status!='Resolved').sum()))
    mean=cases.resolution_days.mean()
    stat(c[2],'Average resolution',f'{mean:.1f} days' if pd.notna(mean) else 'N/A')
    st.subheader('Cases by status')
    st.bar_chart(cases.status.value_counts().rename('Cases'))
    table(filter_table(cases,'rma'),'service_cases','service_cases')
    st.subheader('Spare part availability')
    spare=inv.groupby(['part_id','part_name'],as_index=False).available_units.sum()
    table(filter_table(spare,'spare'),'spare_parts','spare_parts')
elif page=='Documents':
    st.subheader('Knowledge library')
    docq=st.text_input('Find a policy',placeholder='Warranty, inventory, quality…')
    docs=[f for f in sorted((ROOT/'documents').glob('*.pdf')) if docq.casefold() in f.stem.replace('_',' ').casefold()]
    for f in docs:
        cols=st.columns([4,1])
        cols[0].write(f.stem[3:].replace('_',' ').title())
        cols[1].download_button('PDF',f.read_bytes(),f.name,'application/pdf',key=f.name)
    if not docs: st.info('No matching documents.')
    st.subheader('Engineering artifact index')
    table(filter_table(t['artifacts'],'docart'),'artifact_index','artifact_index')
elif page=='Risk & Reports':
    st.info('Risk flags are rule-based indicators, not a trained predictive model or live alerts.')
    alerts=alert_frame(t)
    table(filter_table(alerts,'risk'),'risk_alerts','risk_alerts')
    st.subheader('Export scoped data')
    selected=st.multiselect('Reports to include',list(t),default=['projects','production','inventory'])
    if selected:
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            for name in selected: z.writestr(name+'.csv',t[name].to_csv(index=False))
        st.download_button('Download CSV report package',buf.getvalue(),'factoryiq_reports.zip','application/zip')
else:
    st.write('Ask about manufacturing policies, or query the selected manufacturing records.')
    # Deliberate opt-in to network/API. A first-time embedding model download can be large.
    col1,col2,col3=st.columns(3)
    mode=col1.selectbox('Answer mode',['Auto','Documents','Records / SQL'])
    search_setting=col2.selectbox('Document retrieval',['Keyword (offline)','Semantic (HF + FAISS)'])
    ai=col3.checkbox('Enable Groq LLM',value=False,help='Sends your question and relevant synthetic data to Groq. Requires API key.')
    if ai: st.caption('Groq mode sends questions, retrieved passages or scoped query results to Groq.')
    else: st.caption('Offline mode uses retrieved passages and fixed SQL templates; no generated LLM response.')
    samples=['What is the warranty period?','What is NCR and CAPA?','Which projects are delayed?','Which lots have low stock?','Which machine has the highest defects?','How many projects are there?']
    with st.expander('Example questions'):
        st.markdown('\n'.join('- '+x for x in samples))
    if st.button('Clear conversation'): st.session_state['history']=[]
    def render_message(result):
        st.caption(result.get('route','Error'))
        st.markdown(result['answer'])
        if result.get('sources'):
            with st.expander('Retrieved sources'):
                for source in result['sources']: st.text(source)
        if result.get('sql'):
            with st.expander('SQL query'): st.code(result['sql'],language='sql')
            st.dataframe(result['rows'],hide_index=True,width="stretch")
    for msg in st.session_state.get('history',[]):
        with st.chat_message('user'): st.write(msg['question'])
        with st.chat_message('assistant'): render_message(msg['result'])
    if question:=st.chat_input('Ask FactoryIQ…'):
        question=question.strip()
        if not question or len(question)>1500:
            st.warning('Enter a question with 1–1500 characters.')
        else:
            with st.chat_message('user'): st.write(question)
            with st.chat_message('assistant'):
                try:
                    with st.spinner('Retrieving relevant information…'):
                        llm=get_llm() if ai else None
                        route=choose_route(question) if mode=='Auto' else mode
                        retriever=get_retriever('semantic' if search_setting.startswith('Semantic') else 'keyword') if route=='Documents' else None
                        result=answer_question(question,t,retriever,llm,mode)
                except Exception as exc:
                    # Never show external exception text, which may contain key/HTTP details.
                    if isinstance(exc,ValueError) and str(exc).startswith(('Query rejected','Only a single','The model did not')):
                        message='The SQL query was not accepted. Try a more specific question.'
                    elif ai:
                        message='Unable to complete the LLM request. Check GROQ_API_KEY, GROQ_MODEL, internet access and installed packages; or disable Groq for offline mode.'
                    elif search_setting.startswith('Semantic'):
                        message='Semantic retrieval could not start. Install requirements-semantic.txt and allow the embedding model download, or use Keyword retrieval.'
                    else:
                        message='Unable to answer. Check the project datasets, PDF files and requirements.'
                    result={'answer':message,'route':'Request failed'}
                render_message(result)
            st.session_state.setdefault('history',[]).append({'question':question,'result':result})
            st.session_state['history']=st.session_state['history'][-20:]
