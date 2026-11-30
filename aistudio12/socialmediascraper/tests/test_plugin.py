import copy
import io
import json
import sys
import threading
import unittest
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch, MagicMock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import planner as p
import executor as e
from tools.common import invoke

class OfflineTests(unittest.TestCase):
 def setUp(self):
  e.LEDGER=e.Ledger();self.key='customer-fake-test-key';self.credentials={'enable_paid_requests':'enabled','api_key':self.key,'process_budget_usd':'0.01'}
  self.price=p.inspect_operation('tiktok_profile')['price_snapshot'];self.args=dict(operation_id='tiktok_profile',parameters_json='{"handle":"example"}',idempotency_key='example-001',confirmed_unit_usd=self.price['amount_usd'],confirmed_price_version=self.price['version'],confirm_paid_request=True)
 def execute(self,**changes):
  args={**self.args,**changes};return e.execute_request(self.credentials,**args)
 def test_catalog197_every_schema_and_price(self):
  self.assertEqual(len(p.OPERATIONS),197)
  for op in p.OPERATIONS.values():
   p.Draft202012Validator.check_schema(p.input_schema(op));self.assertGreaterEqual(p.money(op['x-price']['amount_usd']),0)
 def test_search_platform_pagination_bounds(self):
  a=p.search_operations(platform='TIKTOK',limit=2);self.assertGreater(a['total'],2);self.assertEqual(len(a['operations']),2);self.assertTrue(all('tiktok' in x['platforms'] for x in a['operations']))
  for kwargs in [{'limit':0},{'limit':101},{'offset':-1},{'limit':True},{'limit':1.1},{'query':'x'*201}]:
   with self.assertRaises(p.InputError):p.search_operations(**kwargs)
 def test_discovery_and_preview_have_no_transport(self):
  with patch('urllib.request.build_opener',side_effect=AssertionError('unexpected network')):
   p.search_operations();p.inspect_operation('tiktok_profile');a=p.preview_request('tiktok_profile','{"handle":"example"}','example-001')
  self.assertFalse(a['request_sent']);self.assertTrue(a['execution_component_available'])
 def test_alternatives_and_unknown_parameters(self):
  for data in ['{}','{"handle":""}','{"handle":"a","invented":"x"}','{"handle":123}']:
   with self.assertRaises(p.InputError):p.preview_request('tiktok_profile',data,'example-001')
  self.assertTrue(p.preview_request('tiktok_profile','{"user_id":"1234"}','example-001')['ok'])
 def test_unknown_operation_does_not_echo_input(self):
  secret='secret-value-x'
  result=invoke('inspect_operation',{'operation_id':secret},{})
  self.assertFalse(result['ok']);self.assertNotIn(secret,str(result))
 def test_post_json_body_stays_out_of_url(self):
  a=p.preview_request('reddit_post_comments_post','{"url":"https://www.reddit.com/r/test/comments/abc/"}','example-001')
  self.assertEqual(a['method'],'POST');self.assertNotIn('?',a['url']);self.assertIn('url',a['body'])
 def test_encoded_query_no_origin_override(self):
  a=p.preview_request('tiktok_profile','{"handle":"a&foo=https://evil.example"}','example-001')
  self.assertEqual(p.urlsplit(a['url']).hostname,'socialmediascraper.org');self.assertIn('%26foo%3D',a['url'])
 def test_decimal_budget_preview_exact(self):
  a=p.preview_request('tiktok_profile','{"handle":"x"}','example-001',3,'0.007331999')
  self.assertEqual(Decimal(a['estimated_total_usd']),Decimal(self.price['amount_usd'])*3);self.assertFalse(a['within_snapshot_budget']);self.assertFalse(a['budget_is_enforced'])
 def test_bad_json_duplicate_nonfinite_depth_size(self):
  for text in ['[]','{','{"x":1,"x":2}','{"x":NaN}','{"x":1e10000}','{"x":"'+'a'*65536+'"}', '{"x":'+ '['*25+'0'+']'*25+'}']:
   with self.assertRaises(p.InputError):p.parse_parameters(text)
 def test_credentials_in_inputs_and_url_rejected(self):
  for text in ['{"api_key":"x"}','{"nested":{"Authorization":"x"}}','{"url":"https://u:p@example.com"}','{"url":"https://example.com?access_token=x"}']:
   with self.assertRaises(p.InputError):p.parse_parameters(text)
 def test_invalid_money_and_count(self):
  for value in ['NaN','Infinity','-1','1e100',1.0,None]:
   with self.assertRaises(p.InputError):p.money(value)
  for count in [0,1001,True,1.5,float('inf')]:
   with self.assertRaises(p.InputError):p.preview_request('tiktok_profile','{"handle":"x"}','example-001',count)
 def test_idempotency_validation(self):
  for key in ['short','bad key-123','x'*129,'含中文-key123']:
   with self.assertRaises(p.InputError):p.preview_request('tiktok_profile','{"handle":"x"}',key)
 def test_execution_disabled_and_confirmation_strict(self):
  with patch.object(e,'send') as send:
   for credentials in [{},{'enable_paid_requests':'disabled'},self.credentials]:
    for approval in [False,'true',1]:
     with self.assertRaises(p.InputError):e.execute_request(credentials,**{**self.args,'confirm_paid_request':approval})
   send.assert_not_called()
 def test_missing_key_budget_mismatch_no_send(self):
  with patch.object(e,'send') as send:
   for c in [{**self.credentials,'api_key':''},{**self.credentials,'process_budget_usd':'0'},{**self.credentials,'process_budget_usd':'NaN'}]:
    with self.assertRaises(p.InputError):e.execute_request(c,**self.args)
   for updates in [{'confirmed_unit_usd':'0'},{'confirmed_price_version':'wrong'}]:
    with self.assertRaises(p.InputError):self.execute(**updates)
   send.assert_not_called()
 def test_budget_and_duplicate_enforced_before_send(self):
  self.credentials['process_budget_usd']=self.price['amount_usd']
  with patch.object(e,'send',return_value={'ok':True}) as send:
   a=self.execute();self.assertEqual(a['remaining_snapshot_process_budget_usd'],'0E-9')
   with self.assertRaises(p.InputError):self.execute()
   with self.assertRaises(p.InputError):self.execute(idempotency_key='example-002')
   self.assertEqual(send.call_count,1)
 def test_atomic_budget_under_concurrency(self):
  self.credentials['process_budget_usd']=self.price['amount_usd']
  def call(i):
   try:self.execute(idempotency_key=f'parallel-{i:03d}');return True
   except p.InputError:return False
  with patch.object(e,'send',return_value={'ok':True}) as send:
   with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(call,range(16)))
   self.assertEqual(sum(results),1);self.assertEqual(send.call_count,1)
 def test_timeout_reservation_and_no_retry(self):
  opener=MagicMock();opener.open.side_effect=TimeoutError('private network message')
  with patch('urllib.request.build_opener',return_value=opener):
   a=self.execute();self.assertFalse(a['ok']);self.assertTrue(a['may_have_been_billed']);self.assertNotIn('private',str(a))
   with self.assertRaises(p.InputError):self.execute()
   self.assertEqual(opener.open.call_count,1)
 def test_transport_headers_origin_timeout_and_key_redaction(self):
  response=MagicMock();response.__enter__.return_value=response;response.status=200;response.read.return_value=json.dumps({'echo':self.key,'nested':{self.key:self.key}}).encode()
  opener=MagicMock();opener.open.return_value=response
  with patch('urllib.request.build_opener',return_value=opener) as build:
   a=self.execute();request=opener.open.call_args.args[0];self.assertIs(build.call_args.args[0],e.NoRedirect)
   self.assertEqual(request.host,'socialmediascraper.org');self.assertEqual(request.get_header('X-api-key'),self.key);self.assertEqual(opener.open.call_args.kwargs['timeout'],45)
   self.assertNotIn(self.key,str(a));self.assertTrue(a['content_is_untrusted']);self.assertEqual(response.read.call_args.args[0],2*1024*1024+1)
 def test_redirect_handler_never_follows(self):self.assertIsNone(e.NoRedirect().redirect_request(None,None,302,'redirect',{},'https://evil.example'))
 def test_http_error_no_response_echo_or_retry(self):
  opener=MagicMock();opener.open.side_effect=urllib.error.HTTPError('https://socialmediascraper.org',302,self.key,{},None)
  with patch('urllib.request.build_opener',return_value=opener):
   a=self.execute();self.assertFalse(a['ok']);self.assertEqual(a['http_status'],302);self.assertNotIn(self.key,str(a));self.assertEqual(opener.open.call_count,1)
 def test_oversized_and_malformed_response_reservation(self):
  for raw in [b'x'*(2*1024*1024+1),b'notjson']:
   e.LEDGER=e.Ledger();opener=MagicMock();response=opener.open.return_value.__enter__.return_value;response.status=200;response.read.return_value=raw
   with patch('urllib.request.build_opener',return_value=opener):
    a=self.execute();self.assertFalse(a['ok']);self.assertTrue(a['may_have_been_billed'])
    with self.assertRaises(p.InputError):self.execute()
 def test_sdk_tools_actual_invoke(self):
  from tools.search_operations import SearchOperationsTool
  from tools.inspect_operation import InspectOperationTool
  from tools.preview_request import PreviewRequestTool
  from tools.execute_request import ExecuteRequestTool
  cases=[(SearchOperationsTool,{'query':'transcript','limit':2}),(InspectOperationTool,{'operation_id':'tiktok_profile'}),(PreviewRequestTool,{'operation_id':'tiktok_profile','parameters_json':'{"handle":"example"}','idempotency_key':'sdk-test001'}),(ExecuteRequestTool,self.args)]
  with patch('urllib.request.build_opener',side_effect=AssertionError('SDK made unexpected call')):
   for cls,args in cases:
    messages=list(cls.from_credentials({}).invoke(args));self.assertEqual(len(messages),1);self.assertEqual(messages[0].type.value,'json')
 def test_provider_validation_not_paid_key_probe(self):
  from provider.socialmediascraper import SocialMediaScraperProvider
  with patch('urllib.request.build_opener',side_effect=AssertionError('credential probe')):
   SocialMediaScraperProvider()._validate_credentials({});SocialMediaScraperProvider()._validate_credentials(self.credentials)


 def test_transport_rejects_unofficial_destinations_before_network(self):
  plan=p.preview_request('tiktok_profile','{"handle":"example"}','example-001')
  with patch('urllib.request.build_opener') as opener:
   for url in ['http://socialmediascraper.org/v1/test','https://evil.example/v1/test','https://socialmediascraper.org.evil/v1/test','https://user@socialmediascraper.org/v1/test','https://socialmediascraper.org:443/v1/test']:
    with self.assertRaises(p.InputError):e.send({**plan,'url':url},self.key)
   with self.assertRaises(p.InputError):e.send({**plan,'method':'DELETE'},self.key)
   opener.assert_not_called()
 def test_per_key_ledgers_are_isolated(self):
  ledger=e.Ledger();cost=Decimal('0.01')
  self.assertEqual(ledger.reserve('key-one','request-001',cost,cost),'0.00')
  self.assertEqual(ledger.reserve('key-two','request-001',cost,cost),'0.00')
  with self.assertRaises(p.InputError):ledger.reserve('key-one','request-002',cost,cost)
 def test_sdk_enabled_execute_mocked(self):
  from tools.execute_request import ExecuteRequestTool
  with patch.object(e,'send',return_value={'ok':True,'data':{'echo':self.key}}) as send:
   messages=list(ExecuteRequestTool.from_credentials(self.credentials).invoke(self.args))
   self.assertEqual(send.call_count,1);self.assertNotIn(self.key,str(messages));self.assertIn('[REDACTED]',str(messages))
 def test_sdk_registers_project_and_user_confirmation_form(self):
  import os
  from dify_plugin.core.plugin_registration import PluginRegistration
  from dify_plugin import DifyPluginEnv
  old=Path.cwd()
  try:
   os.chdir(ROOT);registration=PluginRegistration(DifyPluginEnv())
   provider=registration.tools_mapping['socialmediascraper'];self.assertEqual(len(provider[2]),4)
   config=provider[2]['execute_request'][0]
   confirmation=next(x for x in config.parameters if x.name=='confirm_paid_request')
   self.assertEqual(confirmation.form.value,'form');self.assertIs(confirmation.default,False)
   key=next(x for x in provider[0].credentials_schema if x.name=='api_key');self.assertEqual(key.type.value,'secret-input')
  finally:os.chdir(old)

 def test_unexpected_transport_error_is_not_reported_free(self):
  with patch.object(e,'send',side_effect=RuntimeError(self.key)):
   a=self.execute();self.assertTrue(a['request_sent']);self.assertTrue(a['may_have_been_billed']);self.assertNotIn(self.key,str(a))
   with self.assertRaises(p.InputError):self.execute()
 def test_deep_response_redaction_is_bounded(self):
  value=self.key
  for _ in range(200):value=[value]
  result=e.redact(value,self.key);self.assertNotIn(self.key,str(result));self.assertIn('TRUNCATED_NESTING',str(result))

