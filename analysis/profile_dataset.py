"""Profile the nine Olist CSV files and regenerate core analytical outputs.
Run from repository root: python analysis/profile_dataset.py
Requires pandas. Accepts archive.zip or extracted CSVs in data/raw/.
"""
from pathlib import Path
import zipfile, pandas as pd, json
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/"data/raw"; OUT=ROOT/"outputs"; OUT.mkdir(exist_ok=True)
frames={}
if (RAW/"archive.zip").exists():
    with zipfile.ZipFile(RAW/"archive.zip") as z:
        for n in z.namelist():
            if n.endswith(".csv"): frames[Path(n).name]=pd.read_csv(z.open(n),low_memory=False)
else:
    for p in RAW.glob("*.csv"): frames[p.name]=pd.read_csv(p,low_memory=False)
if len(frames)!=9: raise SystemExit(f"Expected nine CSV files in {RAW}; found {len(frames)}")
inventory=[]; nulls=[]
for name,d in frames.items():
    inventory.append({"file":name,"rows":len(d),"columns":len(d.columns)})
    for col in d: nulls.append({"file":name,"column":col,"null_count":int(d[col].isna().sum()),"null_pct":round(d[col].isna().mean()*100,3)})
pd.DataFrame(inventory).to_csv(OUT/"table_inventory.csv",index=False)
pd.DataFrame(nulls).to_csv(OUT/"column_null_profile.csv",index=False)
keymap={"olist_customers_dataset.csv":["customer_id"],"olist_orders_dataset.csv":["order_id"],"olist_products_dataset.csv":["product_id"],"olist_sellers_dataset.csv":["seller_id"],"olist_order_items_dataset.csv":["order_id","order_item_id"],"olist_order_payments_dataset.csv":["order_id","payment_sequential"],"olist_order_reviews_dataset.csv":["review_id"],"product_category_name_translation.csv":["product_category_name"]}
keyrows=[]
for fn,cols in keymap.items():
 d=frames[fn]; keyrows.append({"file":fn,"key":" + ".join(cols),"duplicate_key_rows":int(d.duplicated(cols).sum()),"null_key_rows":int(d[cols].isna().any(axis=1).sum())})
pd.DataFrame(keyrows).to_csv(OUT/"key_quality_checks.csv",index=False)
relations=[("orders.customer_id","olist_orders_dataset.csv","customer_id","olist_customers_dataset.csv","customer_id"),("items.order_id","olist_order_items_dataset.csv","order_id","olist_orders_dataset.csv","order_id"),("items.product_id","olist_order_items_dataset.csv","product_id","olist_products_dataset.csv","product_id"),("items.seller_id","olist_order_items_dataset.csv","seller_id","olist_sellers_dataset.csv","seller_id"),("payments.order_id","olist_order_payments_dataset.csv","order_id","olist_orders_dataset.csv","order_id"),("reviews.order_id","olist_order_reviews_dataset.csv","order_id","olist_orders_dataset.csv","order_id")]
fk=[]
for label,cf,cc,pf,pc in relations:
 vals=frames[cf][cc].dropna().astype(str); parents=set(frames[pf][pc].dropna().astype(str))
 fk.append({"relationship":label,"child_non_null_rows":len(vals),"orphan_rows":int((~vals.isin(parents)).sum())})
