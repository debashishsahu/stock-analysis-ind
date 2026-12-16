import openpyxl,json
# data_only=True would read every formula's cached result as None: openpyxl strips cached
# values whenever it resaves a workbook (as happened when col I was updated with true-competitor
# medians), so every formula in the file reads back empty this way, not just the ones touched.
# Read with formulas intact instead and recompute the few formulas this script needs directly
# from their literal inputs (all one or two steps deep, confirmed against the sheet's own
# formula text), rather than relying on any cached value.
w=openpyxl.load_workbook('Stock Analysis Consolidated.xlsx',data_only=False)
s=w['Revalued Dec-2026']
vg=w['Valuation - Green Picks']
info=[l.split('|') for l in open('info.txt',encoding='utf-8').read().strip().split('\n')];assert len(info)==64
warn={'Great Eastern':'Shipping profits are cyclical, so both estimates are shakier than usual.','Hindustan Petroleum':'A large one-quarter loss distorts the past year. Ignore this estimate.','Welspun':'Last quarter looked unusually good. It may not repeat.','JK Tyre':'Profit was weak in the last two quarters.','ACC':'Profit fell sharply, so past-year figures look better than today.','Vikram':'Profit fell sharply, so past-year figures look better than today.','South Indian':None,'JK Lakshmi':'Last quarter was weak.','Orient':'Last quarter was weak.','DCB':None,'Ashok':'No current industry comparison was available, so an older one is used.','JSW Dulux':'A one-time sale and a share split make past figures hard to compare.','Paradeep':'Profit swings a lot from quarter to quarter.'}
peercaution={'BLS International':'No close listed peer does visa/passport outsourcing; these are the nearest government- and travel-services comparisons, so this estimate is less reliable.','HUDCO':'Only 4 other government-owned infrastructure lenders are close comparisons.','Senco':'Only 4 listed jewellery-retail peers are close comparisons; Kalyan Jewellers is far larger and carries a much richer multiple.','National Aluminium':'Only 3 listed Indian aluminium/diversified-metal peers are close comparisons.'}
# 12 stocks first flagged cheap on 16-Dec-2026, re-valued the same afternoon against true
# listed competitors (3-7 each) instead of the wide industry-median P/E. oldpe = the
# superseded industry-median multiple, for the "instead of" contrast in the card.
truepeers={
 'IIFL Finance':dict(oldpe=23.3,names=['Muthoot Finance','Manappuram Finance','Shriram Finance','Cholamandalam Investment & Finance','L&T Finance','M&M Financial Services']),
 'Aptus Value Housing Finance':dict(oldpe=12.9,names=['AAVAS Financiers','Home First Finance','India Shelter Finance','Can Fin Homes','Aadhar Housing Finance','Repco Home Finance']),
 'Chambal Fertilisers':dict(oldpe=12.4,names=['Coromandel International','GSFC','GNFC','RCF','National Fertilizers','Deepak Fertilisers']),
 'Redington':dict(oldpe=32.5,names=['Rashi Peripherals','Creative Newtech','GNG Electronics','HP Telecom India','DC Infotech and Communication']),
 'BLS International Services':dict(oldpe=25.4,names=['BLS E-Services','Updater Services','Zaggle Prepaid Ocean Services','TBO Tek']),
 'LIC Housing Finance':dict(oldpe=12.9,names=['PNB Housing Finance','Can Fin Homes','Aadhar Housing Finance','AAVAS Financiers','Repco Home Finance']),
 'HUDCO':dict(oldpe=15.5,names=['Power Finance Corporation','REC','IRFC','IREDA']),
 'Lupin':dict(oldpe=32.7,names=['Sun Pharma','Cipla',"Dr Reddy's Laboratories",'Aurobindo Pharma','Zydus Lifesciences','Alkem Laboratories','Torrent Pharmaceuticals']),
 'Senco Gold':dict(oldpe=17.5,names=['Kalyan Jewellers','Thangamayil Jewellery','PC Jeweller','Renaissance Global']),
 'Orient Cement':dict(oldpe=29.65,names=['JK Lakshmi Cement','Mangalam Cement','India Cements','Birla Corporation','Prism Johnson','Star Cement']),
 'NMDC':dict(oldpe=17.8,names=['MOIL','Vedanta','Godawari Power and Ispat','GMDC','Coal India']),
 'National Aluminium Company (NALCO)':dict(oldpe=13.35,names=['Hindalco Industries','Vedanta','Hindustan Zinc']),
}
look={'Senco':'Sales grew 34% last quarter, but the profit margin fell and debt is high. Founders bought a few shares while staff sold more.','Aptus':'Profit grew 18%, yet the share price is at a one-year low. The filings we checked do not explain why.','Chambal':'A new chemicals plant has started. The government owes it about ₹4,157 crore in subsidies, and gas costs have risen.','LIC Housing':'Profit grew 12%, helped by getting back money set aside for bad loans. Sales were flat.','Can Fin':'Profit and lending both grew about 10%, unpaid loans are low and credit ratings are top grade. Lending margin slipped a little.'}
f=openpyxl.load_workbook('Stock Analysis Consolidated.xlsx')['All Stocks']
order=[int(r[12].rsplit('!L',1)[1]) for r in f.iter_rows(min_row=2,values_only=True) if str(r[12]).startswith('=')]
assert sorted(order)==list(range(5,69))
info=dict(zip(order,info))
D=[]
for i,n in enumerate(range(5,69)):
    v=lambda c:s.cell(n,c).value
    name=v(1).replace(' Ltd','')
    vn=n+1  # matching row on 'Valuation - Green Picks', one below each Revalued row
    method,cmp,eps,bv,roe=v(2),v(3),v(4),v(5),v(6)
    ce=vg.cell(vn,5).value+vg.cell(vn,6).value*vg.cell(vn,7).value  # cost of equity = risk-free + beta x ERP
    g=vg.cell(vn,9).value  # terminal growth
    dcf=(roe-g)/(ce-g)*bv if method=='P/B' else (1-g/roe)*(1+g)/(ce-g)*eps
    peerpe=v(9)
    if isinstance(peerpe,str) and peerpe.startswith('='):
        peerpe=vg.cell(vn,13).value  # Ashok Leyland: no current industry P/E, so the sheet points at its older one
    rel=peerpe*eps
    fair=(dcf+rel)/2
    up=fair/cmp-1
    tp=truepeers.get(name)
    peers=(f"Checked against its true competitors ({', '.join(tp['names'])}) instead of the "
           f"wider industry: median P/E {peerpe:.1f}x, versus {tp['oldpe']:.1f}x for the whole industry.") if tp else ''
    D.append(dict(n=name,w=info[n][0],r=info[n][1],p=round(v(3),2),d=round(dcf),c=round(rel),f=round(fair),u=round(up*100),y=round(v(16)*100),
      warn=next((t for k,t in warn.items() if name.startswith(k) and t),''),look=next((t for k,t in look.items() if name.startswith(k)),''),
      peers=peers,caution=next((t for k,t in peercaution.items() if name.startswith(k)),'')))
t=open('page.html',encoding='utf-8').read().replace('__DATA__',json.dumps(D,ensure_ascii=False,separators=(',',':')))
open('index.html','w',encoding='utf-8').write(t)
import collections
print(collections.Counter('cheap' if x['u']>15 else 'exp' if x['u']<-15 else 'fair' for x in D))
both=[x['n'] for x in D if x['u']>15 and x['d']>x['p'] and x['c']>x['p']];print(len(both),both)
for x in D: print(x['n'],'=',x['w'],'|',x['r'])
