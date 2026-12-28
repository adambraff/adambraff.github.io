"""Write the downloadable CSVs and assemble index.html from page.html + data."""
import os,sys,json,csv; sys.path.insert(0,os.path.dirname(__file__)); import pandas as pd
from reference import *
OUT=os.environ.get('NFL_OUT','work'); HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.dirname(HERE); DD=SITE+'/data'; os.makedirs(DD,exist_ok=True)
P=json.load(open(OUT+'/page.json')); M=P['M']; D=pd.read_pickle(OUT+'/D.pkl')
def w(n,rows): pd.DataFrame(rows).to_csv(f'{DD}/{n}.csv',index=False,float_format='%.6g'); print(n,len(rows))
src=lambda y: 'forbes26' if y==2026 else 'forbes25' if y==2025 else 'forbes24' if y==2024 else 'fort'
T=D[['team','release','season','ev','revenue','oi','win_share','w','l','t','made','bye','post_wins','sb_app','sb_win','win3','win5','playoffs5','sb_titles','sb10','pop','metro_pop','income','stadium','stadium_age','national']].rename(columns=dict(release='forbes_edition',season='season_measured',ev='value_usd_m',revenue='revenue_usd_m',oi='operating_income_usd_m',made='made_playoffs',post_wins='postseason_wins',sb_app='super_bowl_appearance',sb_win='super_bowl_win',win3='win_share_3yr',win5='win_share_5yr',playoffs5='playoff_rate_5yr',sb_titles='super_bowls_to_date',sb10='super_bowls_last_10',pop='metro_population_per_club',metro_pop='metro_population',income='metro_income_per_capita_usd',stadium='home_stadium',national='national_revenue_proxy_usd_m',w='wins',l='losses',t='ties'))
T.insert(1,'team_name',T.team.map(lambda t:TEAMS[t][0])); T['value_source']=T.forbes_edition.map(src); T['edition_date']=T.forbes_edition.map(lambda y:RELEASE[y][0] if RELEASE[y][1] else RELEASE[y][0][:7]); w('team_years',T.to_dict('records'))
w('cohorts',[dict(start_edition=c['start'],years_held=c['h'],group=g,teams=' '.join(c[k]['teams']),mean_growth_pct=c[k]['growth'],median_growth_pct=c[k]['median'],mean_gain_usd_m=c[k]['dollars'],group_cagr_pct=c[k]['cagr']) for c in M['cohorts'] for k,g in(('low','8 cheapest'),('high','8 most expensive'))])
B=[]
for t,d in D.groupby('team'):
    d=d.set_index('release')
    for a in d.index:
        for b in d.index:
            if b<=a: continue
            x,y=d.loc[a],d.loc[b]
            if not(x.revenue==x.revenue and y.revenue==y.revenue): continue
            m0,m1=x.ev/x.revenue,y.ev/y.revenue; hn=x.national==x.national and y.national==y.national
            if (b-a) not in(1,3,5,10) and (a,b) not in((2015,2026),(1998,2026)): continue
            mm=(m0+m1)/2; r=dict(team=t,start_edition=a,end_edition=b,start_value_usd_m=x.ev,end_value_usd_m=y.ev,revenue_effect_usd_m=(y.revenue-x.revenue)*mm,shared_revenue_effect_usd_m=(y.national-x.national)*mm if hn else None,local_revenue_effect_usd_m=(y.local-x.local)*mm if hn else None,multiple_effect_usd_m=(m1-m0)*(x.revenue+y.revenue)/2)
            assert abs(r['revenue_effect_usd_m']+r['multiple_effect_usd_m']-(y.ev-x.ev))<1e-6
            if hn: assert abs(r['shared_revenue_effect_usd_m']+r['local_revenue_effect_usd_m']-r['revenue_effect_usd_m'])<1e-6
            B.append(r)