pd.DataFrame(fk).to_csv(OUT/"foreign_key_checks.csv",index=False)
orders=frames["olist_orders_dataset.csv"].copy(); items=frames["olist_order_items_dataset.csv"].copy(); customers=frames["olist_customers_dataset.csv"]; products=frames["olist_products_dataset.csv"]; payments=frames["olist_order_payments_dataset.csv"]; reviews=frames["olist_order_reviews_dataset.csv"]; sellers=frames["olist_sellers_dataset.csv"]; trans=frames["product_category_name_translation.csv"]
for c in ["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"]: orders[c]=pd.to_datetime(orders[c],errors="coerce")
items["price"]=pd.to_numeric(items.price,errors="coerce"); items["freight_value"]=pd.to_numeric(items.freight_value,errors="coerce")
io=items.groupby("order_id",as_index=False).agg(item_sales_value=("price","sum"),freight_value=("freight_value","sum"),item_count=("order_item_id","count"))
po=payments.groupby("order_id",as_index=False).agg(payment_value=("payment_value","sum"),payment_records=("payment_sequential","count"))
base=orders.merge(io,on="order_id",how="left").merge(po,on="order_id",how="left")
base["month"]=base.order_purchase_timestamp.dt.to_period("M").astype(str)
base.groupby("month",dropna=False).agg(orders=("order_id","nunique"),item_sales_value=("item_sales_value","sum"),freight_value=("freight_value","sum")).reset_index().to_csv(OUT/"monthly_sales_trend.csv",index=False)
cat=items.merge(products[["product_id","product_category_name"]],on="product_id").merge(trans,on="product_category_name",how="left")
cat["category"]=cat.product_category_name_english.fillna(cat.product_category_name).fillna("Unknown / not provided")
cat.groupby("category",as_index=False).agg(item_sales_value=("price","sum"),items_sold=("order_item_id","count")).sort_values("item_sales_value",ascending=False).to_csv(OUT/"category_performance.csv",index=False)
payments.groupby("payment_type",as_index=False).agg(payment_value=("payment_value","sum"),payment_records=("payment_sequential","count")).sort_values("payment_value",ascending=False).to_csv(OUT/"payment_mix.csv",index=False)
reviews_join=reviews.merge(orders[["order_id","order_status","order_delivered_customer_date","order_estimated_delivery_date"]],on="order_id")
reviews_join=reviews_join[(reviews_join.order_status=="delivered")&reviews_join.order_delivered_customer_date.notna()&reviews_join.order_estimated_delivery_date.notna()].copy()
reviews_join["delivery_timing"]=(reviews_join.order_delivered_customer_date>reviews_join.order_estimated_delivery_date).map({True:"Late",False:"On time"})
reviews_join.groupby("delivery_timing",as_index=False).agg(review_count=("review_id","count"),avg_review_score=("review_score","mean")).to_csv(OUT/"reviews_by_delivery_timing.csv",index=False)
items.merge(sellers[["seller_id","seller_state"]],on="seller_id").groupby("seller_state",as_index=False).agg(item_sales_value=("price","sum"),items_sold=("order_item_id","count")).sort_values("item_sales_value",ascending=False).to_csv(OUT/"seller_state_performance.csv",index=False)
customers_orders=orders.merge(customers[["customer_id","customer_unique_id"]],on="customer_id").groupby("customer_unique_id").order_id.nunique()
eligible=base[(base.order_status=="delivered")&base.order_delivered_customer_date.notna()&base.order_estimated_delivery_date.notna()]
late=eligible.order_delivered_customer_date>eligible.order_estimated_delivery_date
summary={"dataset_rows":{r["file"]:r["rows"] for r in inventory},"orders_total":int(orders.order_id.nunique()),"orders_delivered":int((orders.order_status=="delivered").sum()),"item_sales_value":round(float(items.price.sum()),2),"freight_value":round(float(items.freight_value.sum()),2),"average_review_score":round(float(pd.to_numeric(reviews.review_score).mean()),3),"delivered_orders_delivery_eligible":len(eligible),"late_delivered_orders":int(late.sum()),"late_delivery_rate_pct":round(float(late.mean()*100),2),"unique_customers":int(customers_orders.index.nunique()),"customers_with_2plus_orders":int((customers_orders>=2).sum()),"repeat_customer_rate_pct":round(float((customers_orders>=2).mean()*100),2),"notes":["Item sales value is SUM(order_items.price), excluding freight; not profit or accounting revenue.","Item and payment records are aggregated separately to order grain before joining."]}
(OUT/"key_metrics.json").write_text(json.dumps(summary,indent=2))
(OUT/"analysis_summary.md").write_text("# Analysis summary\n\n"+json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
