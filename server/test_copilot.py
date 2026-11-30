import unittest,os,json
from unittest.mock import patch,Mock
from copilot import respond
class CopilotTests(unittest.TestCase):
    def test_disabled(self):
        with patch.dict(os.environ,{'ENABLE_COPILOT':'0'},clear=True):
            reserve=Mock()
            self.assertEqual(respond('Bonjour',{},reserve)['status'],'disabled')
            reserve.assert_not_called()
    def test_budget_denied(self):
        with patch.dict(os.environ,{'ENABLE_COPILOT':'1','AI_BUDGET_VERIFIED':'1','OPENAI_API_KEY':'fake','AI_MODEL':'gpt-6-luna'},clear=True):
            with patch('copilot.urllib.request.urlopen') as call:
                self.assertEqual(respond('Bonjour',{},lambda:False)['status'],'budget_unavailable')
                call.assert_not_called()
    def test_mock_response(self):
        with patch.dict(os.environ,{'ENABLE_COPILOT':'1','AI_BUDGET_VERIFIED':'1','OPENAI_API_KEY':'fake','AI_MODEL':'gpt-6-luna'},clear=True):
            with patch('copilot.urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value=json.dumps({'output':[{'type':'message','content':[{'type':'output_text','text':'Bonjour'}]}]})
                result=respond('Bonjour',{},lambda:True)
                self.assertEqual(result['answer'],'Bonjour')
                self.assertFalse(result['actions_executed'])

    def test_incomplete_response(self):
        with patch.dict(os.environ,{'ENABLE_COPILOT':'1','AI_BUDGET_VERIFIED':'1','OPENAI_API_KEY':'fake','AI_MODEL':'gpt-6-luna'},clear=True):
            with patch('copilot.urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value=json.dumps({'status':'incomplete','incomplete_details':{'reason':'max_output_tokens'},'usage':{'output_tokens':400},'output':[{'type':'reasoning'}]})
                result=respond('Bonjour',{},lambda:True)
                self.assertEqual(result['status'],'empty')
                self.assertEqual(result['incomplete_reason'],'max_output_tokens')
                self.assertEqual(result['output_tokens'],400)
                self.assertFalse(result['actions_executed'])
