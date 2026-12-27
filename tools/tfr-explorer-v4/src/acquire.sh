#!/bin/bash
# Downloads every input. About 9 GB, mostly birth records. Files already present are kept.
cd "$(dirname "$0")"; D=${DATA:-$(cd .. && pwd)/work}; mkdir -p $D/raw $D/wpp $D/wb; g(){ [ -s "$2" ] || curl -sSL --http1.1 --retry 3 -o "$2" "$1"; }
W="https://population.un.org/wpp/assets/Excel%20Files"; for f in Demographic_Indicators_Medium Fertility_by_Age5 PopulationByAge5GroupSex_Medium Life_Table_Abridged_Medium_2024-2100; do g "$W/1_Indicator%20(Standard)/CSV_FILES/WPP2024_$f.csv.gz" $D/wpp/WPP2024_$f.csv.gz; done
for y in 2000 2002 2004; do g "$W/5_Archive/WPP$y-CSV-data.zip" $D/wpp/$y.zip; done
mkdir -p $D/vint; for y in 2008 2012 2015 2017 2019; do g https://codeload.github.com/cran/wpp$y/tar.gz/HEAD $D/vint/$y.tgz; mkdir -p $D/vint/x$y; tar xzf $D/vint/$y.tgz -C $D/vint/x$y --strip-components=1; done
b=https://api.worldbank.org/v2/country; g "$b?format=json&per_page=400" $D/wb/meta.json; w(){ g "$b/all/indicator/$1?format=json&date=1960:2025&per_page=20000" "$2"; }
w NY.GDP.PCAP.PP.KD $D/wb/NY.GDP.PCAP.PP.KD.json; w SP.URB.TOTL.IN.ZS $D/wb/SP.URB.TOTL.IN.ZS.json; w SH.DYN.MORT $D/raw/wb_mort.json; for i in SL.UEM.TOTL.ZS SE.TER.ENRR.FE IT.NET.USER.ZS; do w $i $D/raw/wb_$i.json; done
g https://worlduncertaintyindex.com/wp-content/uploads/2026/10/WUI_Data.xlsx $D/raw/wui.xlsx; g https://www.policyuncertainty.com/media/All_Country_Data.xlsx $D/raw/epu_country.xlsx; g https://www.policyuncertainty.com/media/US_Policy_Uncertainty_Data.xlsx $D/raw/epu_us.xlsx; g https://www.newyorkfed.org/medialibrary/interactives/sce/sce/downloads/data/frbny-sce-data.xlsx $D/raw/sce.xlsx
g "https://sdmx.oecd.org/public/rest/data/OECD.ECO.MPD,DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES,1.0/.A.HPI_YDH.?format=csvfile" $D/raw/hpi.csv; g "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_nind?format=JSON&indic_de=FAGEMAR1" $D/raw/demo_nind.json; g https://ourworldindata.org/grapher/how-important-religion-is-in-your-life.csv $D/raw/relimp.csv
for s in BAA10YM GS10 T10Y3MM UNRATE USREC CPIAUCSL PAYEMS; do g "https://fred.stlouisfed.org/graph/fredgraph.csv?id=$s" $D/raw/fred_$s.csv; done
g https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip $D/raw/gss.zip; [ -d $D/raw/gss ] || unzip -oq $D/raw/gss.zip -d $D/raw/gss
./natality.sh
