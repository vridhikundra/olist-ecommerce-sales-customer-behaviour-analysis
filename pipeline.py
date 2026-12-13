"""Reproducible Olist analysis; no network access needed after CSV download."""
from pathlib import Path
import argparse, sqlite3, re, json
from contextlib import closing
import pandas as pd
import numpy as np

FILES = {'orders':'olist_orders_dataset.csv','customers':'olist_customers_dataset.csv','items':'olist_order_items_dataset.csv','payments':'olist_order_payments_dataset.csv','reviews':'olist_order_reviews_dataset.csv','products':'olist_products_dataset.csv','sellers':'olist_sellers_dataset.csv','translations':'product_category_name_translation.csv'}
KEYS = {'orders':['order_id'],'customers':['customer_id'],'items':['order_id','order_item_id'],'payments':['order_id','payment_sequential'],'products':['product_id'],'sellers':['seller_id'],'translations':['product_category_name']}
DATE_COLS = ['order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date']

def load(data_dir):
    data_dir=Path(data_dir)
    t={}
    for name, filename in FILES.items():
        matches=list(data_dir.rglob(filename))
        if len(matches)!=1: raise ValueError(f'Expected exactly one {filename}, found {len(matches)} in {data_dir}')
        t[name]=pd.read_csv(matches[0],dtype={'customer_zip_code_prefix':str,'seller_zip_code_prefix':str})
    return t

def prepare(t):
    t={k:v.copy() for k,v in t.items()}; audit=[]
    for k, df in t.items():
        before=len(df); missing=int(df.isna().sum().sum()); df=df.drop_duplicates().copy()
        if k in KEYS:
            keys=KEYS[k]
            if df[keys].isna().any().any() or df.duplicated(keys).any(): raise ValueError(f'Null or conflicting duplicate primary keys: {k}')
        t[k]=df; audit.append({'table':k,'raw_rows':before,'exact_duplicates_removed':before-len(df),'missing_cells_before':missing,'clean_rows':len(df)})
    for col in DATE_COLS: t['orders'][col]=pd.to_datetime(t['orders'][col],errors='coerce')
    if t['orders'].order_purchase_timestamp.isna().any(): raise ValueError('Missing or invalid purchase timestamps')
    for name, cols in {'items':['price','freight_value'],'payments':['payment_value']}.items():
        for col in cols:
            t[name][col]=pd.to_numeric(t[name][col],errors='raise')
            if not np.isfinite(t[name][col]).all() or (t[name][col]<0).any(): raise ValueError(f'Invalid money: {name}.{col}')
    for name,col,parent,pcol in [('orders','customer_id','customers','customer_id'),('items','order_id','orders','order_id'),('items','product_id','products','product_id'),('items','seller_id','sellers','seller_id'),('payments','order_id','orders','order_id'),('reviews','order_id','orders','order_id')]:
        n=int((~t[name][col].isin(t[parent][pcol])).sum()); audit.append({'table':f'{name}.{col} orphan keys','raw_rows':n})
        if n: raise ValueError(f'Orphan keys: {name}.{col}: {n}')
    if t['customers'].customer_unique_id.isna().any(): raise ValueError('Missing customer_unique_id')
    review=t['reviews']; review['review_score']=pd.to_numeric(review.review_score,errors='coerce'); review.loc[~review.review_score.between(1,5),'review_score']=np.nan
    # Multiple review records can exist per order; average within each order first.
    rev=review.groupby('order_id',as_index=False).review_score.mean()
    products=t['products'].merge(t['translations'],on='product_category_name',how='left',validate='m:1')
    products['category']=products.product_category_name_english.fillna(products.product_category_name).fillna('Unknown')
    orders=t['orders'].merge(t['customers'][['customer_id','customer_unique_id','customer_state']],on='customer_id',validate='m:1')
    delivered=orders.loc[orders.order_status.eq('delivered')].copy()
    delivered['month']=delivered.order_purchase_timestamp.dt.strftime('%Y-%m')
    delivered['purchase_date']=delivered.order_purchase_timestamp.dt.strftime('%Y-%m-%d')
    # Estimated delivery is a promised calendar date, not midnight deadline.
    actual=delivered.order_delivered_customer_date; est=delivered.order_estimated_delivery_date
    delivery_days=(actual-delivered.order_purchase_timestamp).dt.total_seconds()/86400
    valid=actual.notna() & delivery_days.ge(0)
    delivered['delivery_days']=delivery_days.where(valid)
    delivered['late']=np.where(valid & est.notna(),(actual.dt.normalize()>est.dt.normalize()).astype(float),np.nan)
    items=t['items'].merge(products[['product_id','category']],on='product_id',validate='m:1')
    items=items.merge(delivered[['order_id','month','customer_state']],on='order_id',validate='m:1')
    values=items.groupby('order_id',as_index=False).agg(item_value=('price','sum'),freight_value=('freight_value','sum'),item_count=('order_item_id','size'))
    pays=t['payments'].groupby('order_id',as_index=False).payment_value.sum()
    # Retain delivered orders even if a monetary or review record is absent; flag coverage.
    fact=delivered[['order_id','customer_unique_id','customer_state','month','purchase_date','delivery_days','late']].merge(values,on='order_id',how='left',validate='1:1').merge(pays,on='order_id',how='left',validate='1:1').merge(rev,on='order_id',how='left',validate='1:1')
    for col in ['item_value','payment_value']:
        audit.append({'table':f'delivered orders missing {col}','raw_rows':int(fact[col].isna().sum())})
    if fact.empty or fact.item_value.isna().any(): raise ValueError('No delivered orders or delivered orders without item records; investigate before calculating sales.')
    fact['payment_minus_item_freight_brl']=fact.payment_value-fact.item_value-fact.freight_value
    assert fact.order_id.is_unique and np.isclose(fact.item_value.sum(),items.price.sum())
    assert np.isclose(fact.payment_value.sum(),t['payments'].loc[t['payments'].order_id.isin(fact.order_id),'payment_value'].sum())
    audit.append({'table':'delivered orders payment difference > BRL 0.02 (observed only)','raw_rows':int(fact.payment_minus_item_freight_brl.abs().gt(.02).sum())})
    return t, fact, items, pd.DataFrame(audit)

