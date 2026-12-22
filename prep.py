"""Load, clean, transform and validate SNCF route-month records."""
import pandas as pd

CAUSES = {"external_cause": "External", "rail_infrastructure": "Infrastructure",
          "traffic_management": "Traffic management", "rolling_stock": "Rolling stock",
          "station_management": "Station management", "travelers": "Travellers"}

def load(path="data/trains.csv"):
    d = pd.read_csv(path).drop(columns=["comment_cancellations", "comment_delays_at_departure",
                                        "comment_delays_on_arrival"])
    keys = ["departure_station", "arrival_station"]
    assert not d.duplicated(["year", "month"] + keys).any(), "Duplicate route-month"
    assert d.month.between(1, 12).all()
    assert (d.num_of_canceled_trains.between(0, d.total_num_trips)).all()
    d["run"] = d.total_num_trips - d.num_of_canceled_trains
    assert (d.num_arriving_late.dropna() <= d.run[d.num_arriving_late.notna()]).all()
    # Service type is blank for 2018: recover it from the same route in earlier years
    known = d.dropna(subset=["service"]).drop_duplicates(keys).set_index(keys).service
    d["service"] = d.service.fillna(pd.Series(known.reindex(pd.MultiIndex.from_frame(d[keys])).values, d.index)).fillna("Unknown")
    d["date"] = pd.to_datetime(dict(year=d.year, month=d.month, day=1))
    d["route"] = d.departure_station.str.title() + " to " + d.arrival_station.str.title()
    # Average delays below -30 minutes are treated as recording errors
    d["delay_ok"] = d.avg_delay_all_arriving >= -30
    d["late_known"] = d.run.where(d.num_arriving_late.notna(), 0)
    d["delay_weight"] = d.run.where(d.delay_ok, 0)
    d["delay_minutes"] = d.avg_delay_all_arriving * d.delay_weight
    for c, name in CAUSES.items():
        share = d["delay_cause_" + c]
        d[name] = share * d.num_arriving_late.where(share.notna(), 0)
    return d

def summarise(d, by):
    """Weighted KPIs: sum the counts first, then divide."""
    cols = ["total_num_trips", "num_of_canceled_trains", "num_arriving_late", "late_known",
            "delay_minutes", "delay_weight"]
    g = d.groupby(by)[cols].sum()
    g["on_time"] = 1 - g.num_arriving_late / g.late_known
    g["cancel"] = g.num_of_canceled_trains / g.total_num_trips
    g["delay"] = g.delay_minutes / g.delay_weight
    return g.reset_index()
