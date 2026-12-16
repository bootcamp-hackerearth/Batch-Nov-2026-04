from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from config import Config

SUPPORTED_EVENTS = {"A01", "A02", "A03", "A08"}
EVENT_STATUS = {"A01": "in-progress", "A02": "in-progress", "A03": "finished", "A08": "in-progress"}

def segments(raw):
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("HL7 message is empty")
    return [s for s in raw.replace("\r\n", "\r").replace("\n", "\r").split("\r") if s.strip()]

def field(segment, n):
    # HL7 field 1 on MSH is the field separator itself.
    if segment.startswith("MSH|") and n == 1: return "|"
    parts = segment.split("|")
    return parts[n] if n < len(parts) else ""

def component(value, n):
    parts = value.split("^")
    return parts[n-1] if len(parts) >= n else ""

def hl7_datetime(value, sender_timezone):
    if not value: return None
    try:
        dt = datetime.strptime(value, "%Y%m%d%H%M%S%z")
    except ValueError:
        try: dt = datetime.strptime(value, "%Y%m%d%H%M%S")
        except ValueError as exc: raise ValueError("Invalid HL7 timestamp format") from exc
        dt = dt.replace(tzinfo=ZoneInfo(sender_timezone))
    return dt.astimezone(timezone.utc).replace(tzinfo=None)

def parse_hl7(raw):
    rows = segments(raw)
    known = {}
    unknown = []
    for row in rows:
        name = row.split("|", 1)[0]
        if name in {"MSH","EVN","PID","PV1"}:
            known[name] = row
        else:
            unknown.append(row)
    for name in ("MSH","PID","PV1"):
        if name not in known: raise ValueError(f"{name} segment is missing")
    msh = known["MSH"]
    msh_fields = msh.split("|")
    message_type = msh_fields[8] if len(msh_fields) > 8 else ""
    msg, event = component(message_type,1), component(message_type,2)
    sender = msh_fields[2] if len(msh_fields) > 2 else ""
    control = msh_fields[9] if len(msh_fields) > 9 else ""
    if msg != "ADT" or event not in SUPPORTED_EVENTS: raise ValueError("Unsupported ADT message type or event")
    if not sender or not control: raise ValueError("MSH-3 sending application and MSH-10 control ID are required")
    tz = Config.SENDER_TIMEZONES.get(sender)
    if not tz: raise ValueError(f"Timezone is not configured for sending application: {sender}")
    pid = known["PID"]
    identifier = field(pid,3).split("~")[0]
    name = field(pid,5).split("~")[0]
    birth = field(pid,7)
    try: birth_date = datetime.strptime(birth, "%Y%m%d").date().isoformat()
    except ValueError as exc: raise ValueError("Invalid or missing patient birth date (PID-7)") from exc
    patient = {
        "patient_id": component(identifier,1),
        "identifier_system": component(identifier,4),
        "identifier_type": component(identifier,5),
        "family_name": component(name,1),
        "given_name": component(name,2),
        "birth_date": birth_date,
        "gender": field(pid,8)
    }
    if not all([patient["patient_id"],patient["family_name"],patient["given_name"]]):
        raise ValueError("Patient identifier, family name and given name are required")
    pv1 = known["PV1"]
    cls = field(pv1,2)
    cls = {"I":"IMP","O":"AMB"}.get(cls,cls)
    loc = field(pv1,3).split("^")
    encounter = {
        "patient_class": cls,
        "location": {"ward":loc[0] if loc else "", "room":loc[1] if len(loc)>1 else "", "bed":loc[2] if len(loc)>2 else ""},
        "start": hl7_datetime(field(pv1,44),tz),
        "end": hl7_datetime(field(pv1,45),tz),
        "status": EVENT_STATUS[event]
    }
    return {"message":{"sending_application":sender,"message_type":msg,"trigger_event":event,"control_id":control},
            "patient":patient,"encounter":encounter,"unknown_segments":unknown}
