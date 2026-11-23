"""Reproducible PNG + SVG technical diagrams. No changes to application code."""
from pathlib import Path
from html import escape
from PIL import Image, ImageDraw, ImageFont
from gateway_model import TABLES, write_schema
import json, textwrap
ROOT=Path(__file__).parent
MANIFEST=[]
T={t['name']:t for t in TABLES}
class Diagram:
 def __init__(self,title,subtitle,w=1920,h=1200):
  self.w,self.h=w,h;self.img=Image.new('RGB',(w,h),'white');self.d=ImageDraw.Draw(self.img)
  self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>{escape(title)}</title><rect width="100%" height="100%" fill="white"/>']
  self.text(64,44,title,48 if w==1920 else 68,True)
  self.text(64,113 if w==1920 else 145,subtitle,25 if w==1920 else 36)
 def text(self,x,y,t,size=25,bold=False):
  f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size)
  if x+self.d.textlength(t,font=f)>self.w-38:raise ValueError('Text exceeds page: '+t)
  if y+size>self.h:raise ValueError('Text below page: '+t)
  self.d.text((x,y),t,font=f,fill='black',anchor='lt')
  self.s.append(f'<text x="{x}" y="{y+size*.8}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}">{escape(t)}</text>')
 def line(self,x,y,x2,y2,w=2):
  self.d.line((x,y,x2,y2),fill='black',width=w)
  self.s.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="black" stroke-width="{w}"/>')
 def rect(self,x,y,w,h):
  self.d.rectangle((x,y,x+w,y+h),fill='white',outline='black',width=2)
  self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="black" stroke-width="2"/>')
 def route(self,points):
  for a,b in zip(points,points[1:]):self.line(*a,*b,3)
 def save(self,slug,title):
  self.line(64,self.h-72,self.w-64,self.h-72)
  self.text(64,self.h-49,'Learning model | database: paymesh_mapping_lab | schema: paymesh_mapping | Java mappings are exercises',21 if self.w==1920 else 29)
  (ROOT/(slug+'.svg')).write_text(''.join(self.s)+'</svg>')
  self.img.save(ROOT/(slug+'.png'),dpi=(160,160))
  MANIFEST.append({'file':slug,'title':title})
def typ(c):return c['sql'].split(' NOT NULL')[0].split(' PRIMARY')[0].split(' REFERENCES')[0].split(' DEFAULT')[0]
def card(d,name,x,y,w=1020):
 t=T[name];h=112+len(t['fields'])*43
 d.rect(x,y,w,h);d.text(x+24,y+22,name,40,True);d.line(x,y+80,x+w,y+80)
 for i,c in enumerate(t['fields']):
  yy=y+100+i*43;d.text(x+24,yy,c['name'],29,'PK' in c['role'] or 'FK' in c['role'])
  d.text(x+500,yy,typ(c),27);d.text(x+w-166,yy,c['role'],25,True)
 return h
def overview():
 d=Diagram('PayMesh | payment gateway learning ERD','Eight tables. All columns shown. Relationship labels describe rows, not Java collection loading.',3600,2640)
 positions={'merchants':(80,250),'merchant_currencies':(1290,250),'currencies':(2500,250),
 'merchant_profiles':(80,1050),'payments':(1290,1050),'payment_attempts':(2500,1050),
 'refunds':(80,1930),'outbox_events':(2500,1930)}
 hs={n:card(d,n,x,y) for n,(x,y) in positions.items()}
 d.route([(1100,380),(1290,380)]);d.text(1115,331,'1 : 0..*',28,True)
 d.route([(2310,380),(2500,380)]);d.text(2324,331,'0..* : 1',28,True)
 d.route([(590,250+hs['merchants']),(590,1050)]);d.text(615,660,'1 merchant',31,True);d.text(615,940,'0..1 profile',31,True)
 d.route([(970,250+hs['merchants']),(970,860),(1470,860),(1470,1050)]);d.text(1005,800,'1 merchant owns 0..* payments',30,True)
 d.route([(2630,250+hs['currencies']),(2630,860),(2130,860),(2130,1050)]);d.text(2170,800,'1 currency prices 0..* payments',30,True)
 d.route([(2310,1300),(2500,1300)]);d.text(2325,1250,'1 : 0..*',28,True)
 d.route([(1470,1050+hs['payments']),(1470,1830),(590,1830),(590,1930)]);d.text(660,1770,'1 payment has 0..* refunds',30,True)
 d.route([(2130,1050+hs['payments']),(2130,1830),(3010,1830),(3010,1930)]);d.text(2250,1770,'1 payment has 0..* events',30,True)
 d.text(1290,590,'PK: (merchant_id, currency_code)',30,True);d.text(1290,641,'The link carries enabled_at.',29)
 d.text(80,1640,'payments: UNIQUE (merchant_id, idempotency_key)',30,True)
 d.rect(1290,1930,1020,440)
 for i,t in enumerate(['Read this diagram','PK = primary key; FK = foreign key','UQ = unique; NULL = optional value','0..* means zero or more child rows','Amount is a value, not a separate table.','No automatic delete cascades.','Payments select the currency.','Refunds inherit it through payment.']):d.text(1315,1955+i*47,t,31 if i else 38,i==0)
 d.text(80,2480,'DDL and fictional rows are installed and constraint-tested. A teaching model, not a complete payment platform.',31,True)
 d.save('01-payment-gateway-erd','Complete payment gateway ERD')
