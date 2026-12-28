"""Overture Places 2026-12-16.0: Planet Fitness and Walmart locations."""
import duckdb,urllib.request,re,os
if not(os.path.exists('overture.csv') and os.path.exists('overture_retail.parquet')):
    c=duckdb.connect();c.execute("install httpfs;load httpfs");H='https://overturemaps-us-west-2.s3.amazonaws.com/'
    u=[H+k for k in re.findall(r'<Key>([^<]+parquet)</Key>',urllib.request.urlopen(H+'?list-type=2&prefix=release/2026-12-16.0/theme=places/').read().decode())]
    q="""select names.primary as name, confidence, addresses[1].freeform addr, addresses[1].locality city, addresses[1].region st, bbox.xmin lon, bbox.ymin lat, operating_status os from read_parquet(?) where bbox.xmin between -180 and -65 and bbox.ymin between 18 and 72 and addresses[1].country='US' and names.primary in ({})"""
    c.execute("create table p as "+q.format("'Planet Fitness','Planet Fitness Club'"),[u]);c.execute("copy p to 'overture.csv' (header)")
    c.execute("create table w as "+q.format("'Walmart','Walmart Supercenter','Walmart Neighborhood Market'").replace('confidence,','confidence cf,'),[u]);c.execute("copy w to 'overture_retail.parquet'")
