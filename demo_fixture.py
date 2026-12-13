"""Deterministic synthetic Olist-shaped data, solely for smoke tests and demonstration."""
from pathlib import Path
import pandas as pd
import numpy as np
from pipeline import FILES

def make_demo(path):
    rng=np.random.default_rng(42); path=Path(path); path.mkdir(parents=True,exist_ok=True)
    n=600; orders=[]; customers=[]; items=[]; payments=[]; reviews=[]
    states=['SP','RJ','MG','PR','BA']; cats=['bed_bath','electronics','sports','health','unknown_local']; products=[(f'p{i}',cats[i%5]) for i in range(20)]; sellers=[(f's{i}',states[i%5]) for i in range(10)]
    for i in range(n):
        oid=f'o{i:04}'; cid=f'c{i:04}'; uid=f'u{(i if i<470 else int(rng.integers(0,470))):04}'
        day=pd.Timestamp('2017-01-01')+pd.Timedelta(days=int(i*365/n),hours=int(rng.integers(8,22)))
        status='canceled' if i%23==0 else 'delivered'; late=i%7==0; est=day.normalize()+pd.Timedelta(days=10)
        actual=day+pd.Timedelta(days=12 if late else int(rng.integers(2,10))); actual=actual if status=='delivered' and i%31!=0 else pd.NaT
        orders.append((oid,cid,status,day,actual,est)); customers.append((cid,uid,states[i%5])); total=0
        for j in range(1,2+(i%4==0)):
            price=round(float(rng.uniform(15,250)),2); freight=round(float(rng.uniform(5,30)),2); total+=price+freight
            items.append((oid,j,f'p{int(rng.integers(20))}',f's{int(rng.integers(10))}',price,freight))
        first=round(total*.7,2) if i%11==0 else round(total,2); payments.append((oid,1,'credit_card' if i%3 else 'boleto',first))
        if i%11==0: payments.append((oid,2,'voucher',round(total-first,2)))
        if i%13!=0: reviews.append((f'r{i}',oid,2 if late else int(rng.integers(3,6))))
        if i%37==0: reviews.append((f'r{i}b',oid,3))
    frames={'orders':pd.DataFrame(orders,columns=['order_id','customer_id','order_status','order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date']), 'customers':pd.DataFrame(customers,columns=['customer_id','customer_unique_id','customer_state']), 'items':pd.DataFrame(items,columns=['order_id','order_item_id','product_id','seller_id','price','freight_value']), 'payments':pd.DataFrame(payments,columns=['order_id','payment_sequential','payment_type','payment_value']), 'reviews':pd.DataFrame(reviews,columns=['review_id','order_id','review_score']), 'products':pd.DataFrame(products,columns=['product_id','product_category_name']), 'sellers':pd.DataFrame(sellers,columns=['seller_id','seller_state']), 'translations':pd.DataFrame([(c,c.replace('_',' ').title()) for c in cats[:-1]],columns=['product_category_name','product_category_name_english'])}
    frames['items']=pd.concat([frames['items'],frames['items'].iloc[[0]]],ignore_index=True)
    for k,df in frames.items(): df.to_csv(path/FILES[k],index=False)
    (path/'SYNTHETIC_DEMO_ONLY.txt').write_text('Generated synthetic test fixture. Not Olist commercial data.\n')
    return path
if __name__=='__main__': make_demo('demo_data')