def detail(index,t):
 rh=49;h=max(1200,440+len(t['fields'])*rh+260)
 d=Diagram(t['name']+' | column-by-column',t['title']+' — SQL on the left; proposed Java mapping on the right.',h=h)
 y=200;xs=[64,500,770,1040,1856];d.rect(64,y,1792,64+rh*len(t['fields']))
 for x in xs[1:-1]:d.line(x,y,x,y+64+rh*len(t['fields']))
 for x,txt in zip(xs,['Column','SQL type','Key / null','Proposed Java field']):d.text(x+18,y+20,txt,27,True)
 d.line(64,y+64,1856,y+64)
 for i,c in enumerate(t['fields']):
  null='required' if ('NOT NULL' in c['sql'] or 'PK' in c['role']) else 'NULL'
  for j,v in enumerate([c['name'],typ(c),c['role'] or null,c['java']]):d.text(xs[j]+18,y+80+i*rh,v,25,j==0)
 yy=y+103+len(t['fields'])*rh
 for line in t['notes']:
  for text in textwrap.wrap(line,width=115):d.text(64,yy,text,25);yy+=36
  yy+=17
 for line in [x for x in t['checks'] if x.startswith(('PRIMARY KEY','UNIQUE'))]:d.text(64,yy,line,25,True);yy+=40
 d.save(f'{index:02d}-{t["name"].replace("_","-")}',t['name'])
def first_relationship():
 d=Diagram('First lesson | one merchant, many payments','Follow the same merchant ID from one parent row to two child rows.',h=1080)
 d.rect(64,230,600,330);d.text(90,260,'merchants',38,True)
 for i,line in enumerate(['merchant_id: UUID ending 001','merchant_code: M1','display_name: North Fitness']):d.text(90,335+i*58,line,29)
 d.rect(1050,230,806,330);d.text(1080,260,'payments',38,True)
 for i,line in enumerate(['P42 | merchant_id: UUID ending 001','P43 | merchant_id: UUID ending 001','P42 / P43 are merchant_reference values.']):d.text(1080,335+i*58,line,28)
 d.line(664,390,1050,390,3);d.text(695,333,'1 owns 0..*',32,True)
 for y,line,size in [(660,'The foreign key lives in payments.merchant_id.',34),(727,'It must match an existing merchants.merchant_id.',31),(795,'Proposed Java: Payment has @ManyToOne Merchant merchant.',29),(853,'@JoinColumn(name = "merchant_id") selects the foreign-key column.',29),(920,'The database enforces the relationship before we write Java annotations.',28)]:d.text(64,y,line,size,y in (660,920))
 d.save('10-first-relationship','Start here: merchant to payments')
def concepts():
 d=Diagram('Mapping roadmap | one mechanism at a time','Database objects exist. Java classes and annotations are exercises you will write.',h=1250)
 rows=[('merchants','Table + primary key','@Entity / @Table / @Id / @Column'),('payments → merchants','Many payments, one merchant','@ManyToOne / @JoinColumn'),('merchant_profiles → merchants','At most one profile per merchant','@OneToOne / @MapsId'),('merchant_currencies','Link with its own enabled_at value','@EmbeddedId / @MapsId'),('payments → currencies','Shared reference data','@ManyToOne'),('amount_minor + currency_code','Money is a value on the payment','Later: @Embeddable / @Embedded'),('payments.version','Detect concurrent entity updates','@Version; raw SQL must cooperate'),('payments → attempts / refunds','One payment, many operations','Child owns FK; mappedBy names Java field'),('outbox_events.payload','JSON in one column','Choose explicit Hibernate JSON mapping')]
 for i,(a,b,c) in enumerate(rows):
  y=215+i*94;d.line(64,y-15,1856,y-15);d.text(64,y,a,28,True);d.text(700,y,b,27);d.text(700,y+37,c,26)
 d.save('11-annotation-roadmap','Annotation learning roadmap')
def mongo():
 d=Diagram('Later lesson | a MongoDB payment read view','Concept only. No collection or synchronization job is created by this setup.',h=1080)
 d.rect(64,220,1792,400)
 lines=['_id: "00000000-0000-0000-0000-000000000042"','merchant: { id: "...001", displayName: "North Fitness" }','money: { amountMinor: NumberLong(1000), currency: "EUR" }','status: "CAPTURED"','createdAt: ISODate("2026-11-20T10:00:00Z")']
 for i,line in enumerate(lines):d.text(96,258+i*65,line,30,i==0)
 for i,line in enumerate(['@Document maps a collection; @Id identifies a document.','An embedded merchant name is a snapshot; later name changes do not update it.','References do not create PostgreSQL-style foreign keys.','Keep unbounded attempts and events out of one growing payment document.','Choose projection updates later; a second write is not atomic.']):d.text(64,685+i*55,line,27,i==0)
 d.save('12-mongo-next','MongoDB mapping: future exercise')
if __name__=='__main__':
 write_schema();overview()
 for i,t in enumerate(TABLES,start=2):detail(i,t)
 first_relationship();concepts();mongo()
 (ROOT/'manifest.json').write_text(json.dumps(MANIFEST,indent=2)+'\n')
 print('Rendered',len(MANIFEST),'PNG/SVG diagrams')
