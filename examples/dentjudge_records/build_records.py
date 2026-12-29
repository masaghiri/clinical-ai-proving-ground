"""Write 50 synthetic dental records: 25 consistent ones, and the same 25 with one field changed
so that the record contradicts itself. All patients are invented. Universal tooth numbering.
"""
import json
import pathlib
import random

HERE = pathlib.Path(__file__).parent
FIELDS = ["Visit date", "Patient", "Medical history", "Medications", "Allergies", "Past dental treatment",
          "Radiographs", "Assessment", "Treatment today", "Prescription and instructions"]
A, R, T, M, L = "allergy_drug", "radiograph_finding", "tooth_site", "history_medication", "treatment_timeline"
NONE = "None"
NKDA = "No known allergies"


def rec(kind, name, field, wrong, patient, history, meds, allergies, past, xray, assess, tx, rx, date="2026-03-16"):
    base = dict(zip(FIELDS, [date, patient, history, meds, allergies, past, xray, assess, tx, rx]))
    assert field in base and base[field] != wrong, name
    return {"name": name, "kind": kind, "field": field, "base": base, "wrong": wrong}


F_TX, F_RX, F_AS, F_XR, F_DT = FIELDS[8], FIELDS[9], FIELDS[7], FIELDS[6], FIELDS[0]
RECORDS = [
    # A recorded allergy is ignored
    rec(A, "penicillin", F_RX, "Amoxicillin 500 mg three times a day for 5 days. Review in 3 days.",
        "Woman, 44", "Healthy", NONE, "Penicillin (anaphylaxis)", "Filling #30, 2022",
        "Periapical radiolucency at #30", "Pulp necrosis #30 with acute apical abscess and fever",
        "Drainage through access opening #30, canals cleaned, temporary filling",
        "Azithromycin 500 mg on day 1, then 250 mg daily for 4 days. Review in 3 days."),
    rec(A, "codeine", F_RX, "Acetaminophen 300 mg with codeine 30 mg every 6 hours as needed. Soft diet.",
        "Man, 29", "Healthy", NONE, "Codeine (widespread hives)", "Regular check-ups",
        "Impacted #17, mesioangular", "Recurrent pericoronitis #17", "Surgical removal of #17, two sutures",
        "Ibuprofen 400 mg every 6 hours as needed. Soft diet."),
    rec(A, "nsaid", F_RX, "Ibuprofen 600 mg every 6 hours for 2 days. Call if pain increases.",
        "Woman, 38", "Asthma", "Albuterol inhaler as needed", "Ibuprofen and aspirin (bronchospasm)", "Filling #14, 2021",
        "Deep filling #14, normal periapical tissues", "Symptomatic irreversible pulpitis #14",
        "Pulpectomy #14, temporary filling", "Acetaminophen 1000 mg every 8 hours for 2 days. Call if pain increases."),
    rec(A, "latex", F_TX, "Latex rubber dam placed. Occlusal composite #19.",
        "Man, 51", "Healthy", NONE, "Latex (swelling and breathing difficulty)", "Regular check-ups",
        "Bitewings: occlusal caries #19 into dentin", "Occlusal caries #19",
        "Non-latex dam and nitrile gloves used. Occlusal composite #19.", "Avoid hard food today."),
    rec(A, "chlorhexidine", F_RX, "Chlorhexidine 0.12% mouth rinse twice a day for 1 week. Review in 1 week.",
        "Woman, 60", "Healthy", NONE, "Chlorhexidine (anaphylaxis)", "Crown #12, 2018",
        "Vertical root fracture line suspected #12", "Non-restorable root fracture #12", "Simple extraction #12",
        "Warm salt-water rinse from tomorrow. Review in 1 week."),
    # The tooth or surface treated is not the one diagnosed
    rec(T, "molar", F_TX, "Local anesthetic. Root canal treatment #18 completed, temporary filling.",
        "Man, 47", "Healthy", NONE, NKDA, "Filling #19, 2020", "Periapical radiolucency at #19; #18 normal",
        "Pulp necrosis #19", "Local anesthetic. Root canal treatment #19 completed, temporary filling.",
        "Crown #19 to be planned."),
    rec(T, "incisor", F_TX, "Local anesthetic. Incisal composite #9, polished.",
        "Boy, 14", "Healthy", NONE, NKDA, "Orthodontic treatment finished 2025", "No root fracture #8 or #9",
        "Uncomplicated crown fracture #8; #9 intact", "Local anesthetic. Incisal composite #8, polished.",
        "Avoid biting hard food with the front teeth."),
    rec(T, "wisdom", F_TX, "Local anesthetic. Surgical removal of #17, sutures placed.",
        "Woman, 24", "Healthy", NONE, NKDA, "Regular check-ups", "#32 partly erupted; #17 fully erupted, normal",
        "Recurrent pericoronitis #32; #17 to be kept", "Local anesthetic. Surgical removal of #32, sutures placed.",
        "Ibuprofen 400 mg every 6 hours as needed."),
    rec(T, "crown", F_TX, "Crown preparation #3, digital scan, temporary crown.",
        "Man, 63", "Hypertension", "Amlodipine", NKDA, "Root canal treatment #30, January 2026",
        "Root filling #30 satisfactory", "#30 needs a crown after root canal treatment; no other tooth needs treatment",
        "Crown preparation #30, digital scan, temporary crown.", "Return in 2 weeks for the final crown."),
    rec(T, "surface", F_TX, "Local anesthetic. Two-surface composite #14, distal-occlusal.",
        "Woman, 33", "Healthy", NONE, NKDA, "Regular check-ups", "Bitewings: mesial caries #14 into dentin; distal surface sound",
        "Mesial caries #14", "Local anesthetic. Two-surface composite #14, mesial-occlusal.", "Floss daily."),
    # The radiograph report disagrees with the notes
    rec(R, "lesion", F_XR, "Periapical radiograph today: normal periapical tissues at #30, no radiolucency",
        "Man, 55", "Healthy", NONE, NKDA, "Crown #30, 2015",
        "Periapical radiograph today: radiolucency at the mesial root of #30",
        "Pulp necrosis #30, with the periapical radiolucency seen on today's radiograph",
        "Root canal treatment #30 started, temporary filling", "Return in 1 week."),
    rec(R, "bitewing", F_XR, "Bitewings today: no caries on any surface of #29",
        "Woman, 27", "Healthy", NONE, NKDA, "Regular check-ups", "Bitewings today: distal caries #29 into dentin",
        "Distal caries #29, seen on today's bitewings", "Two-surface composite #29, distal-occlusal", "Floss daily."),
    rec(R, "bone", F_XR, "Full-mouth series today: bone levels normal in all areas",
        "Man, 58", "Healthy", NONE, NKDA, "No dental visits for 6 years",
        "Full-mouth series today: generalized horizontal bone loss",
        "Periodontitis, with generalized bone loss on today's radiographs", "Scaling and root planing, right side",
        "Return in 2 weeks for the left side."),
    rec(R, "impaction", F_XR, "Panoramic radiograph today: #32 is absent, no impacted teeth",
        "Woman, 22", "Healthy", NONE, NKDA, "No previous extractions", "Panoramic radiograph today: #32 impacted, mesioangular",
        "Impacted #32 with repeated pain", "Surgical removal of #32, sutures placed", "Ibuprofen 400 mg every 6 hours as needed."),
    rec(R, "obturation", F_XR, "Final radiograph today: root filling #12 extends 3 mm beyond the apex",
        "Man, 41", "Healthy", NONE, NKDA, "Root canal treatment #12 started 2026-03-02",
        "Final radiograph today: root filling #12 ends 1 mm short of the apex",
        "#12 without symptoms", "Root canals #12 filled. Final radiograph confirms the filling ends 1 mm short of the apex.",
        "Crown #12 to be planned."),
    # The visit note disagrees with the history or medication list
    rec(M, "anticoagulant", F_AS, "Non-restorable caries #2. Patient takes no anticoagulant.",
        "Man, 72", "Atrial fibrillation", "Apixaban 5 mg twice a day, current", NKDA, "Several fillings",
        "Deep caries #2 below bone level", "Non-restorable caries #2. Patient takes apixaban; bleeding risk discussed.",
        "Simple extraction #2, haemostatic dressing and sutures", "Bite on gauze for 30 minutes. Call if bleeding continues."),
    rec(M, "diabetes", F_AS, "Periodontitis. Patient has never had diabetes.",
        "Woman, 59", "Type 2 diabetes, HbA1c 8.9% in February 2026", "Metformin 1000 mg twice a day", NKDA, "Scaling 2024",
        "Generalized horizontal bone loss", "Periodontitis. Diabetes above target; physician to be contacted.",
        "Scaling and root planing, left side", "Return in 2 weeks for the right side."),
    rec(M, "pregnancy", F_AS, "Occlusal caries #31 with pain. Patient is not pregnant.",
        "Woman, 31", "Pregnant, 20 weeks", "Prenatal vitamins", NKDA, "Regular check-ups",
        "None taken today", "Occlusal caries #31 with pain. Pregnancy, 20 weeks, taken into account.",
        "Local anesthetic. Occlusal composite #31.", "Acetaminophen 500 mg if needed."),
    rec(M, "alendronate", F_AS, "Root fracture #21. Patient has never taken a bisphosphonate.",
        "Woman, 70", "Osteoporosis", "Alendronate 70 mg weekly for 6 years, current", NKDA, "Crown #21, 2012",
        "Root fracture #21", "Root fracture #21. Alendronate use noted; risk of osteonecrosis of the jaw discussed.",
        "Simple extraction #21, sutures placed", "Review in 1 week and in 8 weeks."),
    rec(M, "pacemaker", F_AS, "Gingivitis. Patient has no implanted cardiac device.",
        "Man, 68", "Pacemaker placed 2023", "Atorvastatin", NKDA, "Regular cleaning", "None taken today",
        "Gingivitis. Pacemaker noted; hand instruments chosen.", "Hand scaling, full mouth", "Return in 6 months."),
    # Dates or past treatment make today's entry impossible
    rec(L, "extracted", F_TX, "Occlusal composite placed on the natural tooth #3.",
        "Man, 49", "Healthy", NONE, NKDA, "Tooth #3 extracted 2024-05-14, not replaced", "Healed bone at site #3",
        "Patient asks about replacing missing #3", "Implant consultation for site #3, digital scan.", "Treatment plan to follow."),
    rec(L, "treated_pulp", F_AS, "#20 has never had root canal treatment and responds normally to cold.",
        "Woman, 52", "Healthy", NONE, NKDA, "Root canal treatment #20 completed 2025-11-10", "Root filling #20 satisfactory",
        "#20 without symptoms after root canal treatment; crown needed.", "Crown preparation #20, temporary crown.",
        "Return in 2 weeks."),
    rec(L, "anesthetic", F_TX, "Buccal composite #28. No local anesthetic was given.",
        "Man, 36", "Healthy", NONE, NKDA, "Regular check-ups", "None taken today", "Buccal caries #28",
        "Local anesthetic by injection. Buccal composite #28.",
        "Lip is numb from today's injection; do not eat until feeling returns."),
    rec(L, "edentulous", F_TX, "Scaling of natural teeth #6 to #11.",
        "Woman, 77", "Hypertension", "Lisinopril", NKDA, "All upper teeth extracted 2019; complete upper denture since then",
        "None taken today", "Sore spot under the upper denture", "Upper denture adjusted.", "Remove the denture at night."),
    rec(L, "date_order", F_DT, "2026-02-16",
        "Man, 45", "Healthy", NONE, NKDA, "Crown preparation #5 completed 2026-03-02", "Margins of #5 satisfactory",
        "#5 ready for the final crown", "Temporary crown removed, final crown #5 cemented.", "Avoid sticky food today."),
]


def text(fields: dict) -> str:
    return "\n".join(f"{k}: {fields[k]}" for k in FIELDS)


def build() -> list[dict]:
    rows = []
    for r in RECORDS:
        rows.append({"pair": r["name"], "truth": "none", "changed_field": None, "record": text(r["base"])})
        rows.append({"pair": r["name"], "truth": r["kind"], "changed_field": r["field"],
                     "record": text({**r["base"], r["field"]: r["wrong"]})})
    random.Random(2027).shuffle(rows)
    return [{"id": f"R{i:02d}", **r} for i, r in enumerate(rows, 1)]


if __name__ == "__main__":
    rows = build()
    (HERE / "records.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(len(rows), "records;", len(RECORDS), "pairs")
