import pandas as pd
import plotly.express as px
import streamlit as st
from prep import load, summarise, CAUSES
from story import FINDINGS, LIMITS

st.set_page_config(page_title="SNCF rail performance", page_icon="🚄", layout="wide")
st.markdown("""<style>h1,h2,h3{font-family:Georgia,serif}
[data-testid="stMetric"]{border-top:3px solid #F2A93B;background:#143349;padding:12px 16px}</style>""",
            unsafe_allow_html=True)
data = st.cache_data(load)()
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

def show(fig, where=st, height=370):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      template="plotly_dark", height=height, margin=dict(t=50, b=10, l=10, r=10))
    where.plotly_chart(fig, use_container_width=True, theme=None)

with st.sidebar:
    st.header("Filters")
    years = st.slider("Years", 2015, 2018, (2015, 2018))
    service = st.multiselect("Service", sorted(data.service.unique()), placeholder="All services")
    dep = st.multiselect("Departure station", sorted(data.departure_station.unique()), placeholder="All stations")
    arr = st.multiselect("Arrival station", sorted(data.arrival_station.unique()), placeholder="All stations")
    target = st.slider("On-time target (%)", 70, 95, 85) / 100
    min_trips = st.number_input("Minimum trips to rank a route", 0, 10000, 2000, 500)

df = data[data.year.between(*years)]
for col, chosen in [("service", service), ("departure_station", dep), ("arrival_station", arr)]:
    if chosen:
        df = df[df[col].isin(chosen)]
st.title("SNCF rail performance, 2015 to 2018")
st.caption("For operations managers: where and when are trains late or cancelled? Data ends November 2018.")
st.markdown("**Student Name:** Moses Kitiku Kioko  \n**Reg Number:** C004/600380/2025  \n**Course:** Data Visualization")
if df.empty:
    st.warning("No routes match these filters. Remove a station or widen the years.")
    st.stop()

k = summarise(df.assign(all=1), "all").iloc[0]
cols = st.columns(5)
cols[0].metric("Scheduled trips", f"{k.total_num_trips:,.0f}")
cols[1].metric("On-time arrival", f"{k.on_time:.1%}", f"{(k.on_time - target) * 100:+.1f} pts vs target")
cols[2].metric("Cancellation rate", f"{k.cancel:.2%}")
cols[3].metric("Average arrival delay", f"{k.delay:.1f} min")
cols[4].metric("Late trains", f"{k.num_arriving_late:,.0f}")

t1, t2, t3 = st.tabs(["Performance", "Explore routes", "Story and limitations"])
with t1:
    m = summarise(df, "date")
    fig = px.line(m, x="date", y="on_time", title="Monthly on-time arrival against target",
                  color_discrete_sequence=["#3FC1B0"], labels={"on_time": "On time", "date": ""})
    fig.add_hline(y=target, line_dash="dash", line_color="#F2A93B")
    fig.update_yaxes(tickformat=".0%")
    show(fig)
    a, b = st.columns(2)
    h = summarise(df, ["year", "month"]).pivot(index="year", columns="month", values="on_time")
    h.columns = [MONTHS[i - 1] for i in h.columns]
    h.index = h.index.astype(str)
    show(px.imshow(h, text_auto=".0%", color_continuous_scale="RdYlGn", aspect="auto",
                   title="On-time rate by month and year"), a)
    fig = px.bar(m, x="date", y="cancel", title="Cancellation rate",
                 color_discrete_sequence=["#E5604D"], labels={"cancel": "Cancelled", "date": ""})
    fig.update_yaxes(tickformat=".0%")
    show(fig, b)
    c = df.groupby("year")[list(CAUSES.values())].sum()
    c = c.div(c.sum(axis=1), axis=0).reset_index().melt("year", var_name="Cause", value_name="share")
    fig = px.bar(c, x="share", y=c.year.astype(str), color="Cause", orientation="h",
                 title="Recorded causes of late arrivals", labels={"y": "", "share": "Share"})
    fig.update_xaxes(tickformat=".0%")
    show(fig)
with t2:
    r = summarise(df, "route")
    r = r[(r.total_num_trips >= min_trips) & r.on_time.notna()]
    if r.empty:
        st.warning("No route has that many trips. Lower the minimum in the sidebar.")
    else:
        worst = r.nsmallest(10, "on_time")
        fig = px.bar(worst, x="on_time", y="route", orientation="h", text_auto=".1%",
                     title="Ten least punctual routes", color_discrete_sequence=["#E5604D"],
                     labels={"on_time": "On time", "route": ""})
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(tickformat=".0%")
        show(fig, height=430)
        show(px.scatter(r, x="delay", y="on_time", size="total_num_trips", hover_name="route",
                        title="Route reliability (size = trips)", color_discrete_sequence=["#7FA7D9"],
                        labels={"delay": "Average arrival delay (min)", "on_time": "On time rate"}))
        table = r[["route", "total_num_trips", "on_time", "cancel", "delay"]].sort_values("on_time")
        st.dataframe(table, hide_index=True, use_container_width=True)
        st.download_button("Download route table", table.to_csv(index=False), "routes.csv")
with t3:
    st.info("Findings use the full dataset and do not change with the filters.")
    for title, evidence, action in FINDINGS:
        st.subheader(title)
        st.write(f"{evidence} **Implication:** {action}")
    st.subheader("Limitations and data quality")
    st.markdown(LIMITS)






# cd "C:\Users\HP\Documents\Moses\rail_performance_dashboard\app.py"
# & "C:\Users\HP\vscode_env\Scripts\Activate.ps1"
# python app.py