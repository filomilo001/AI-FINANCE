import unittest, tempfile, os, sqlite3
from unittest.mock import patch
from ai_team import run_team
class BudgetTests(unittest.TestCase):
    def test_disabled(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake','AI_MODEL':'gpt-6-luna','AI_BUDGET_VERIFIED':'0'},clear=True), patch('ai_team.urllib.request.urlopen') as call:
            self.assertEqual(run_team({})['status'],'budget_not_verified')
            call.assert_not_called()
    def test_wrong_model(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake','AI_MODEL':'other','AI_BUDGET_VERIFIED':'1','AI_TEST_MODE':'1'},clear=True), patch('ai_team.urllib.request.urlopen') as call:
            self.assertEqual(run_team({})['status'],'model_not_budgeted')
            call.assert_not_called()
    def test_attempts(self):
        cwd=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            try:
                os.chdir(d); os.mkdir('state')
                with patch.dict(os.environ,{'OPENAI_API_KEY':'fake','AI_MODEL':'gpt-6-luna','AI_BUDGET_VERIFIED':'1','AI_TEST_MODE':'1'},clear=True), patch('ai_team.urllib.request.urlopen',side_effect=OSError('offline')) as call:
                    run_team({});run_team({})
                    self.assertEqual(call.call_count,4)
                    with sqlite3.connect('state/paper.db') as db:
                        db.execute('DELETE FROM ai_attempts')
                        db.executemany('INSERT INTO ai_attempts VALUES (?,?)',[(str(i),'test') for i in range(28)])
                    run_team({})
                    self.assertEqual(call.call_count,4)
            finally: os.chdir(cwd)
if __name__=='__main__': unittest.main()
