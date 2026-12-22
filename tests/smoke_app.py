"""Offline Streamlit integration test: python tests/smoke_app.py."""
from pathlib import Path
import os,sys
from streamlit.testing.v1 import AppTest

root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
app=AppTest.from_file(str(root/'app.py'),default_timeout=30).run()
assert not app.exception
for page in ['Program Tracking','Production','Quality & Compliance','Supply Chain',
             'After-Sales','Documents','Risk & Reports','AI Assistant']:
    app.radio[0].set_value(page).run()
    assert not app.exception, page
    print('PASS',page)
app.chat_input[0].set_value('How many projects are there?').run()
assert not app.exception
assert app.session_state['history'][-1]['result']['rows'].iloc[0,0]==18
app.chat_input[0].set_value('What is the warranty period?').run()
assert not app.exception
assert app.session_state['history'][-1]['result']['sources']
next(x for x in app.selectbox if x.label=='Role preview').set_value('Customer preview').run()
assert not app.exception
assert not app.session_state['history']
app.chat_input[0].set_value('How many projects are there?').run()
assert not app.exception
assert app.session_state['history'][-1]['result']['rows'].iloc[0,0]==6
print('PASS offline SQL, PDF retrieval and customer scope')
