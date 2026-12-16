import sys, unittest
sys.path.insert(0,'tools')
from token_saver import *
class T(unittest.TestCase):
 def test_estimate(self): self.assertGreater(estimate('hello world test'),0)
 def test_compress(self):
  t=('Important security deadline must never fail. '*20)+('The cat sat quietly. '*20)
  self.assertLess(estimate(compress(t,.4,'security deadline')),estimate(t))
 def test_logs(self): self.assertIn('folded',fold_logs('\n'.join(f'error {i} failed' for i in range(20))))
 def test_route_easy(self): self.assertEqual(route('classify sentiment')['tier'],'small')
 def test_route_hard(self): self.assertEqual(route('security audit architecture prove')['tier'],'frontier')
 def test_cache(self): self.assertEqual(cache_prompt('sys','ex','dyn')['prefix_hash'],cache_prompt('sys','ex','other')['prefix_hash'])
 def test_history(self):
  m=[{'role':'system','content':'sys'}]+[{'role':'user','content':'word '*200} for _ in range(20)]
  out,saved=trim_history(m,500); self.assertGreater(saved,0); self.assertLessEqual(estimate(str(out)),700)
 def test_budget(self): self.assertEqual(sum(budget_plan('classify',1000)['split'].values()),1000)
 def test_json(self): self.assertEqual(minify_json_text('{ "b": 1, "a": 2 }'),'{"a":2,"b":1}')
 def test_report(self): self.assertGreater(report('word '*100,'word '*10)['saved_percent'],50)
if __name__=='__main__': unittest.main()
