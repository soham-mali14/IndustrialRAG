"""Transparent rules-based maintenance suggestions."""
RULES = {
 "temperature": ("Review cooling and airflow; compare readings with the OEM operating limits.",
                 "High temperature can indicate cooling restriction, overload, or bearing friction."),
 "vibration": ("Arrange an inspection for looseness, imbalance, alignment, and bearing condition.",
               "Elevated vibration may indicate mechanical wear or mounting issues."),
 "current": ("Check load and electrical measurements using approved isolation procedures.",
             "Elevated current can accompany overload or electrical faults."),
 "voltage": ("Have a qualified person verify supply quality and connections.",
             "Voltage outside the equipment's rated range can affect operation."),
 "pressure": ("Inspect the process supply and possible leakage after applying site safety procedures.",
              "Low pressure may indicate supply restriction, leakage, or pump performance issues."),
}
def recommend(anomalies):
    output=[]
    for anomaly in anomalies:
        rule=RULES.get(anomaly.metric)
        if rule:
            output.append({"metric":anomaly.metric,"severity":anomaly.severity,
                "recommendation":rule[0],"reason":rule[1],
                "source":"Built-in demonstration rule; verify against OEM manual and site procedure."})
    return output
