"""Build licensed data and static detail pages. Python stdlib only."""
import csv, io, json, zipfile, re, urllib.request, sys, html, os, datetime, hashlib
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
VERSION='31.1'
SOURCE='https://www.onetcenter.org/dl_files/database/db_31_1_text.zip'
LICENSE='https://www.onetcenter.org/license_db.html'
GROUPS={
'11':['Management','การบริหาร'],'13':['Business & finance','ธุรกิจและการเงิน'],'15':['Computing & mathematics','คอมพิวเตอร์และคณิตศาสตร์'],'17':['Architecture & engineering','สถาปัตยกรรมและวิศวกรรม'],'19':['Science','วิทยาศาสตร์'],'21':['Community & social services','ชุมชนและสังคม'],'23':['Legal','กฎหมาย'],'25':['Education & library','การศึกษาและห้องสมุด'],'27':['Arts, media & sports','ศิลปะ สื่อ และกีฬา'],'29':['Healthcare practitioners','วิชาชีพสุขภาพ'],'31':['Healthcare support','งานสนับสนุนสุขภาพ'],'33':['Protective services','ความปลอดภัย'],'35':['Food & hospitality','อาหารและการบริการ'],'37':['Cleaning & maintenance','ทำความสะอาดและดูแลอาคาร'],'39':['Personal services','บริการส่วนบุคคล'],'41':['Sales','การขาย'],'43':['Office & administration','สำนักงานและธุรการ'],'45':['Farming, fishing & forestry','เกษตร ประมง และป่าไม้'],'47':['Construction & extraction','ก่อสร้างและเหมืองแร่'],'49':['Installation & repair','ติดตั้งและซ่อมบำรุง'],'51':['Production','การผลิต'],'53':['Transportation & logistics','ขนส่งและโลจิสติกส์'],'55':['Military','งานทหาร']}
def read_url(url):
    with urllib.request.urlopen(url, timeout=90) as r:
        return r.read(50_000_000)
def fetch():
    # Only admit versions explicitly confirming CC BY 4.0 on official license page.
    page=read_url(LICENSE).decode('utf-8')
    version=re.search(r'O\*NET(?:®|&reg;)?\s+(\d+\.\d+)\s+Database Content License',page)
    if not version or 'creativecommons.org/licenses/by/4.0' not in page:
        raise ValueError('Could not verify source release and license; preserve previous data.')
    v=version.group(1)
    if v != VERSION:
        raise ValueError(f'New version {v}: review license, exceptions and schema before changing VERSION.')
    return read_url(SOURCE), v
def build(raw, version):
    z=zipfile.ZipFile(io.BytesIO(raw))
    def rows(n):
        p=next(p for p in z.namelist() if p.endswith('/'+n+'.txt'))
        return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig')),delimiter='\t'))
    zones={r['O*NET-SOC Code']:int(r['Job Zone']) for r in rows('Job Zones')}
    skills=defaultdict(list)
    for name in ['Essential Skills','Transferable Skills']:
        for r in rows(name):
            if r['Scale ID']=='IM' and r['Recommend Suppress']=='N' and r['Not Relevant']!='Y':
                skills[r['O*NET-SOC Code']].append((float(r['Data Value']),r['Element Name']))
    tasks=defaultdict(list)
    for r in rows('Task Statements'):
        if r['Task Type']=='Core' and len(tasks[r['O*NET-SOC Code']])<4:
            tasks[r['O*NET-SOC Code']].append(r['Task'])
    translations=json.loads((ROOT/'scripts/th_titles.json').read_text())
    result=[]
    seen=set()
    for r in rows('Occupation Data'):
        code=r['O*NET-SOC Code']; title=r['Title'].strip(); desc=r['Description'].strip()
        if not re.fullmatch(r'\d{2}-\d{4}\.\d{2}',code) or code in seen or not title or not desc or code[:2] not in GROUPS:
            raise ValueError(f'Invalid/duplicate occupation {code}')
        seen.add(code)
        result.append(dict(id=code,title=title,thai=translations.get(code,''),description=desc,group=code[:2],zone=zones.get(code),skills=[n for _,n in sorted(skills[code],key=lambda x:(-x[0],x[1]))[:5]],tasks=tasks[code],url='https://www.onetonline.org/link/summary/'+code))
    assert len(result)>=1000 and len({r['title'].casefold() for r in result})==len(result)
    result.sort(key=lambda r:r['id'])
    return dict(version=version,source=SOURCE,license='CC BY 4.0',source_sha256=hashlib.sha256(raw).hexdigest(),groups=GROUPS,careers=result)
