import unittest
from pathlib import Path
from types import SimpleNamespace
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from database import load_data, run_query, CUSTOMERS
from rag_pipeline import Retriever, answer_documents
from sql_pipeline import answer_records
from assistant import choose_route, answer_question

class StubLLM:
    def __init__(self,*responses): self.responses=iter(responses)
    def invoke(self,messages): return SimpleNamespace(content=next(self.responses))

class FactoryIQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables=load_data()
        cls.retriever=Retriever()

    def test_dataset_sizes_and_links(self):
        self.assertEqual(len(self.tables),13)
        self.assertEqual(len(self.tables['projects']),18)
        project_ids=set(self.tables['projects'].project_id)
        for table,df in self.tables.items():
            if 'project_id' in df: self.assertTrue(set(df.project_id)<=project_ids,table)
        for row in self.tables['milestones'].itertuples():
            if row.depends_on: self.assertIn(row.depends_on,set(self.tables['milestones'].milestone_id))
        i=self.tables['inventory']
        self.assertTrue((i.stock_units-i.allocated_units==i.available_units).all())
        p=self.tables['production']
        self.assertTrue((p.defect_units<=p.output_units).all())
        self.assertTrue((p.rework_units<=p.defect_units).all())

    def test_read_only_and_limits(self):
        for sql in ('DELETE FROM projects','SELECT * FROM projects; DROP TABLE projects',
                    'WITH x AS (SELECT 1) DELETE FROM projects','PRAGMA table_info(projects)',
                    'SELECT load_extension("x")','SELECT * FROM sqlite_master','ATTACH DATABASE "x" AS z'):
            with self.subTest(sql=sql),self.assertRaises(ValueError):
                run_query(self.tables,sql)
        rows,truncated=run_query(self.tables,'SELECT * FROM production',max_rows=3)
        self.assertEqual(len(rows),3);self.assertTrue(truncated)
        rows,_=run_query(self.tables,'WITH q AS (SELECT COUNT(*) AS n FROM projects) SELECT n FROM q')
        self.assertEqual(rows.iloc[0,0],18)

    def test_scope(self):
        for user in CUSTOMERS:
            scoped=load_data(user)
            self.assertEqual(set(scoped['projects'].customer),{user})
            allowed=set(scoped['projects'].project_id)
            for name,df in scoped.items():
                if 'project_id' in df: self.assertTrue(set(df.project_id)<=allowed,name)
            self.assertTrue(scoped['suppliers'].empty)
            self.assertTrue(scoped['certifications'].empty)
            rows,_=run_query(scoped,'SELECT DISTINCT customer FROM projects')
            self.assertEqual(list(rows.customer),[user])
            self.assertEqual(len(scoped['projects']),6)

    def test_retrieval_and_sources(self):
        self.assertGreaterEqual(len(self.retriever.chunks),12)
        hits=self.retriever.search('What is the warranty period?')
        self.assertTrue(any('10_after_sales_service' in h['source'] for h in hits))
        self.assertTrue(any('12 months' in h['text'] for h in hits))
        result=answer_documents('What is the warranty period?',self.retriever)
        self.assertTrue(result['sources'])
        self.assertIn('offline',result['answer'])
        self.assertEqual(self.retriever.search('zzzxxxyyyqqq'),[])

    def test_offline_sql(self):
        delayed=answer_records('Which projects are delayed?',self.tables)['rows']
        self.assertEqual(len(delayed),int((self.tables['projects'].status=='Delayed').sum()))
        self.assertEqual(answer_records('How many projects?',self.tables)['rows'].iloc[0,0],18)
        low=answer_records('Which lots have low stock?',self.tables)['rows']
        self.assertTrue((low.available_units<low.min_stock).all())

    def test_router(self):
        self.assertEqual(choose_route('What is the warranty period?'),'Documents')
        self.assertEqual(choose_route('Which projects are delayed?'),'Records / SQL')
        self.assertEqual(answer_question('How many projects?',self.tables)['route'],'Records / SQL')
        self.assertEqual(answer_question('What is NCR?',self.tables,self.retriever)['route'],'Documents')

    def test_mock_llm_sql_and_rag(self):
        llm=StubLLM(json.dumps({'sql':'SELECT COUNT(*) AS n FROM projects'}),'18 sample projects.')
        result=answer_records('Count all projects',self.tables,llm)
        self.assertEqual(result['rows'].iloc[0,0],18)
        self.assertIn('18',result['answer'])
        llm=StubLLM('The illustrative warranty is 12 months [1].')
        result=answer_documents('Warranty period',self.retriever,llm)
        self.assertIn('[1]',result['answer'])
        self.assertTrue(result['sources'])
        with self.assertRaises(ValueError):
            answer_records('try mutation',self.tables,StubLLM(json.dumps({'sql':'DELETE FROM projects'})))

if __name__=='__main__': unittest.main()
