import tempfile, unittest
from pathlib import Path
import pandas as pd
import numpy as np
from demo_fixture import make_demo
from pipeline import run, load, prepare

class PipelineTests(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            data=make_demo(Path(tmp)/'data'); results,meta=run(data,Path(tmp)/'out','demo'); k=results['kpis'].iloc[0]
            self.assertEqual(meta['mode'],'demo'); self.assertEqual(k.orders,573); self.assertEqual(k.customers,453)
            self.assertAlmostEqual(k.merchandise_brl,93598.79,places=2)
            self.assertAlmostEqual(k.payments_brl,k.merchandise_brl+k.freight_brl,places=2)
            self.assertEqual(k.delivery_observed,554); self.assertEqual(k.reviewed_orders,530)
            self.assertEqual(results['data_quality'].query("table == 'items'").exact_duplicates_removed.iloc[0],1)
            self.assertAlmostEqual(results['categories'].merchandise_brl.sum(),k.merchandise_brl,places=2)
            self.assertAlmostEqual(results['payments'].payments_brl.sum(),k.payments_brl,places=2)
            self.assertEqual(results['rfm_customers'].frequency.sum(),573)
            self.assertTrue((results['cohorts'].query('month_index == 0').retention_pct==100).all())
            self.assertEqual(len(results['cohorts']),78)
            self.assertEqual(len(results['order_fact']),results['order_fact'].order_id.nunique())
            self.assertTrue(results['item_fact'].category.eq('unknown_local').any())
            self.assertTrue(np.isclose(results['order_fact'].payment_minus_item_freight_brl.abs().max(),0))
    def test_conflicting_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=load(make_demo(tmp)); bad=t['orders'].iloc[[0]].copy(); bad['order_status']='delivered'; t['orders']=pd.concat([t['orders'],bad]);
            with self.assertRaisesRegex(ValueError,'conflicting duplicate'): prepare(t)
    def test_orphan_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=load(make_demo(tmp));t['items'].loc[1,'product_id']='not_found';
            with self.assertRaisesRegex(ValueError,'Orphan keys'): prepare(t)
if __name__=='__main__': unittest.main(verbosity=2)