def esc(x): return html.escape(str(x),quote=True)
def write(data):
    out=DOCS/'data/careers.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    old=json.loads(out.read_text()) if out.exists() else {}
    if old.get('source_sha256')==data['source_sha256'] and old.get('careers')==data['careers']:
        data['updated']=old['updated']
    else:
        data['updated']=data.get('updated') or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    out.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    details=DOCS/'career'; details.mkdir(exist_ok=True)
    base=os.environ.get('SITE_URL','').rstrip('/')
    links=['/','/privacy.html','/terms.html','/sources.html']
    for c in data['careers']:
        title=esc(c['title']); thai=esc(c['thai']); desc=esc(c['description']); code=c['id']; g=esc(GROUPS[c['group']][0]); gt=esc(GROUPS[c['group']][1])
        url=f'/career/{code}.html'; links.append(url)
        canonical=f'<link rel="canonical" href="{esc(base+url)}">' if base else ''
        skills=''.join(f'<li>{esc(s)}</li>' for s in c['skills']) or '<li>Not available / ไม่มีข้อมูล</li>'
        tasks=''.join(f'<li>{esc(s)}</li>' for s in c['tasks']) or '<li>Not available / ไม่มีข้อมูล</li>'
        (details/(code+'.html')).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | CareerAtlas</title><meta name="description" content="{desc[:155]}">{canonical}<link rel="stylesheet" href="../style.css"></head><body><header class="top"><a class="brand" href="../">CareerAtlas<span>.</span></a><a href="../">Explore careers / สำรวจอาชีพ</a></header><main class="detail"><a href="../">← All careers / ทุกอาชีพ</a><p class="eyebrow">{g} · {gt} · {code}</p><h1>{title}</h1><p class="subtitle">{thai or 'Thai title not yet available / ยังไม่มีคำแปลชื่ออาชีพ'}</p><div class="panel"><h2>Overview / ลักษณะงาน</h2><p>{desc}</p><p class="muted">US occupational profile · English source text / ข้อมูลต้นฉบับจากสหรัฐฯ</p></div><div class="panel"><h2>Preparation / ระดับการเตรียมตัว</h2><p>Job Zone: {c['zone'] or 'Not available / ไม่มีข้อมูล'}</p><p>1–5: lower to greater preparation / จากเตรียมตัวน้อยไปมาก ไม่ใช่ข้อกำหนดวุฒิในไทย</p></div><div class="panel"><h2>Top rated skills / ทักษะสำคัญ</h2><ul>{skills}</ul><h2>Selected core tasks / งานหลักบางส่วน</h2><ul>{tasks}</ul></div><a class="primary" href="{esc(c['url'])}">Original occupation profile ↗</a><p class="muted"><a href="../sources.html">Data source and attribution / แหล่งข้อมูลและสิทธิ์</a> · O*NET® {data['version']} Database · USDOL/ETA · CC BY 4.0</p></main></body></html>'''.replace('{version}',data['version']),encoding='utf-8')
    for p in details.glob('*.html'):
        if p.stem not in {c['id'] for c in data['careers']}: p.unlink()
    # Sitemap requires absolute deployment URLs; do not invent a host.
    if base:
        (DOCS/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(base+p)}</loc></url>' for p in links)+'</urlset>\n')
        (DOCS/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
    else:
        (DOCS/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>\n')
        (DOCS/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    log=DOCS/'data/update.json'
    log.write_text(json.dumps(dict(last_success=data['updated'],version=data['version'],total=len(data['careers']),thai_titles=sum(bool(c['thai']) for c in data['careers']),sha256=data['source_sha256']),ensure_ascii=False,indent=2)+'\n')
    print('Validated',len(data['careers']),'occupations')
if __name__=='__main__':
    raw,v=(Path(sys.argv[1]).read_bytes(),VERSION) if len(sys.argv)>1 else fetch()
    write(build(raw,v))
