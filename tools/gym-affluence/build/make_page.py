"""Insert data.json into template.html and write ../index.html. Usage: python3 make_page.py data.json"""
import sys, pathlib
here = pathlib.Path(__file__).parent
t = (here / "template.html").read_text()
(here.parent / "index.html").write_text(t.replace("/*DATA*/", pathlib.Path(sys.argv[1]).read_text()))
