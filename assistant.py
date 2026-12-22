"""Route between knowledge and records. Explicit mode override is always available."""
from sql_pipeline import answer_records,template_query
from rag_pipeline import answer_documents

def choose_route(question):
    q=question.lower()
    policy_words=('what is','what are the','meaning','definition','procedure','policy','how does','how do','explain','coverage period','warranty period')
    if any(word in q for word in policy_words) and not any(word in q for word in ('how many','total','highest','lowest','today','which','current','status of','by site','by machine','by customer')):
        return 'Documents'
    if template_query(question): return 'Records / SQL'
    record_words=('list','count','total','average','sum','show','how many','which','highest','lowest','today','yesterday','status of','by site','by customer','record','prj-','wo-','rma-')
    return 'Records / SQL' if any(w in q for w in record_words) else 'Documents'

def answer_question(question,tables,retriever=None,llm=None,mode='Auto'):
    route=choose_route(question) if mode=='Auto' else mode
    if route=='Records / SQL':
        return dict(route=route,**answer_records(question,tables,llm))
    if retriever is None: raise ValueError('Document index is not initialized.')
    return dict(route='Documents',**answer_documents(question,retriever,llm))
