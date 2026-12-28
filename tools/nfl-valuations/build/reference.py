"""Hand-entered reference tables. Every row carries a source key defined in SOURCES."""
SOURCES={
'forbes26':('Forbes','The NFL’s Most Valuable Teams 2026','https://www.forbes.com/sites/justinteitelbaum/2026/09/09/the-nfls-most-valuable-teams-2026','2026-09-09'),
'forbes25':('Forbes','The NFL’s Most Valuable Teams 2025','https://www.forbes.com/sites/justinteitelbaum/2025/08/28/the-nfls-most-valuable-teams-2025/','2025-08-28'),
'forbes24':('Forbes','The NFL’s Most Valuable Teams 2024','https://www.forbes.com/sites/justinteitelbaum/2024/08/29/the-nfls-most-valuable-teams-2024/','2024-08-29'),
'forbes02':('Forbes','Inside the Huddle (2002 table)','https://www.forbes.com/forbes/2002/0902/070tab.html','2002-09-02'),
'forbes99':('Forbes','What’s your team worth? (1999)','https://www.forbes.com/forbes/1999/0920/6407170s3.html','1999-09-20'),
'fort':('Rodney Fort','Sports Business Data: Forbes lists for 1998–2023, sale prices, win shares','https://sites.google.com/site/rodswebpages/codes','various'),
'wiki_values':('Wikipedia','Forbes list of the most valuable NFL teams (cross-check, 2013–24 editions)','https://en.wikipedia.org/wiki/Forbes_list_of_the_most_valuable_NFL_teams','2026'),
'washtimes08':('Washington Times','Forbes and football (cross-check, 2008 edition)','https://m.washingtontimes.com/blog/sportsbiz/2008/sep/11/forbes-and-football/','2008-09-11'),
'cbs19':('CBS News','The most valuable NFL teams in 2019, ranked (Seattle 2019)','https://www.cbsnews.com/pictures/nfl-teams-list-most-valuable-ranked','2019'),
'wapo98':('Washington Post','Cowboys franchise is called most valuable (cross-check, 1998 edition)','https://www.washingtonpost.com/archive/sports/1998/11/30/cowboys-franchise-is-called-most-valuable/ad4702a9-ab0f-45ec-a093-7c49aa9ec7e5/','1998-11-30'),
'nflverse':('nflverse','Game results 1999–2025 and preseason win totals 2003–20','https://github.com/nflverse/nfldata','2026'),
'wiki_sb':('Wikipedia','List of Super Bowl champions','https://en.wikipedia.org/wiki/List_of_Super_Bowl_champions','2026'),
'wiki_nfl':('Wikipedia','List of NFL champions (1920–1969)','https://en.wikipedia.org/wiki/List_of_NFL_champions_(1920%E2%80%931969)','2026'),
'cpi':('U.S. Bureau of Labor Statistics via FRED','CPI-U, not seasonally adjusted (CPIAUCNS)','https://fred.stlouisfed.org/series/CPIAUCNS','2026-12'),
'bea':('U.S. Bureau of Economic Analysis','CAINC1 county population and personal income, 1969–2025','https://apps.bea.gov/regional/downloadzip.htm','2026-11-12'),
'census_cbsa':('U.S. Census Bureau','Metro area estimates, vintage 2025 (county-to-metro map)','https://www.census.gov/programs-surveys/popest.html','2026'),
'acs':('U.S. Census Bureau','American Community Survey 2025 1-year, table B19001','https://www.census.gov/programs-surveys/acs','2026'),
'cbp':('U.S. Census Bureau','County Business Patterns 2023, metro file','https://www.census.gov/programs-surveys/cbp.html','2025'),
'gb26':('Green Bay Packers','Packers’ finances remain strong amidst changing NFL landscape','https://www.packers.com/news/packers-finances-remain-strong-amidst-changing-nfl-landscape-2026','2026-07-24'),
'gb25':('CBS Sports','National revenue per team in 2024, from the Packers’ report','https://www.cbssports.com/nfl/news/heres-how-much-each-nfl-team-made-in-national-revenue-in-2024-as-revealed-by-packers-financial-report','2025-07'),
'gb23':('Sports Illustrated','Packers’ huge profit fed by $12 billion in national revenue','https://www.si.com/nfl/packers/onsi/news/packers-huge-profit-fed-by-12-billion-in-national-revenue','2023-07'),
'gb22':('Green Bay Packers','Financially, Packers have put pandemic behind them','https://www.packers.com/news/financially-packers-have-put-pandemic-behind-them-2022','2022-07'),
'gb20':('Sportico','NFL hits record $9.5 billion in shared revenue','https://www.sportico.com/leagues/football/2020/nfl-shared-revenue-2019-billion-packers-1234609285/','2020-07'),
'gb19':('247Sports','Packers’ profit tumbles as expenses soar','https://247sports.com/nfl/green-bay-packers/Article/Packers-profit-tumbles-expenses-soar-133620151/','2019-07'),
'gb16':('ESPN','Packers raked in $222.6M in national revenue in fiscal 2015','http://www.espn.com/nfl/story/_/id/16486925','2016-07'),
'gb17':('Green Bay Packers','2017 annual report (via Rodney Fort)','https://sites.google.com/site/rodswebpages/codes','2017'),
'logos':('NFL','Club logos, from NFL.com (Bears primary mark from ESPN)','https://www.nfl.com/teams/','2026'),
'cbs26':('CBS Sports','NFL team valuations for 2026','https://www.cbssports.com/nfl/news/nfl-team-valuations-for-2026-cowboys/','2026-08'),
}
def w(slug): return 'https://en.wikipedia.org/wiki/'+slug
# release: (ISO date used for ordering, exact?) - "exact" means the date is printed in a source we read; otherwise the month is right and the day is a placeholder.
RELEASE={1998:('1998-11-29',1),1999:('1999-09-20',1),2000:('2000-09-15',0),2001:('2001-09-15',0),2002:('2002-09-02',1),2003:('2003-09-05',0),2004:('2004-09-04',1),2005:('2005-09-04',0),2006:('2006-09-02',0),2007:('2007-09-15',0),2008:('2008-09-11',1),2009:('2009-09-03',1),2010:('2010-08-31',0),2011:('2011-09-07',0),2012:('2012-09-05',1),2013:('2013-08-15',0),2014:('2014-08-20',1),2015:('2015-09-14',0),2016:('2016-09-14',1),2017:('2017-09-18',0),2018:('2018-09-20',1),2019:('2019-09-04',1),2020:('2020-09-08',0),2021:('2021-08-05',1),2022:('2022-08-22',1),2023:('2023-08-30',0),2024:('2024-08-29',1),2025:('2025-08-28',1),2026:('2026-09-09',1)}
# National revenue per club, $M, by season, on the accounting basis the Packers adopted in fiscal 2016.
NATIONAL={2014:(209.1,'gb16'),2015:(222.6,'gb16'),2016:(244.0,'gb17'),2017:(255.9,'gb19'),2018:(274.3,'gb19'),2019:(296.0,'gb20'),2020:(309.2,'gb22'),2021:(347.3,'gb22'),2022:(374.4,'gb23'),2023:(402.3,'gb25'),2024:(432.6,'gb25'),2025:(453.2,'gb26')}
TEAMS={'ARI':('Arizona Cardinals','NFC','West'),'ATL':('Atlanta Falcons','NFC','South'),'BAL':('Baltimore Ravens','AFC','North'),'BUF':('Buffalo Bills','AFC','East'),'CAR':('Carolina Panthers','NFC','South'),'CHI':('Chicago Bears','NFC','North'),'CIN':('Cincinnati Bengals','AFC','North'),'CLE':('Cleveland Browns','AFC','North'),'DAL':('Dallas Cowboys','NFC','East'),'DEN':('Denver Broncos','AFC','West'),'DET':('Detroit Lions','NFC','North'),'GB':('Green Bay Packers','NFC','North'),'HOU':('Houston Texans','AFC','South'),'IND':('Indianapolis Colts','AFC','South'),'JAX':('Jacksonville Jaguars','AFC','South'),'KC':('Kansas City Chiefs','AFC','West'),'LAC':('Los Angeles Chargers','AFC','West'),'LAR':('Los Angeles Rams','NFC','West'),'LV':('Las Vegas Raiders','AFC','West'),'MIA':('Miami Dolphins','AFC','East'),'MIN':('Minnesota Vikings','NFC','North'),'NE':('New England Patriots','AFC','East'),'NO':('New Orleans Saints','NFC','South'),'NYG':('New York Giants','NFC','East'),'NYJ':('New York Jets','AFC','East'),'PHI':('Philadelphia Eagles','NFC','East'),'PIT':('Pittsburgh Steelers','AFC','North'),'SEA':('Seattle Seahawks','NFC','West'),'SF':('San Francisco 49ers','NFC','West'),'TB':('Tampa Bay Buccaneers','NFC','South'),'TEN':('Tennessee Titans','AFC','South'),'WAS':('Washington Commanders','NFC','East')}
# (first season in the building, last season or None, name, year built or fully rebuilt)
STADIUMS={'ARI':[(1988,2005,'Sun Devil Stadium',1958),(2006,None,'State Farm Stadium',2006)],'ATL':[(1992,2016,'Georgia Dome',1992),(2017,None,'Mercedes-Benz Stadium',2017)],'BAL':[(1996,1997,'Memorial Stadium',1950),(1998,None,'M&T Bank Stadium',1998)],'BUF':[(1973,2025,'Highmark Stadium (1973)',1973),(2026,None,'Highmark Stadium (2026)',2026)],'CAR':[(1995,1995,'Clemson Memorial Stadium',1942),(1996,None,'Bank of America Stadium',1996)],'CHI':[(1971,2001,'Soldier Field',1924),(2002,2002,'Memorial Stadium, Champaign',1923),(2003,None,'Soldier Field (rebuilt)',2003)],'CIN':[(1970,1999,'Riverfront Stadium',1970),(2000,None,'Paycor Stadium',2000)],'CLE':[(1999,None,'Huntington Bank Field',1999)],'DAL':[(1971,2008,'Texas Stadium',1971),(2009,None,'AT&T Stadium',2009)],'DEN':[(1960,2000,'Mile High Stadium',1948),(2001,None,'Empower Field at Mile High',2001)],'DET':[(1975,2001,'Pontiac Silverdome',1975),(2002,None,'Ford Field',2002)],'GB':[(1957,None,'Lambeau Field',1957)],'HOU':[(2002,None,'NRG Stadium',2002)],'IND':[(1984,2007,'RCA Dome',1984),(2008,None,'Lucas Oil Stadium',2008)],'JAX':[(1995,None,'EverBank Stadium',1995)],'KC':[(1972,None,'Arrowhead Stadium',1972)],'LAC':[(1967,2016,'Qualcomm Stadium, San Diego',1967),(2017,2019,'Dignity Health Sports Park, Carson',2003),(2020,None,'SoFi Stadium',2020)],'LAR':[(1995,2015,'Edward Jones Dome, St. Louis',1995),(2016,2019,'Los Angeles Memorial Coliseum',1923),(2020,None,'SoFi Stadium',2020)],'LV':[(1995,2019,'Oakland Coliseum',1966),(2020,None,'Allegiant Stadium',2020)],'MIA':[(1987,None,'Hard Rock Stadium',1987)],'MIN':[(1982,2013,'Metrodome',1982),(2014,2015,'TCF Bank Stadium',2009),(2016,None,'U.S. Bank Stadium',2016)],'NE':[(1971,2001,'Foxboro Stadium',1971),(2002,None,'Gillette Stadium',2002)],'NO':[(1975,None,'Caesars Superdome',1975)],'NYG':[(1976,2009,'Giants Stadium',1976),(2010,None,'MetLife Stadium',2010)],'NYJ':[(1984,2009,'Giants Stadium',1976),(2010,None,'MetLife Stadium',2010)],'PHI':[(1971,2002,'Veterans Stadium',1971),(2003,None,'Lincoln Financial Field',2003)],'PIT':[(1970,2000,'Three Rivers Stadium',1970),(2001,None,'Acrisure Stadium',2001)],'SEA':[(1976,1999,'Kingdome',1976),(2000,2001,'Husky Stadium',1920),(2002,None,'Lumen Field',2002)],'SF':[(1971,2013,'Candlestick Park',1960),(2014,None,'Levi’s Stadium',2014)],'TB':[(1976,1997,'Tampa Stadium',1967),(1998,None,'Raymond James Stadium',1998)],'TEN':[(1997,1997,'Liberty Bowl, Memphis',1965),(1998,1998,'Vanderbilt Stadium',1922),(1999,None,'Nissan Stadium',1999)],'WAS':[(1997,None,'Northwest Stadium',1997)]}
METRO={'ARI':['38060'],'ATL':['12060'],'BAL':['12580'],'BUF':['15380'],'CAR':['16740'],'CHI':['16980'],'CIN':['17140'],'CLE':['17410'],'DAL':['19100'],'DEN':['19740'],'DET':['19820'],'GB':['24580','33340'],'HOU':['26420'],'IND':['26900'],'JAX':['27260'],'KC':['28140'],'MIA':['33100'],'MIN':['33460'],'NE':['14460'],'NO':['35380'],'NYG':['35620'],'NYJ':['35620'],'PHI':['37980'],'PIT':['38300'],'SEA':['42660'],'SF':['41860','41940'],'TB':['45300'],'TEN':['34980'],'WAS':['47900']}
def metro(t,season):
    if t=='LAR': return ['41180'] if season<2016 else ['31080']
    if t=='LAC': return ['41740'] if season<2017 else ['31080']
    if t=='LV': return ['41860','41940'] if season<2020 else ['29820']
    return METRO[t]
