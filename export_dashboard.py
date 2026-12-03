from contextlib import closing
from datetime import datetime
from pathlib import Path
import argparse
import json
import sqlite3

ROOT = Path(__file__).resolve().parent
FIELDS = {
    'sale': ('name','product','delivery','amount','qty','orders','returns'),
    'option': ('name','product','option_id','option_name','amount','qty'),
    'ads': ('report','name','ad_group','product','spend','revenue14','impressions','clicks'),
    'keyword': ('report','rank','name','volume'),
    'hq': ('name','item_code','sku','option_name','available','normal','today_received'),
    'warehouse': ('name','sku','product','option_name','available','pending','recommendation','sold7'),
    'receipt': ('name','sku','package','status','requested','received','normal'),
    'application': ('name','sku','package','status','requested'),
}
TOTALS = {
    'sale': ('amount','qty','orders','returns'),
    'option': ('amount','qty','orders'),
    'ads': ('spend','revenue14','impressions','clicks'),
    'keyword': (),
    'hq': ('available','normal','today_received'),
    'warehouse': ('available','pending','recommendation','sold7'),
    'receipt': ('requested','received','normal'),
    'application': ('requested',),
}
ORDER = dict(sale='amount DESC', option='amount DESC', ads='spend DESC',
             keyword='rank, report', hq='available DESC', warehouse='recommendation DESC',
             receipt='received DESC', application='requested DESC')
MARKER = '<script id="embedded" type="application/json">null</script>'

def export(database, destination):
    with closing(sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA temp_store=MEMORY')
        domains = {}
        for kind, fields in FIELDS.items():
            totals = ','.join(['count(*) rows','count(DISTINCT source_id) report_count']+
                              [f'sum({field}) {field}' for field in TOTALS[kind]])
            trend = [dict(r) for r in db.execute(
                'SELECT day,'+totals+' FROM facts WHERE kind=? GROUP BY day ORDER BY day',(kind,))]
            if not trend:
                raise ValueError('No reports: '+kind)
            if kind == 'ads':
                for day in trend:
                    day['roas'] = (day['revenue14']/day['spend']*100
                                   if day['revenue14'] is not None and day['spend'] else None)
            rows = [dict(r) for r in db.execute(
                'SELECT '+','.join(fields)+' FROM facts WHERE kind=? AND day=? ORDER BY '
                +ORDER[kind]+', source_id,row_no LIMIT 500',(kind,trend[-1]['day']))]
            domains[kind] = dict(trend=trend,rows=rows,fields=fields)
        quality = [dict(r) for r in db.execute('SELECT state, count(*) count FROM source GROUP BY state')]
    payload = json.dumps(dict(version=1,title='\ub9ac\uc5bc\ucf54\ucf54 \uc6b4\uc601 \ub300\uc2dc\ubcf4\ub4dc',
                              generated=datetime.now().isoformat(timespec='minutes'),
                              quality=quality,domains=domains),ensure_ascii=False,separators=(',',':'),
                         allow_nan=False)
    template = (ROOT/'index.html').read_text(encoding='utf-8')
    if template.count(MARKER)!=1:
        raise ValueError('Expected exactly one embedded data slot')
    destination.mkdir(parents=True,exist_ok=True)
    (destination/'operation-data.json').write_text(payload,encoding='utf-8')
    safe = payload.replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    (destination/'Realcoco-Overview.html').write_text(
        template.replace(MARKER,MARKER.replace('>null<','>'+safe+'<')),encoding='utf-8')
    print('Export complete:',destination)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    default = ROOT.parent/'Realcoco-Data-Center'
    parser.add_argument('--database',type=Path,default=default/'realcoco.sqlite')
    parser.add_argument('--output',type=Path,default=default)
    args = parser.parse_args()
    export(args.database,args.output)
