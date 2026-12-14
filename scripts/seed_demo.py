"""Create the two demo machines when the registry is empty."""
from database.models import init_db
from database.db import get_session
from database.repository import get_machine, create_machine

def main():
    init_db()
    demo=[
      {"machine_id":"M001","name":"Industrial Motor","type":"motor","manufacturer":"Demo Manufacturer","model":"IM-100","location":"Demo Line 1","status":"ONLINE","health_score":96.0},
      {"machine_id":"M002","name":"Industrial Pump","type":"pump","manufacturer":"Demo Manufacturer","model":"IP-200","location":"Demo Line 2","status":"ONLINE","health_score":94.0},
    ]
    with get_session() as session:
        for item in demo:
            if get_machine(session,item["machine_id"]) is None:
                create_machine(session,**item)
    print("Demo machine registry is ready.")

if __name__=="__main__": main()