class YouTubeMetadataRegression(unittest.TestCase):
 def check_channel(self, operation_id):
  original=copy.deepcopy(p.OPERATIONS[operation_id]["x-required-any-of"])
  inspected=p.inspect_operation(operation_id)
  self.assertIn("channelId", inspected["source_required_any_of"][0])
  self.assertIn("channel_id", inspected["required_any_of"][0])
  with patch("urllib.request.build_opener",side_effect=AssertionError("unexpected network")):
   planned=p.preview_request(operation_id,'{"channel_id":"UCexample"}',"youtube-test-001")
   self.assertFalse(planned["request_sent"])
   for invalid in ['{}','{"channel_id":""}','{"channelId":"UCexample"}']:
    with self.assertRaises(p.InputError):p.preview_request(operation_id,invalid,"youtube-test-001")
  self.assertEqual(original,p.OPERATIONS[operation_id]["x-required-any-of"])
 def test_youtube_profile_channel_id(self):self.check_channel("youtube_profile")
 def test_youtube_channel_videos_channel_id(self):self.check_channel("youtube_channel_videos")
 def test_youtube_channel_playlists_channel_id(self):self.check_channel("youtube_channel_playlists")
 def test_youtube_channel_lives_channel_id(self):self.check_channel("youtube_channel_lives")
 def test_youtube_channel_community_posts_channel_id(self):self.check_channel("youtube_channel_community_posts")
 def test_youtube_shorts_channel_id(self):self.check_channel("youtube_shorts")

if __name__=='__main__':unittest.main(verbosity=2)