w('value_bridges',B)
w('stadium_events',[dict(event=e['id'],name=e['name'],teams=' '.join(e['teams']),type=e['type'],commitment_date=e['commit'],commitment=e['commit_text'],first_regular_season_game=e['open'],anchor=a,edition_offset=k,league_relative_index=v,public_usd_m_low=(e['public'] or [None])[0],public_usd_m_high=(e['public'] or [None,None])[1],note=e['note'],source=e['url']) for e in M['stadiums'] for a in('commit','open') for k,v in (e.get(a+'_path') or {'':None}).items()])
w('transactions',[dict(id=s['id'],team=s['team'],first_public_month=s['month'],deal=s['label'],price_or_implied_value_usd_m=s['price'],prior_edition=s['edition'],prior_value_usd_m=s['prior'],months_elapsed=s['months'],premium_pct=s['premium'],premium_after_league_growth_pct=s['adj'],stake=s['stake'],stage=s['stage'],in_accuracy_summary=s['ok'],note=s['note'],sources=' '.join(s['src'])) for s in M['sales']])
R=[]
for k in('wins','success','surprise'):
    for r in M[k]: R.append(dict(model=k,term=r['label'],unit='percent of value'+(' per 10 points of win share' if k=='wins' else ''),estimate=r['est'],ci_low=r['lo'],ci_high=r['hi'],n=r['n'],franchises=r['teams'],first_edition=r['first'],last_edition=r['last'],notes='year effects, standard errors clustered by franchise'))
for r in M['halflife']['s']: R.append(dict(model='championship half-life',term=r['k'],unit='held-out mean absolute error, percent',estimate=r['mae_t'],ci_low=None,ci_high=None,n=r['n_t'],franchises=32,first_edition=2021,last_edition=2026,notes='final test years; validation error %.3f'%r['mae_v']))
for r in M['forecast']: R.append(dict(model='one-year forecast',term=r['model'],unit='mean absolute error, percent',estimate=r['mape'],ci_low=None,ci_high=None,n=r['n'],franchises=32,first_edition=2006,last_edition=2026,notes='trained on earlier editions only'))
for k,r in M['local_models'].items(): R.append(dict(model='local revenue',term=k,unit='held-out mean absolute error, percent',estimate=r['mape'],ci_low=None,ci_high=None,n=32,franchises=32,first_edition=2023,last_edition=2026,notes='held out by market'))
w('model_results',R)
w('lag_grid',[dict(measure=g['label'],seasons_averaged=g['n'],extra_seasons_of_delay=g['lag'],correlation_with_relative_value=g['r'],correlation_with_next_growth=g['rg'],held_out_r2=g['oos'],n=M['grid_meta']['n']) for g in M['grid']])
w('sources',[dict(key=k,publisher=v[0],title=v[1],url=v[2],published=v[3],accessed='2026-12-28') for k,v in SOURCES.items()])
dic={'forbes_edition':'Year Forbes published the list','season_measured':'NFL season completed before that edition; records, revenue and market data are for this season','value_usd_m':'Forbes estimate of enterprise value (equity plus net debt), nominal $M','revenue_usd_m':'Forbes estimate of revenue net of stadium debt service, nominal $M; Forbes did not print revenue in the 2024 article','operating_income_usd_m':'Forbes estimate, roughly EBITDA, nominal $M','win_share':'(wins + half of ties) / games, regular season','bye':'1 if the club skipped the wild-card round','postseason_wins':'Games won in the postseason, byes not counted','super_bowls_to_date':'Super Bowls won through the season measured','super_bowls_last_10':'Super Bowls won in the last 10 seasons including the season measured','metro_population_per_club':'Metro population divided by the NFL clubs sharing it; Green Bay includes Milwaukee, the Bay Area combines San Francisco-Oakland and San Jose','metro_income_per_capita_usd':'BEA personal income per person, nominal $','stadium_age':'Seasons since the home building opened or was rebuilt','national_revenue_proxy_usd_m':'National revenue per club as reported by the Packers, from the 2014 season on','edition_date':'Exact date where a source prints it, otherwise the month','playoff_rate_5yr':'Share of the last five seasons with a playoff berth; blank unless all five are available'}
w('data_dictionary',[dict(file='team_years',column=c,definition=dic.get(c,'')) for c in T.columns]+[dict(file='value_bridges',column=c,definition='Midpoint decomposition; effects sum exactly to the change in value') for c in('revenue_effect_usd_m','shared_revenue_effect_usd_m','local_revenue_effect_usd_m','multiple_effect_usd_m')])
html=open(HERE+'/page.html',encoding='utf-8').read(); assert html.count('/*DATA*/null')==1
import base64
assert html.count('/*LOGOS*/null')==1
html=html.replace('/*LOGOS*/null',json.dumps({t:'data:image/png;base64,'+base64.b64encode(open(f'{HERE}/logos/{t}.png','rb').read()).decode() for t in sorted(TEAMS)}))
open(SITE+'/index.html','w',encoding='utf-8').write(html.replace('/*DATA*/null',open(OUT+'/page.json',encoding='utf-8').read().replace('</','<\\/')))
print('index.html',os.path.getsize(SITE+'/index.html'))
