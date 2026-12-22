# SNCF rail performance dashboard (MDAT 2108)
Run from this folder (Python 3.10+):

    pip install -r requirements.txt
    streamlit run app.py

Data: SNCF TGV monthly route records, 2015 to November 2018, via TidyTuesday:
https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2019/2019-02-26/full_trains.csv

app.py (dashboard), prep.py (cleaning and calculations), story.py (findings and limitations).
