"""Lightweight trend-based maintenance estimates; not a certified prognostic model."""
from statistics import mean

def estimate_trend(values):
    values=[float(v) for v in values if v is not None]
    if len(values)<3:
        return {"status":"insufficient_data","slope_per_sample":None,"next_estimate":None,
                "message":"At least three readings are required for a trend estimate."}
    xs=list(range(len(values))); xbar=mean(xs); ybar=mean(values)
    denom=sum((x-xbar)**2 for x in xs)
    slope=sum((x-xbar)*(y-ybar) for x,y in zip(xs,values))/denom
    next_value=values[-1]+slope
    direction="increasing" if slope>0 else "decreasing" if slope<0 else "stable"
    return {"status":"estimated","slope_per_sample":round(slope,4),
            "next_estimate":round(next_value,3),"direction":direction,
            "message":f"The recent metric trend is {direction}. This is a simple trend estimate, not a failure prediction."}

def assess_machine(readings):
    readings=list(readings)
    result={}
    for metric in ("temperature","vibration","current","voltage","pressure"):
        result[metric]=estimate_trend([getattr(r,metric,None) for r in readings])
    return result
