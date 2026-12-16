from uuid import uuid5, NAMESPACE_URL

def transform_to_fhir(parsed):
    p, e, m = parsed["patient"], parsed["encounter"], parsed["message"]
    patient_id = p["patient_id"]
    # Deterministic per sender/control ID, so retries are idempotent but distinct visits remain distinct.
    encounter_id = "enc-" + str(uuid5(NAMESPACE_URL, m["sending_application"] + "|" + m["control_id"]))
    identifier = {"value": patient_id}
    if p.get("identifier_system"): identifier["system"] = p["identifier_system"]
    patient = {
        "resourceType":"Patient","id":patient_id,"identifier":[identifier],
        "name":[{"use":"official","family":p["family_name"],"given":[p["given_name"]]}],
        "birthDate":p["birth_date"],
        "gender":{"M":"male","F":"female","O":"other","U":"unknown"}.get(p.get("gender","").upper(),"unknown")
    }
    encounter = {
        "resourceType":"Encounter","id":encounter_id,"status":e["status"],
        "class":{"system":"http://terminology.hl7.org/CodeSystem/v3-ActCode","code":e["patient_class"]},
        "subject":{"reference":f"Patient/{patient_id}"}
    }
    loc=e.get("location",{})
    display=" ".join(x for x in (loc.get("ward"),loc.get("room"),loc.get("bed")) if x)
    if display: encounter["location"]=[{"location":{"display":display}}]
    period={}
    if e.get("start"): period["start"]=e["start"].isoformat()+"Z"
    if e.get("end"): period["end"]=e["end"].isoformat()+"Z"
    if period: encounter["period"]=period
    return {"Patient":patient,"Encounter":encounter}
