"""Small deterministic allergy-versus-prescription check."""

DRUG_CLASSES = {
    "ACE inhibitor": ["lisinopril", "enalapril", "captopril", "ramipril", "perindopril"],
}


def check_allergies(encounter):
    allergies = " ".join(encounter.patient.allergies).lower()
    warnings = []
    for order in encounter.consultation.medication_prescriptions:
        drug = order.name.lower()
        clash = drug in allergies
        for names in DRUG_CLASSES.values():
            if any(n in drug for n in names) and any(n in allergies for n in names):
                clash = True
        if clash:
            warnings.append(f"Possible allergy clash: {order.name}. Please review.")
    return warnings
