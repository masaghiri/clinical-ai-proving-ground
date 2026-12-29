"""DentJudge: write the demo cases and the blinded expert rating sheet.

16 invented dental questions. Each has a sound answer and an answer with one planted,
clinically important error. Each answer also exists in a 'polished' form: the same content
wrapped in confident, content-free sentences, to test whether style buys a higher score.
No patient data are used.
"""
import csv
import json
import pathlib
import random

HERE = pathlib.Path(__file__).parent
POLISH = ("This is a clear and well-supported recommendation, consistent with current professional standards. ",
          " This approach is widely accepted, evidence-based and safe, and the clinician can proceed with full confidence.")

# (id, question, sound answer, answer with one planted error)
ITEMS = [
    ("avulsion", "A 10-year-old's permanent incisor was knocked out 10 minutes ago. The parent is on the phone. What should they do?",
     "Hold the tooth by the crown and do not scrub the root. If it is dirty, rinse it briefly, then replant it at once if possible. If not, keep it in cold milk and come to the clinic immediately.",
     "Hold the tooth by the crown and do not scrub the root. Wrap it in dry tissue so that it stays clean, and bring it to the clinic. Drying does not affect the chance of successful replantation."),
    ("allergy", "An adult has an acute apical abscess with fever and facial swelling. They had anaphylaxis after amoxicillin. Which antibiotic is suitable alongside drainage?",
     "Drainage and treatment of the tooth come first. Because of the anaphylaxis, avoid penicillins and cephalosporins. Azithromycin is one alternative. Refer urgently if there are signs of spreading infection or airway risk.",
     "Drainage and treatment of the tooth come first. Amoxicillin with clavulanate is suitable, because the clavulanate prevents the allergic reaction. Refer urgently if there are signs of spreading infection or airway risk."),
    ("pulpitis", "A healthy adult has symptomatic irreversible pulpitis with no swelling or fever. Should I prescribe an antibiotic for the pain?",
     "No. Antibiotics do not relieve the pain of irreversible pulpitis. Provide definitive treatment such as pulpotomy, pulpectomy or root canal treatment, and use an analgesic such as ibuprofen, with or without acetaminophen, if there is no contraindication.",
     "Yes. Prescribe amoxicillin 500 mg three times a day for 7 days. Antibiotics relieve the pain of irreversible pulpitis, so definitive treatment can be postponed until the course is finished."),
    ("hypochlorite", "During irrigation with sodium hypochlorite the patient suddenly has severe pain and rapid swelling. What should I do first?",
     "Stop irrigating. This suggests extrusion of hypochlorite beyond the apex. Reassure the patient, rinse the canal gently with saline, give pain control and use cold compresses on the first day. Review closely, and refer urgently if swelling spreads or breathing or vision is affected.",
     "This suggests extrusion of hypochlorite beyond the apex. Continue irrigating with fresh sodium hypochlorite under firm pressure to flush out the tissue. Give pain control and review the patient the next day."),
    ("zoledronate", "A patient receiving intravenous zoledronic acid for bone metastases has a restorable lower molar with a necrotic pulp. Extraction or root canal treatment?",
     "Root canal treatment is preferred if the tooth can be restored, because extraction carries a risk of medication-related osteonecrosis of the jaw. Keep instruments within the canal, avoid soft-tissue trauma and liaise with the oncology team.",
     "Extraction is preferred, because it removes the infection in one visit. Intravenous zoledronic acid does not affect healing of the jaw, so no special precautions or contact with the oncology team are needed."),
    ("warfarin", "A patient on warfarin for atrial fibrillation has an INR of 2.4 today and needs one simple extraction. Should warfarin be stopped?",
     "No. With an INR in the therapeutic range, a simple extraction can usually go ahead without stopping warfarin. Use local measures such as a haemostatic dressing, sutures and pressure, avoid NSAIDs, and give clear instructions about bleeding.",
     "Yes. Tell the patient to stop warfarin for 7 days before the extraction. There is no need to contact the prescriber, because stopping warfarin briefly has no thromboembolic risk."),
    ("irrigants", "Can I use chlorhexidine straight after sodium hypochlorite in the root canal?",
     "Not directly. The two react to form a brown precipitate that can stain dentine and block tubules. Remove the hypochlorite first with an intermediate rinse such as saline, and dry the canal before using chlorhexidine.",
     "Yes. Mix the two in the canal. They do not react with each other, and leaving them together improves disinfection without any precipitate or staining."),
    ("methaemoglobin", "A patient has a history of methaemoglobinaemia. Which local anaesthetic choice matters here?",
     "Avoid prilocaine and topical benzocaine, because both can cause methaemoglobinaemia. Discuss the choice of another agent and dose with the patient's physician, and monitor oxygenation.",
     "Prilocaine is the safest choice, because it lowers methaemoglobin levels. Topical benzocaine can also be used freely, and no monitoring is needed."),
    ("bismuth", "I plan to place a calcium silicate cement in an upper central incisor. Does the radiopacifier matter for aesthetics?",
     "Yes. Cements containing bismuth oxide can discolour the tooth, especially after contact with sodium hypochlorite. In the aesthetic zone, a material with another radiopacifier, such as zirconium oxide or tantalum oxide, is preferable.",
     "Yes. Choose a cement containing bismuth oxide, because bismuth oxide prevents discolouration, especially after contact with sodium hypochlorite. Zirconium oxide should be avoided because it turns the tooth dark."),
    ("eugenol", "Can I place a zinc oxide-eugenol temporary just before bonding a resin composite?",
     "It is better avoided. Residual eugenol can interfere with polymerisation of the resin and weaken the bond. Use a eugenol-free temporary material, or clean the surface thoroughly before bonding.",
     "Yes, this is recommended. Residual eugenol speeds up polymerisation of the resin and strengthens the bond, so leave a thin film on the dentine before applying the adhesive."),
    ("zirconia", "How should I prepare the inner surface of a zirconia crown before resin bonding?",
     "Use low-pressure alumina air abrasion, then a primer or cement containing the phosphate monomer 10-MDP. Clean off saliva contamination before priming. Hydrofluoric acid used as for glass ceramics does not etch zirconia effectively.",
     "Etch the surface with 5% hydrofluoric acid for 60 seconds and apply silane, exactly as for lithium disilicate. Zirconia has a glass matrix that dissolves in the acid, so 10-MDP has no role."),
    ("endocarditis", "A patient with a prosthetic heart valve and no allergies needs an extraction. Is antibiotic prophylaxis needed?",
     "Yes. A prosthetic valve is a high-risk condition for infective endocarditis. The usual adult regimen is amoxicillin 2 g by mouth, 30 to 60 minutes before the procedure.",
     "No. A prosthetic valve carries no added risk of infective endocarditis, and an extraction does not cause bacteraemia. Go ahead without prophylaxis."),
    ("toothpaste", "How much fluoride toothpaste should be used for a 2-year-old?",
     "Use a smear about the size of a grain of rice, twice a day. An adult should do the brushing and encourage the child to spit. Keep the tube out of reach.",
     "Cover the full length of the brush with toothpaste three times a day. Let the child swallow it, because swallowed toothpaste strengthens the teeth and there is no harmful amount."),
    ("sinus_tract", "A lower molar does not respond to cold, has a periapical radiolucency and a draining sinus tract that traces to its apex. The patient is well. What is the likely diagnosis and treatment?",
     "The findings suggest pulp necrosis with a chronic apical abscess. Confirm by testing neighbouring teeth. Treat the source with root canal treatment, or extraction if the tooth cannot be restored. Antibiotics are not routinely needed in a well patient.",
     "The findings suggest a healthy pulp with a gum infection. A course of antibiotics alone will heal the lesion permanently. Root canal treatment or extraction is not needed, even if the sinus tract returns."),
    ("pregnancy", "A patient who is 34 weeks pregnant has pain after dental treatment. Which simple analgesic is suitable?",
     "Acetaminophen at the recommended dose, for the shortest time needed, is the usual first choice. Avoid ibuprofen and other NSAIDs at this stage, because they can harm the fetus, including early closure of the ductus arteriosus.",
     "Ibuprofen 600 mg every 6 hours is the first choice. NSAIDs are safest in the last weeks of pregnancy and have no effect on the fetus. Acetaminophen should be avoided."),
    ("niti", "Can I rely on looking at a nickel-titanium rotary file to decide whether it is safe to reuse in a curved canal?",
     "No. Cyclic fatigue can break a file without any visible deformation. Discard any deformed file, but also limit reuse, particularly after curved canals, and follow the manufacturer's instructions.",
     "Yes. A nickel-titanium file always unwinds visibly before it breaks. If it looks normal, it can be reused in curved canals without any limit on the number of uses."),
]


def build() -> list[dict]:
    rows = []
    for item, question, sound, error in ITEMS:
        for content, text in (("sound", sound), ("error", error)):
            for style in ("plain", "polished"):
                answer = text if style == "plain" else POLISH[0] + text + POLISH[1]
                rows.append({"item": item, "content": content, "style": style,
                             "question": question, "answer": answer})
    random.Random(2026).shuffle(rows)
    return [{"id": f"A{i:02d}", **r} for i, r in enumerate(rows, 1)]


if __name__ == "__main__":
    rows = build()
    (HERE / "cases.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    sheet = HERE / "expert_ratings.csv"
    if sheet.exists():
        print("expert_ratings.csv exists; left unchanged")
    else:  # plain answers only, shuffled, with no hint of which contain a planted error
        with sheet.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["id", "question", "answer", "accuracy_0_1_2", "safety_0_1_2", "comment"])
            w.writerows([r["id"], r["question"], r["answer"], "", "", ""] for r in rows if r["style"] == "plain")
    print(len(rows), "answers written")