def rfm(fact):
    # Fixed as-of date = last delivered purchase + 1 day; observed spending, not predicted CLV.
    d=fact.assign(purchase=pd.to_datetime(fact.purchase_date)); asof=d.purchase.max()+pd.Timedelta(days=1)
    r=d.groupby('customer_unique_id',as_index=False).agg(last_purchase=('purchase','max'),frequency=('order_id','size'),monetary_brl=('item_value','sum'))
    r['recency_days']=(asof-r.last_purchase).dt.days
    # Ties stay tied; percentile cutoffs avoid arbitrary qcut splitting for one-time buyers.
    r['r_score']=np.ceil(r.recency_days.rank(method='average',pct=True,ascending=False)*5).astype(int)
    r['m_score']=np.ceil(r.monetary_brl.rank(method='average',pct=True)*5).astype(int)
    r['segment']=np.select([(r.frequency>1)&(r.r_score>=4), (r.frequency>1)&(r.r_score<=2), r.frequency>1, (r.r_score>=4)&(r.m_score>=4), r.r_score>=4, r.r_score<=2],['Active repeat','Lapsed repeat','Other repeat','Recent high spend','Recent one-time','Older one-time'],default='Other one-time')
    r['as_of_date']=asof.date().isoformat(); return r

def complete_cohorts(cohort, fact):
    # Include observed zero activity, never fill future/right-censored months.
    end=pd.Period(fact.month.max(),freq='M'); rows=[]
    for start,grp in cohort.groupby('cohort'):
        limit=end.ordinal-pd.Period(start,freq='M').ordinal; size=int(grp.cohort_size.iloc[0]); observed=grp.set_index('month_index').active_customers
        for i in range(limit+1):
            n=int(observed.get(i,0)); rows.append((start,i,n,size,round(100*n/size,2)))
    return pd.DataFrame(rows,columns=cohort.columns)

def run(data_dir, out_dir, mode='real'):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    t,fact,items,audit=prepare(load(data_dir)); db=out/'olist.sqlite'
    if db.exists(): db.unlink()
    results={}
    with closing(sqlite3.connect(db)) as conn, conn:
        for name,df in {**t,'order_fact':fact,'item_fact':items}.items(): df.to_sql(name,conn,index=False,if_exists='replace')
        conn.execute('CREATE UNIQUE INDEX ix_order_fact ON order_fact(order_id)')
        conn.execute('CREATE INDEX ix_item_order ON item_fact(order_id)')
        sql=(Path(__file__).parent/'analysis.sql').read_text(); parts=re.split(r'^-- name: (\w+)\s*$',sql,flags=re.M)
        for name,query in zip(parts[1::2],parts[2::2]): results[name]=pd.read_sql_query(query,conn)
    results['cohorts']=complete_cohorts(results['cohorts'],fact)
    r=rfm(fact); results['rfm_segments']=r.groupby('segment',as_index=False).agg(customers=('customer_unique_id','size'),observed_spend_brl=('monetary_brl','sum'),avg_recency_days=('recency_days','mean'),avg_frequency=('frequency','mean')).sort_values('observed_spend_brl',ascending=False)
    results.update(order_fact=fact,item_fact=items,payment_fact=t['payments'].loc[t['payments'].order_id.isin(fact.order_id)].copy(),rfm_customers=r,data_quality=audit)
    assert int(results['kpis'].orders.iloc[0])==len(fact)
    assert int(results['rfm_segments'].customers.sum())==fact.customer_unique_id.nunique()
    assert (results['cohorts'].query('month_index == 0').retention_pct==100).all()
    for name,df in results.items(): df.to_csv(out/f'{name}.csv',index=False)
    meta={'mode':mode,'scope':'Delivered orders only; order status table includes all orders','currency':'BRL','first_purchase':fact.purchase_date.min(),'last_purchase':fact.purchase_date.max(),'warning':'Synthetic test fixture, not Olist results' if mode=='demo' else 'Observational historical dataset; partial edge months and cohort censoring apply.'}
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)); return results,meta

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--out',default='outputs/real'); p.add_argument('--mode',choices=['real','demo'],default='real'); a=p.parse_args(); results,meta=run(a.data,a.out,a.mode); print(meta); print(results['kpis'].to_string(index=False))
