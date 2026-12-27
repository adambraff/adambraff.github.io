"""Input and output folders. Set DATA to keep downloads and results somewhere else."""
import os
HERE=os.path.dirname(os.path.abspath(__file__));TOOL=os.path.dirname(HERE);REPO=os.path.dirname(os.path.dirname(TOOL))
DATA=os.environ.get('DATA',os.path.join(TOOL,'work'));RAW=DATA+'/raw/';OUT=DATA+'/out/';WPP=DATA+'/wpp/';WB=DATA+'/wb/';PUBLIC=TOOL+'/data/';LEGACY=REPO+'/tools/fertility-explorer/gss_children_demographics.csv'
for d in(RAW,OUT+'nat',WPP,WB,PUBLIC):os.makedirs(d,exist_ok=True)