# NFL title games before the Super Bowl era plus AFL titles, 1920-65 seasons, franchises still active.
PRE_SB={'CHI':[1921,1932,1933,1940,1941,1943,1946,1963],'ARI':[1925,1947],'NYG':[1927,1934,1938,1956],'GB':[1929,1930,1931,1936,1939,1944,1961,1962,1965],'DET':[1935,1952,1953,1957],'WAS':[1937,1942],'LAR':[1945,1951],'PHI':[1948,1949,1960],'CLE':[1950,1954,1955,1964],'IND':[1958,1959],'TEN':[1960,1961],'KC':[1962],'LAC':[1963],'BUF':[1964,1965]}
# event: id, teams, label, commitment date, commitment text, first regular-season use, type, public $M nominal (low, high), note, url
STADIUM_EVENTS=[
('DAL','AT&T Stadium',['DAL'],'2004-11-02','Arlington voters approve a tax increase for the city’s share','2009-09-20','new stadium',(325,325),'City of Arlington contribution',w('AT%26T_Stadium')),
('NY','MetLife Stadium',['NYG','NYJ'],None,'','2010-09-12','new shared stadium',None,'Built by the two clubs; no construction subsidy recorded here',w('MetLife_Stadium')),
('SF','Levi’s Stadium',['SF'],'2012-02-02','NFL owners approve a $200M loan','2014-09-14','new stadium',None,'The city stadium authority borrowed for construction; no net public grant recorded here',w('Levi%27s_Stadium')),
('MIN','U.S. Bank Stadium',['MIN'],'2012-05-14','Governor signs the stadium bill','2016-09-18','new stadium',(498,498),'$348M state, $150M Minneapolis',w('U.S._Bank_Stadium')),
('ATL','Mercedes-Benz Stadium',['ATL'],'2013-03-19','City council approves the deal','2017-09-17','new stadium',(200,700),'$200M hotel-tax bonds; reporting that counts later tax flows and parking puts the total above $700M',w('Mercedes-Benz_Stadium')),
('LAR','Move to Los Angeles',['LAR'],'2016-01-12','NFL owners approve the move from St. Louis','2016-09-18','relocation',None,'',w('SoFi_Stadium')),
('LAC','Move to Los Angeles',['LAC'],'2017-01-12','Club announces the move from San Diego','2017-09-17','relocation',None,'',w('Los_Angeles_Chargers')),
('LV','Move to Las Vegas',['LV'],'2017-03-27','NFL owners approve the move from Oakland','2020-09-21','relocation and new stadium',(750,750),'Hotel-tax bonds',w('Allegiant_Stadium')),
('LA','SoFi Stadium',['LAR','LAC'],None,'','2020-09-13','new shared stadium',None,'Privately built',w('SoFi_Stadium')),
('IND','Lucas Oil Stadium',['IND'],None,'','2008-09-07','new stadium',None,'State and city financed; the Colts put in $100M',w('Lucas_Oil_Stadium')),
('ARI','State Farm Stadium',['ARI'],None,'','2006-09-10','new stadium',(311.8,311.8),'$302.3M sports authority, $9.5M Glendale',w('State_Farm_Stadium')),
('PHI','Lincoln Financial Field',['PHI'],None,'','2003-09-08','new stadium',(188,188),'City and state contributions, approximate',w('Lincoln_Financial_Field')),
('BUF','New Highmark Stadium',['BUF'],'2022-03-28','State, county and club announce the deal','2026-09-17','new stadium',(850,850),'$600M state, $250M Erie County, before maintenance commitments',w('Highmark_Stadium')),
]
# first regular-season use for openings used only in the aligned chart
OTHER_OPENINGS={'DEN':2001,'PIT':2001,'DET':2002,'NE':2002,'SEA':2002,'CHI':2003}
# id, team, label, first public month, prior edition to use, price $M, stage reached, stake, comparable?, note, source key or url
SALES=[
('NYJ00','NYJ','2000-01','Jets to Woody Johnson',635,'closed','100%',1,'',['fort']),
('ATL01','ATL','2001-12','Falcons to Arthur Blank',545,'closed','100%',1,'',['fort',w('Atlanta_Falcons')]),
('MIN05','MIN','2005-05','Vikings to the Wilf group',600,'closed','100%',1,'',['fort',w('Zygi_Wilf')]),
('CLE12','CLE','2012-08','Browns to Jimmy Haslam',1050,'closed','100%, in two steps',1,'Fort lists $1.05B; other reports round to $1B',['fort',w('History_of_the_Cleveland_Browns')]),
('BUF14','BUF','2014-09','Bills to Terry and Kim Pegula',1400,'closed','100%',1,'',['fort',w('Buffalo_Bills')]),
('CAR18','CAR','2018-05','Panthers to David Tepper',2275,'closed','100%',1,'Price includes the stadium',['fort',w('Carolina_Panthers')]),
('DEN22','DEN','2022-06','Broncos to the Walton-Penner group',4650,'closed','100%',1,'',['forbes26',w('Denver_Broncos')]),
('WAS23','WAS','2023-05','Commanders to Josh Harris',6050,'closed','100%',1,'Price includes the stadium and land',['cbs26',w('Washington_Commanders')]),
('SEA26','SEA','2026-07','Seahawks to the Khosla group',9612,'closed','100%',1,'',['forbes26','cbs26',w('Seattle_Seahawks')]),
('WAS99','WAS','1999-05','Redskins to Daniel Snyder',800,'closed','100%',0,'Bundled with the stadium and its debt; Forbes put the team alone at $590M',['fort','forbes99']),
('JAX11','JAX','2011-11','Jaguars to Shahid Khan',710,'closed','100%',0,'Published prices conflict',['fort']),
('MIA24','MIA','2024-12','Dolphins, 13% to Ares and others',8100,'closed','minority',0,'Valuation implied by a minority stake',[w('Miami_Dolphins')]),
('BUF24','BUF','2024-12','Bills, 20.6% to Arctos and others',5600,'closed','minority',0,'Valuation implied by a minority stake',[w('Buffalo_Bills')]),
('SF25','SF','2025-05','49ers, 9.2% in two deals',8500,'closed','minority',0,'Valuation implied by a minority stake',[w('San_Francisco_49ers')]),
('NYG25','NYG','2025-09','Giants, 10% to the Koch family',10000,'agreed','minority',0,'“Over $10 billion”',[w('New_York_Giants')]),
]
