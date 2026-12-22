"""Load the seeded CSV snapshot and run scoped, read-only SQLite queries."""
from pathlib import Path
import sqlite3, time, re
from contextlib import closing
import pandas as pd

ROOT = Path(__file__).resolve().parent
DEMO_DATE = "2026-12-22"
TABLES = ('projects','milestones','work_orders','production','inspections','quality_events',
          'certifications','suppliers','inventory','purchase_orders','shipments','service_cases','artifacts')
CUSTOMERS = ('Aster Mobility','Orion Controls','Vega Energy')

def load_data(customer=None):
    if customer is not None and customer not in CUSTOMERS:
        raise ValueError('Unknown demo customer')
    tables={name:pd.read_csv(ROOT/'datasets'/f'{name}.csv',keep_default_na=False) for name in TABLES}
    # Keep optional numeric values numeric (missing resolution days is NULL).
    tables['service_cases']['resolution_days']=pd.to_numeric(tables['service_cases']['resolution_days'],errors='coerce')
    if customer:
        tables['projects']=tables['projects'].loc[tables['projects']['customer']==customer].copy()
        allowed=set(tables['projects']['project_id'])
        for name, frame in tables.items():
            if name!='projects' and 'project_id' in frame:
                tables[name]=frame.loc[frame['project_id'].isin(allowed)].copy()
            elif name in ('suppliers','certifications'):
                # Global internal records are never included in customer query scope.
                tables[name]=frame.iloc[0:0].copy()
    return tables

def schema_text(tables):
    return '\n'.join(f"{name}({', '.join(str(c) for c in df.columns)})" for name,df in tables.items())

def run_query(tables, query, max_rows=200):
    """One SELECT/CTE, scoped in-memory database, deny writes and unsafe functions."""
    if not isinstance(query,str) or len(query)>8000 or not re.match(r'^\s*(SELECT|WITH)\b',query,re.I):
        raise ValueError('Only a single SELECT or WITH query is allowed.')
    if not 1 <= max_rows <= 500:
        raise ValueError('Row limit must be between 1 and 500.')
    allowed_functions={'count','sum','avg','min','max','round','coalesce','ifnull','nullif',
      'abs','lower','upper','length','substr','substring','trim','replace','printf','format',
      'date','datetime','strftime','julianday','like','glob','total','group_concat','row_number',
      'rank','dense_rank','lag','lead','typeof','instr','iif','cast','floor','ceil','ceiling'}
    with closing(sqlite3.connect(':memory:')) as conn:
        for name,df in tables.items():
            if name not in TABLES: raise ValueError('Unknown table')
            df.to_sql(name,conn,index=False,if_exists='replace')
        conn.execute('PRAGMA query_only = ON')
        def authorize(action,a,b,db,trigger):
            if action==sqlite3.SQLITE_READ:
                return sqlite3.SQLITE_OK if a in tables else sqlite3.SQLITE_DENY
            if action==sqlite3.SQLITE_FUNCTION:
                return sqlite3.SQLITE_OK if (b or a or '').lower() in allowed_functions else sqlite3.SQLITE_DENY
            if action==sqlite3.SQLITE_SELECT or action==getattr(sqlite3,'SQLITE_RECURSIVE',-1):
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        conn.set_authorizer(authorize)
        deadline=time.monotonic()+2
        conn.set_progress_handler(lambda: int(time.monotonic()>deadline),1000)
        try:
            cur=conn.execute(query)
            cols=[d[0] for d in cur.description]
            # Ensure duplicate names from joins don't break Streamlit/Arrow.
            seen={}; unique=[]
            for col in cols:
                n=seen.get(col,0)+1; seen[col]=n
                unique.append(col if n==1 else f'{col}_{n}')
            rows=cur.fetchmany(max_rows+1)
            return pd.DataFrame(rows[:max_rows],columns=unique),len(rows)>max_rows
        except sqlite3.Error as exc:
            raise ValueError('Query rejected or invalid: '+str(exc)) from None
        finally:
            conn.set_progress_handler(None,0)
            conn.set_authorizer(None)
