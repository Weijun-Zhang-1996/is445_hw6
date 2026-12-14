# Exploring Bigfoot Sighting Reports

This Streamlit app explores reported sighting months and the mix of BFRO report classifications by
U.S. state. Both charts respond to year and classification filters. The state chart also supports
four choices for the number of states shown.

## Run locally

From the directory that contains `app.py`, use Python 3.12:

```sh
python -m pip install -r requirements.txt
streamlit run app.py
```

The app reads the public [IS445 BFRO dataset](https://github.com/UIUC-iSchool-DataViz/is445_data/blob/main/bfro_reports_fall2022.csv).
The first load requires network access. The charts use Altair, Vega-Lite, and the MAIDR 5.0.0
Vega-Lite adapter. Chart scripts load from jsDelivr. No account credentials or API keys are used.

## Keyboard access

Tab into a chart and use the arrow keys to explore. Press T for text, S for sound, B for braille,
or Ctrl+/ for MAIDR help. Both charts offer semantic count tables. See the
[MAIDR keyboard reference](https://maidr.ai/docs/CONTROLS.html) and the
[BFRO report classification definitions](https://www.bfro.net/gdb/classify.asp).
