from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from statistics import correlation,median
from common import asset,chart,output,read,facts
ROOT=Path(__file__).resolve().parent
FSRC='https://www.gov.uk/government/statistics/sub-regional-fuel-poverty-data-2026-2024-data'
ESRC='https://www.gov.uk/government/statistical-data-sets/live-tables-on-energy-performance-of-new-and-existing-dwellings-in-england-and-wales-annual'
FURL='https://assets.publishing.service.gov.uk/media/6a02febf81a251700a20b42a/fuel-poverty-sub-regional-2026-2024-data-tables.xlsx'
EURL='https://assets.publishing.service.gov.uk/media/6ae0bfb3779378370fd80a4b/LT_4_Map_data_-_Median_energy_efficiency_rating_2026.ods'
FSHA='3716dbf207cddffa400491de37b85b912f25a701ff0cc55efd93c54152aae30a'
ESHA='82d6863cf5cc791f8811a03bb11e4b0dda7b79cdc32319003fdd431bf31e6344'
LAPREFIX=('E06','E07','E08','E09')
def read_fuel(p):
    from openpyxl import load_workbook
    it=iter(load_workbook(p,read_only=True,data_only=True)['Table 2'].values)
    assert '2024' in next(it)[0]; next(it);head=next(it);assert 'fuel poor' in head[6]
    out={}
    for row in it:
        code,region,county,local,n,k,pct=row[:7]
        if not isinstance(code,str) or not code.startswith(LAPREFIX):continue
        assert code not in out and isinstance(n,int) and isinstance(k,int) and 0<=k<=n and abs(100*k/n-pct)<1e-7
        out[code]=dict(code=code,area=local or county,region=region.strip().title(),households=n,fuel_poor_households=k,fuel_poor_pct=round(pct,5))
    return out
def read_epc(p):
    ns='{urn:oasis:names:tc:opendocument:xmlns:table:1.0}'
    with ZipFile(p) as z:root=ET.fromstring(z.read('content.xml'))
    table=next(t for t in root.findall('.//'+ns+'table') if t.get(ns+'name')=='LT_1_1')
    rows=[]
    for r in table.findall(ns+'table-row'):
        vals=[''.join(''.join(p.itertext()) for p in c.findall('.//{*}p')).strip() for c in r]
        rows.append(vals)
    assert rows[3][2:4]==['All Dwellings','Existing Houses']
    out={}
    for r in rows[4:]:
        if not r or not r[0].startswith(LAPREFIX):continue
        code=r[0];assert code not in out
        out[code]=dict(epc_area=r[1],epc_median_all=int(r[2]) if r[2].isdigit() else '',epc_median_existing_houses=int(r[3]) if r[3].isdigit() else '')
    return out
def extract(f,e):
    fuel=read_fuel(f);epc=read_epc(e)
    fields=('epc_area','epc_median_all','epc_median_existing_houses')
    return [dict(r,**(epc.get(code) or dict.fromkeys(fields,''))) for code,r in sorted(fuel.items())],sorted(set(epc)-set(fuel))
def ranks(x):
    ordered=sorted(enumerate(x),key=lambda z:z[1]);out=[0.0]*len(x);i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and ordered[j][1]==ordered[i][1]:j+=1
        for k in range(i,j):out[ordered[k][0]]=(i+j-1)/2+1
        i=j
    return out
def evaluate(rows):
    assert len(rows)==296 and len({r['code'] for r in rows})==296
    for r in rows:
        assert abs(int(r['fuel_poor_households'])/int(r['households'])*100-float(r['fuel_poor_pct']))<=.000006
    result={}
    for k in ('epc_median_all','epc_median_existing_houses'):
        good=[r for r in rows if r[k]]
        x=[float(r['fuel_poor_pct']) for r in good];y=[int(r[k]) for r in good];assert all(0<=v<=100 for v in y)
        result[k]=dict(matched=len(good),pearson=round(correlation(x,y),3),spearman=round(correlation(ranks(x),ranks(y)),3))
    return result
def main():
    ap=ArgumentParser();ap.add_argument('--refresh',action='store_true');ap.add_argument('--extract',action='store_true');a=ap.parse_args()
    if a.extract or a.refresh:
        rows,only=extract(asset(ROOT,'source.xlsx',FURL,FSHA,a.refresh),asset(ROOT,'epc.ods',EURL,ESHA,a.refresh))
        output(ROOT/'data.csv',rows);(ROOT/'epc_only_codes.txt').write_text('\n'.join(only)+('\n' if only else ''))
    rows=read(ROOT/'data.csv');m=evaluate(rows);view=sorted(rows,key=lambda r:float(r['fuel_poor_pct']),reverse=True)
    facts(ROOT,dict(fuel_areas=len(rows),association=m,unmatched_fuel_codes=[r['code'] for r in rows if not r['epc_area']],epc_only_codes=(ROOT/'epc_only_codes.txt').read_text().splitlines(),highest_observed_fuel_share=view[0]))
    for r in view:r['fuel_poor_pct']=f"{float(r['fuel_poor_pct']):.2f}"
    cols=[('area','Local authority'),('region','English region'),('households','Estimated households'),('fuel_poor_households','Estimated fuel poor'),('fuel_poor_pct','Estimated LILEE %'),('epc_median_all','Median EPC all'),('epc_median_existing_houses','Median EPC existing houses')]
    chart(ROOT,'Fuel poverty and housing energy efficiency','England · 2024 modelled LILEE · EPC snapshot April 2016 to March 2026','Join is by GSS code, not name and never by property or person. The mixed-vintage aggregate association is descriptive only. LILEE already includes an efficiency criterion; this is not independent external validation or a causal estimate. EPC coverage is selective. Blank means unmatched or unavailable.',view,cols,[('DESNZ fuel poverty Table 2',FSRC),('MHCLG EPC LT_4.1',ESRC)],f"Fuel-poverty estimates for {len(rows)} authorities; {m['epc_median_all']['matched']} matched all-dwelling EPC scores (Spearman {m['epc_median_all']['spearman']:+.3f}).")
if __name__=='__main__':main()
