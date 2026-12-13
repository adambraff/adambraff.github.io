# Gen X Mesofacts

A prediction game about the big, slow American trends of a Gen X lifetime. Each round shows a chart up to a cutoff year (1985, 1990, 1995, 2000 or 2005). You draw where you think the line went, then see the actual data and a score out of 100. Ten rounds produce a report card you can share as an image, and a challenge link gives a friend the same ten charts without the answers.

All 69 charts, from teen births and crime to newspapers and carbon emissions, can also be browsed with search and filters.

- Client-side only. `index.html` holds the data and the chart archive; `game.js` and `game.css` run the game.
- Chart.js 4.4.1 and the Archivo fonts are self-hosted (`chart.js`, `fonts.css`, `font0.ttf`–`font3.ttf`, with font licenses).
- Scoring averages the absolute gap between your line and the actual series, then subtracts two points for each 1% of chart height missed. Each round is also compared with the trend of the six years before the cutoff, extended by least squares.
- Progress is saved in the browser's local storage.
- Data compiled from CDC NCHS, FBI UCR, NHTSA, BLS/FRED, EIA, OMB, NCES, Census, Gallup, College Board, USPS, USDA ERS, MIT Election Lab and others. Each chart cites its source and notes gaps and definition breaks.

Live: https://adambraff.github.io/tools/gen-x-mesofacts/
