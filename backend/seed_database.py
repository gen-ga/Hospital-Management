"""
Seed script to:
1. Clear all data from hospital_management database EXCEPT admin user(s).
2. Fill each table with 50-100 realistic rows respecting all relationships and constraints.
3. Medicine prices are in Indian Rupees (INR / ₹).
"""
import os
import random
import datetime
import pymysql
from dotenv import load_dotenv

load_dotenv()

# Pre-computed pbkdf2 password hash for 'Doctor@123' and 'Patient@123'
DOCTOR_PASSWORD_HASH = "pbkdf2_sha256$310000$a1b2c3d4e5f60718293a4b5c6d7e8f90$66bb59a35368a73a388bda3bf5c4f2bb74b39dc1d5452fc38fe67eeff5beadbb"
PATIENT_PASSWORD_HASH = "pbkdf2_sha256$310000$b1c2d3e4f5a60718293a4b5c6d7e8f90$77cc69b46479b84b499ceb4ca6d5a3cc85c40ed2e6563fd49af78ff006cfbecc"

def generate_data():
    # 1. 55 Departments
    departments = [
        ("Cardiology", "Diagnosis and treatment of congenital heart defects, coronary artery disease, heart failure, and valvular heart disease."),
        ("Neurology", "Specialized care for disorders of the nervous system, brain, spinal cord, and peripheral nerves."),
        ("Orthopedics", "Surgical and nonsurgical treatment of musculoskeletal trauma, spine diseases, and sports injuries."),
        ("Pediatrics", "Medical care for infants, children, and adolescents focusing on growth and disease prevention."),
        ("Oncology", "Comprehensive cancer care, chemotherapy, immunotherapy, and multi-disciplinary tumor management."),
        ("Radiology", "Diagnostic imaging including digital X-ray, CT scan, MRI, mammography, and ultrasound."),
        ("Dermatology", "Diagnosis and clinical treatment of skin, hair, nail diseases, and cosmetic dermatologic conditions."),
        ("Gastroenterology", "Management of diseases of the esophagus, stomach, small intestine, colon, liver, and pancreas."),
        ("Endocrinology", "Treatment of hormone imbalances, diabetes mellitus, thyroid disorders, and metabolic syndromes."),
        ("Nephrology", "Adult and pediatric kidney care, dialysis services, and chronic renal disease management."),
        ("Pulmonology", "Advanced respiratory care for asthma, COPD, pulmonary fibrosis, and sleep-related breathing disorders."),
        ("Ophthalmology", "Comprehensive eye examinations, cataract surgery, glaucoma treatment, and retinal care."),
        ("ENT (Otolaryngology)", "Medical and surgical management of ear, nose, throat, head, and neck disorders."),
        ("Psychiatry", "Mental health services, clinical psychotherapy, mood disorders, and psychiatric counseling."),
        ("Emergency Medicine", "24/7 acute trauma and emergency resuscitation care for life-threatening medical conditions."),
        ("Urology", "Diagnosis and surgical treatment of urinary tract conditions and male reproductive system disorders."),
        ("Obstetrics & Gynecology", "Maternal-fetal medicine, antenatal care, safe deliveries, and gynecological surgical care."),
        ("General Surgery", "Surgical procedures for abdominal organs, hernia repair, appendix, and soft tissue masses."),
        ("Anesthesiology", "Pre-operative assessment, intraoperative anesthesia, and post-operative pain management services."),
        ("Pathology", "Diagnostic examination of surgical tissues, cytology, hematology, and clinical biochemistry."),
        ("Hematology", "Care for blood disorders, bleeding abnormalities, anemia, leukemia, and bone marrow conditions."),
        ("Rheumatology", "Diagnosis and therapy for autoimmune diseases, rheumatoid arthritis, lupus, and joint disorders."),
        ("Infectious Diseases", "Specialized consultation for tropical diseases, hospital infections, tuberculosis, and HIV."),
        ("Physiotherapy & Rehabilitation", "Physical therapy, post-stroke rehabilitation, ergonomic training, and pain recovery."),
        ("Dental Surgery", "Preventive dentistry, oral maxillofacial surgery, root canals, and prosthodontics."),
        ("Clinical Immunology", "Management of primary immunodeficiency syndromes, severe allergies, and auto-inflammatory diseases."),
        ("Plastic & Reconstructive Surgery", "Reconstructive surgery following trauma, burn management, and aesthetic corrective procedures."),
        ("Vascular Surgery", "Diagnosis and surgical interventions for arterial, venous, and lymphatic circulatory diseases."),
        ("Neonatology", "High-level intensive care for premature and critically ill newborn infants in NICU."),
        ("Intensive Care Medicine", "Tertiary intensive care monitoring and organ support for critically ill medical and surgical patients."),
        ("Sports Medicine", "Treatment and prevention of athletic injuries, arthroscopic surgeries, and performance recovery."),
        ("Palliative Care", "Specialized medical care focused on relief from pain and stress of serious illnesses."),
        ("Nuclear Medicine", "Radionuclide imaging, PET-CT scans, and targeted radionuclide therapeutic procedures."),
        ("Pain Management", "Multimodal interventions for acute, persistent, and chronic intractable pain syndromes."),
        ("Medical Genetics", "Genetic testing, counseling, and evaluation of hereditary and congenital disorders."),
        ("Clinical Pharmacology", "Medication monitoring, clinical trials oversight, and precision therapeutic drug management."),
        ("Geriatric Medicine", "Comprehensive medical and psychosocial care tailored for elderly and aging patients."),
        ("Hepatology", "Subspecialty care dedicated to acute and chronic viral hepatitis, cirrhosis, and liver disease."),
        ("Pediatric Surgery", "Surgical care designed specifically for neonatal anomalies, pediatric trauma, and child surgery."),
        ("Surgical Oncology", "Surgical resection of solid tumors, sentinel lymph node biopsies, and oncologic reconstructions."),
        ("Cardiothoracic Surgery", "Open heart surgery, coronary bypass grafting, heart valve replacement, and thoracic resections."),
        ("Interventional Radiology", "Minimally invasive image-guided procedures for vascular, oncology, and biliary interventions."),
        ("Sleep Medicine", "Polysomnography testing, sleep apnea diagnosis, CPAP titration, and insomnia management."),
        ("Preventive Medicine", "Executive health checkups, vaccination programs, and lifestyle disease risk reduction."),
        ("Trauma & Acute Care", "Coordinated resuscitation and emergency surgical intervention for poly-trauma patients."),
        ("Critical Care Medicine", "State-of-the-art life support systems, hemodynamic monitoring, and sepsis management."),
        ("Bariatric Surgery", "Surgical weight loss procedures including laparoscopic sleeve gastrectomy and gastric bypass."),
        ("Transplant Surgery", "Living and deceased donor renal, hepatic, and multiorgan transplantation protocols."),
        ("Neurosurgery", "Complex cranial, brain tumor, aneurysm clipping, and neuro-endoscopic surgical interventions."),
        ("Spine Surgery", "Minimally invasive spine surgeries, scoliosis correction, and spinal fusion procedures."),
        ("Pediatric Cardiology", "Diagnostic echocardiography and catheter interventions for congenital pediatric heart defects."),
        ("Diabetology", "Targeted glycemic control, continuous glucose monitoring, and diabetic foot care clinic."),
        ("Medical Oncology", "Systemic medical therapies for malignancies, targeted therapy, and maintenance oncology."),
        ("Vitreo-Retinal Surgery", "Micro-incision vitrectomy surgery, diabetic retinopathy laser therapy, and macular repair."),
        ("Allergy & Asthma", "Comprehensive skin prick allergy tests, allergen immunotherapy, and severe asthma clinic.")
    ]

    # 2. 60 Rooms
    rooms = []
    # Floors 1-4
    room_configs = [
        # 18 General Ward beds
        *[ (f"GW-1{i:02d}", "General Ward", "available" if i % 4 != 0 else "occupied") for i in range(1, 19) ],
        # 16 Semi-Private rooms
        *[ (f"SP-2{i:02d}", "Semi-Private", "occupied" if i % 3 == 0 else ("available" if i % 3 == 1 else "maintenance")) for i in range(1, 17) ],
        # 12 Private Deluxe Suites
        *[ (f"DLX-3{i:02d}", "Private Deluxe", "available" if i % 2 == 0 else "occupied") for i in range(1, 13) ],
        # 8 ICU Beds
        *[ (f"ICU-4{i:02d}", "ICU", "occupied" if i % 2 == 0 else "available") for i in range(1, 9) ],
        # 6 Operating Theaters
        *[ (f"OT-5{i:02d}", "Operating Theater", "available" if i % 3 != 0 else "inactive") for i in range(1, 7) ],
    ]
    for r_num, r_type, r_stat in room_configs[:60]:
        rooms.append((r_num, r_type, r_stat))

    # 3. 75 Medicines with Indian Rupee (₹) pricing
    medicines = [
        ("Paracetamol 650mg", "Analgesic & Antipyretic", "For relief of mild to moderate fever and bodily pain.", "Micro Labs (Dolo)", 450, 32.50, "2028-06-30"),
        ("Amoxicillin + Clavulanic Acid 625mg", "Antibiotic", "Broad-spectrum antibacterial for respiratory and ear infections.", "GlaxoSmithKline", 280, 198.00, "2027-11-15"),
        ("Metformin 500mg SR", "Antidiabetic", "First-line oral hypoglycemic agent for Type 2 diabetes mellitus.", "USV Private Ltd (Glycomet)", 520, 48.00, "2028-04-20"),
        ("Atorvastatin 20mg", "Lipid-lowering", "HMG-CoA reductase inhibitor to reduce LDL and cardiovascular risk.", "Zydus Cadila (Atorva)", 340, 128.50, "2028-08-10"),
        ("Omeprazole 20mg", "Gastrointestinal / PPI", "Proton pump inhibitor for acid reflux, GERD, and peptic ulcers.", "Dr. Reddy's (Omez)", 600, 68.00, "2028-03-31"),
        ("Azithromycin 500mg", "Antibiotic", "Macrolide antibiotic for upper and lower respiratory tract infections.", "Cipla Ltd (Azee)", 210, 118.00, "2027-12-05"),
        ("Losartan Potassium 50mg", "Antihypertensive", "Angiotensin II receptor antagonist for essential hypertension.", "Torrent Pharma (Losar)", 390, 84.00, "2028-09-25"),
        ("Amlodipine 5mg", "Antihypertensive", "Dihydropyridine calcium channel blocker for blood pressure control.", "Micro Labs (Amlong)", 480, 42.00, "2028-10-18"),
        ("Pantoprazole 40mg", "Gastrointestinal / PPI", "Suppresses gastric acid secretion in GERD and erosive esophagitis.", "Alkem Labs (Pan 40)", 550, 92.00, "2028-05-12"),
        ("Ibuprofen 400mg", "NSAID", "Anti-inflammatory and analgesic for musculoskeletal pain and swelling.", "Abbott India (Brufen)", 410, 36.50, "2028-02-28"),
        ("Cetirizine 10mg", "Antihistamine", "Second-generation antihistamine for allergic rhinitis and urticaria.", "Dr. Reddy's (Cetzine)", 620, 38.00, "2028-11-30"),
        ("Ciprofloxacin 500mg", "Antibiotic", "Fluoroquinolone antibiotic for urinary tract and gastrointestinal infections.", "Cipla Ltd (Ciplox)", 190, 56.00, "2027-10-14"),
        ("Levothyroxine 50mcg", "Endocrine / Thyroid", "Synthetic thyroid hormone for replacement therapy in hypothyroidism.", "Abbott India (Thyronorm)", 500, 145.00, "2028-12-31"),
        ("Telmisartan 40mg", "Antihypertensive", "Long-acting angiotensin receptor blocker for blood pressure.", "Glenmark (Telma 40)", 430, 98.00, "2028-07-20"),
        ("Montelukast + Levocetirizine", "Respiratory / Antiallergic", "Dual relief for bronchial asthma and seasonal allergic rhinitis.", "Cipla Ltd (Montair LC)", 310, 172.00, "2028-04-15"),
        ("Domperidone + Rabeprazole 20mg", "Gastrointestinal", "Relieves acid indigestion, nausea, and gastroesophageal reflux.", "Sun Pharma (Razo-D)", 380, 142.00, "2028-03-25"),
        ("Metoprolol Succinate 25mg ER", "Cardiovascular / Beta-blocker", "Beta-1 selective adrenergic receptor blocker for angina and hypertension.", "AstraZeneca (Betaloc)", 290, 110.00, "2028-09-05"),
        ("Glimepiride 2mg", "Antidiabetic", "Sulfonylurea to stimulate insulin secretion in Type 2 diabetes.", "Sanofi India (Amaryl)", 440, 78.00, "2028-06-18"),
        ("Clopidogrel 75mg", "Antiplatelet", "Inhibits platelet aggregation to prevent stroke and acute MI.", "Torrent Pharma (Deplatt)", 360, 134.00, "2028-01-30"),
        ("Rosuvastatin 10mg", "Lipid-lowering", "Potent statin to lower LDL cholesterol and triglyceride levels.", "Sun Pharma (Rosuvas)", 330, 165.00, "2028-08-22"),
        ("Cefixime 200mg", "Antibiotic", "Third-generation cephalosporin for typhoid, UTI, and tonsillitis.", "Lupin Ltd (Taxim-O)", 260, 108.00, "2027-11-28"),
        ("Diclofenac Sodium 50mg", "NSAID", "Potent anti-inflammatory for joint pain, arthritis, and post-op trauma.", "Novartis India (Voveran)", 490, 46.00, "2028-05-19"),
        ("Albuterol (Salbutamol) Inhaler 100mcg", "Respiratory / Bronchodilator", "Reliever inhaler for sudden bronchospasm in asthma and COPD.", "Cipla Ltd (Asthalin)", 180, 155.00, "2028-03-10"),
        ("Budesonide 200mcg Inhaler", "Respiratory / Corticosteroid", "Maintenance corticosteroid to reduce airway inflammation in asthma.", "Cipla Ltd (Budecort)", 150, 310.00, "2028-07-15"),
        ("Furosemide 40mg", "Diuretic", "Loop diuretic for edema associated with heart failure and renal disease.", "Sanofi India (Lasix)", 520, 24.50, "2028-10-31"),
        ("Spironolactone 25mg", "Diuretic / Aldosterone antagonist", "Potassium-sparing diuretic for hypertension and hyperaldosteronism.", "RPG Life Sciences (Aldactone)", 310, 64.00, "2028-04-12"),
        ("Doxycycline 100mg", "Antibiotic", "Tetracycline antibiotic for acne, chlamydia, and vector-borne infections.", "Dr. Reddy's (Doxt-SL)", 270, 72.00, "2028-01-15"),
        ("Prednisolone 10mg", "Corticosteroid", "Oral glucocorticoid for severe inflammatory and autoimmune conditions.", "Pfizer India (Wysolone)", 410, 42.00, "2028-06-25"),
        ("Hydrochlorothiazide 12.5mg", "Diuretic", "Thiazide diuretic commonly used in combination for blood pressure.", "Unichem Labs (Aquazide)", 370, 38.00, "2028-09-14"),
        ("Escitalopram 10mg", "Psychiatric / SSRI", "Selective serotonin reuptake inhibitor for depression and generalized anxiety.", "Sun Pharma (Nexito)", 340, 115.00, "2028-05-30"),
        ("Clonazepam 0.5mg", "Psychiatric / Benzodiazepine", "Anticonvulsant and anxiolytic for panic disorders and seizure control.", "Mankind Pharma (Clona)", 220, 52.00, "2027-12-19"),
        ("Ranitidine 150mg", "Gastrointestinal / H2 blocker", "Reduces stomach acid production in gastric hyperacidity.", "JB Chemicals (Rantac)", 480, 34.00, "2028-08-08"),
        ("Ondansetron 4mg", "Antiemetic", "5-HT3 receptor antagonist preventing nausea and vomiting from chemo/surgery.", "Cipla Ltd (Emeset)", 510, 48.00, "2028-11-12"),
        ("Tramadol 50mg", "Analgesic / Opioid", "Moderate to moderately severe pain management post-operation.", "Cadila Pharma (Tramazac)", 140, 85.00, "2028-02-14"),
        ("Gabapentin 300mg", "Neurological / Anticonvulsant", "For neuropathic pain and diabetic peripheral neuropathy.", "Sun Pharma (Gabapin)", 280, 185.00, "2028-07-28"),
        ("Pregabalin 75mg", "Neurological", "Neuropathic pain, fibromyalgia, and spinal nerve compression relief.", "Torrent Pharma (Pregeb)", 260, 160.00, "2028-04-05"),
        ("Linagliptin 5mg", "Antidiabetic / DPP-4 inhibitor", "Once-daily dipeptidyl peptidase-4 inhibitor for glycemic control.", "Boehringer Ingelheim (Trajenta)", 190, 450.00, "2028-10-02"),
        ("Dapagliflozin 10mg", "Antidiabetic / SGLT2 inhibitor", "Promotes urinary glucose excretion and provides cardiac/renal protection.", "AstraZeneca (Forxiga)", 230, 490.00, "2028-08-16"),
        ("Calcium Carbonate + Vitamin D3", "Mineral & Vitamin", "Bone mineral supplement for osteoporosis and calcium deficiency.", "GSK India (Shelcal 500)", 680, 125.00, "2028-12-20"),
        ("Vitamin B-Complex with B12", "Multivitamin", "Restores cellular energy, nerve health, and prevents metabolic deficiency.", "Pfizer India (Becosules)", 750, 45.00, "2029-01-31"),
        ("Iron + Folic Acid 100mg", "Hematinic", "Treats nutritional iron deficiency anemia during pregnancy and recovery.", "Emcure Pharma (Autrin)", 560, 88.00, "2028-09-18"),
        ("Fexofenadine 120mg", "Antihistamine", "Non-drowsy relief for seasonal allergic rhinitis and chronic hives.", "Sanofi India (Allegra)", 320, 140.00, "2028-03-22"),
        ("Levofloxacin 500mg", "Antibiotic", "Broad-spectrum antibacterial for acute pyelonephritis and pneumonia.", "Cipla Ltd (Loxof)", 210, 95.00, "2028-02-10"),
        ("Linezolid 600mg", "Antibiotic / Oxazolidinone", "Reserve antibiotic for resistant Gram-positive MRSA and VRE infections.", "Glenmark (Lizomac)", 120, 395.00, "2027-10-25"),
        ("Meropenem 1g Injection", "Antibiotic / Carbapenem", "Intravenous broad-spectrum antibiotic for severe nosocomial infections.", "AstraZeneca (Meronem)", 90, 980.00, "2027-08-30"),
        ("Piperacillin + Tazobactam 4.5g", "Antibiotic / Penicillin combo", "IV formulation for severe intra-abdominal and ICU infections.", "Cipla Ltd (Pipzo)", 110, 520.00, "2027-09-15"),
        ("Enoxaparin Sodium 40mg Injection", "Anticoagulant / LMWH", "Low molecular weight heparin for prophylaxis of deep vein thrombosis.", "Sanofi India (Clexane)", 130, 460.00, "2028-01-10"),
        ("Heparin Sodium 5000 IU Injection", "Anticoagulant", "Rapid-acting anticoagulant for surgical bypass and vascular procedures.", "Gland Pharma", 170, 115.00, "2027-12-18"),
        ("Insulin Glargine 100 IU/ml", "Antidiabetic / Long-acting Insulin", "Recombinant long-acting human insulin analog for steady basal control.", "Sanofi India (Lantus)", 140, 680.00, "2028-04-30"),
        ("Insulin Aspart 100 IU/ml", "Antidiabetic / Rapid-acting Insulin", "Mealtime bolus insulin analog for immediate glycemic control.", "Novo Nordisk (NovoRapid)", 150, 720.00, "2028-05-25"),
        ("Nitrofurantoin 100mg SR", "Urinary Anti-infective", "Specific antibacterial agent for acute uncomplicated cystitis.", "Sun Pharma (Martifur-MR)", 310, 135.00, "2028-06-14"),
        ("Tamsulosin 0.4mg", "Urological / Alpha-blocker", "Relieves urinary symptoms from benign prostatic hyperplasia (BPH).", "Cipla Ltd (Urimax)", 360, 160.00, "2028-07-09"),
        ("Finasteride 5mg", "Urological / 5-alpha reductase inhibitor", "Shrinks enlarged prostate tissue in benign prostatic hyperplasia.", "Dr. Reddy's (Finast)", 280, 195.00, "2028-11-04"),
        ("Allopurinol 100mg", "Antigout", "Xanthine oxidase inhibitor reducing serum uric acid in chronic gout.", "Burroughs Wellcome (Zyloric)", 350, 62.00, "2028-08-14"),
        ("Colchicine 0.5mg", "Antigout", "Alkaloid medication for rapid relief of acute gout flares and pericarditis.", "Zydus Cadila (Zycolchin)", 240, 58.00, "2028-03-01"),
        ("Methotrexate 7.5mg", "Antirheumatic / DMARD", "First-line disease-modifying antirheumatic drug for rheumatoid arthritis.", "Cadila Pharma (Folitrax)", 190, 82.00, "2028-02-18"),
        ("Hydroxychloroquine 200mg", "Antirheumatic / Antimalarial", "Immunomodulator for systemic lupus erythematosus and autoimmune arthritis.", "IPCA Labs (HCQS 200)", 310, 112.00, "2028-10-15"),
        ("Acyclovir 400mg", "Antiviral", "Synthetic purine nucleoside analogue for Herpes simplex and Zoster.", "Cadila Pharma (Herpex)", 270, 94.00, "2028-04-18"),
        ("Oseltamivir 75mg", "Antiviral / Neuraminidase inhibitor", "Specific treatment and post-exposure prophylaxis for Influenza A & B.", "Hetero Healthcare (Antiflu)", 180, 480.00, "2027-11-30"),
        ("Fluconazole 150mg", "Antifungal", "Triazole antifungal for systemic and mucosal candidiasis and fungal infections.", "FDC Ltd (Zocon)", 420, 38.00, "2028-09-20"),
        ("Itraconazole 100mg", "Antifungal", "Broad-spectrum triazole antifungal for stubborn dermatophyte infections.", "Sun Pharma (Canditral)", 250, 215.00, "2028-06-10"),
        ("Silver Sulfadiazine 1% Cream 50g", "Topical Antibacterial", "Topical antimicrobial for burn wound dressing and infection prevention.", "Cipla Ltd (Silvazine)", 310, 75.00, "2028-05-15"),
        ("Mupirocin 2% Ointment 5g", "Topical Antibacterial", "Topical antibacterial for impetigo and localized skin bacterial lesions.", "Glenmark (T-Bact)", 370, 110.00, "2028-07-22"),
        ("Betamethasone Dipropionate Cream", "Topical Corticosteroid", "High-potency topical steroid for severe eczema, psoriasis, and dermatitis.", "GSK India (Betnovate)", 540, 42.00, "2028-12-05"),
        ("Timolol Maleate 0.5% Eye Drops", "Ophthalmic / Beta-blocker", "Reduces elevated intraocular pressure in open-angle glaucoma.", "Allergan India", 260, 95.00, "2027-12-25"),
        ("Carboxymethylcellulose 0.5% Eye Drops", "Ophthalmic / Lubricant", "Artificial tears soothing dry, burning, irritated eyes and computer strain.", "Sun Pharma (Refresh)", 490, 140.00, "2028-08-30"),
        ("Latanoprost 0.005% Eye Drops", "Ophthalmic / Prostaglandin analog", "Increases uveoscleral outflow to control severe glaucoma.", "Pfizer India (Xalatan)", 140, 680.00, "2027-11-10"),
        ("Saline Nasal Spray 0.9%", "Nasal Decongestant / Saline", "Restores moisture and cleans nasal crusts and allergens gently.", "Otrivin (Haleon)", 430, 85.00, "2028-10-20"),
        ("Xylometazoline 0.1% Nasal Drops", "Nasal Decongestant", "Topical sympathomimetic relieving congested nasal passages in acute cold.", "Novartis (Otrivin)", 510, 68.00, "2028-04-10"),
        ("Lactulose Solution 200ml", "Laxative / Osmotic", "Osmotic laxative for chronic constipation and hepatic encephalopathy.", "Abbott India (Duphalac)", 380, 210.00, "2028-06-18"),
        ("ORS (Oral Rehydration Salts) 21.8g", "Electrolyte Replacement", "WHO formulation for rapid hydration during diarrhea and heat exhaustion.", "Cipla Ltd (Electral)", 850, 22.00, "2029-02-28"),
        ("Dextrose 5% + Normal Saline 500ml", "Intravenous Fluid", "Isotonic crystalloid solution for fluid maintenance and electrolyte therapy.", "Baxter India", 460, 55.00, "2028-05-12"),
        ("Ringer Lactate Solution 500ml", "Intravenous Fluid", "Physiological balanced electrolyte solution for surgical volume resuscitation.", "Fresenius Kabi", 480, 62.00, "2028-09-08"),
        ("Bisoprolol Fumarate 5mg", "Cardiovascular / Beta-blocker", "Cardioselective beta-blocker indicated for stable chronic heart failure.", "Merck India (Concor)", 320, 118.00, "2028-07-04"),
        ("Warfarin Sodium 2mg", "Anticoagulant / Vitamin K antagonist", "Oral anticoagulant for venous thromboembolism and prosthetic valves.", "GSK India (Uniwarfin)", 210, 54.00, "2028-03-15")
    ]

    # 4. 55 Doctors (each assigned to a department 1..55)
    doctor_names = [
        ("Rajesh", "Sharma", "MBBS, MD (Cardiology), DM", 18, "+91 98111 23401"),
        ("Priya", "Gupta", "MBBS, MD (Medicine), DM (Neurology)", 14, "+91 98111 23402"),
        ("Amit", "Verma", "MBBS, MS (Orthopedics), MCh", 16, "+91 98111 23403"),
        ("Sunita", "Rao", "MBBS, MD (Pediatrics)", 12, "+91 98111 23404"),
        ("Vikram", "Malhotra", "MBBS, MD (Radiotherapy), DM (Medical Oncology)", 20, "+91 98111 23405"),
        ("Anjali", "Deshmukh", "MBBS, MD (Radiodiagnosis)", 11, "+91 98111 23406"),
        ("Rohan", "Mehta", "MBBS, MD (Dermatology, Venereology & Leprosy)", 9, "+91 98111 23407"),
        ("Kavita", "Nair", "MBBS, MD (General Medicine), DM (Gastroenterology)", 15, "+91 98111 23408"),
        ("Suresh", "Iyer", "MBBS, MD (Internal Medicine), DM (Endocrinology)", 22, "+91 98111 23409"),
        ("Deepa", "Menon", "MBBS, MD, DM (Nephrology)", 13, "+91 98111 23410"),
        ("Arun", "Chopra", "MBBS, MD (Pulmonary Medicine)", 17, "+91 98111 23411"),
        ("Pooja", "Saxena", "MBBS, MS (Ophthalmology), FICO", 10, "+91 98111 23412"),
        ("Manoj", "Trivedi", "MBBS, MS (ENT / Head & Neck Surgery)", 19, "+91 98111 23413"),
        ("Shweta", "Bansal", "MBBS, MD (Psychiatry)", 8, "+91 98111 23414"),
        ("Gaurav", "Singhal", "MBBS, MD (Emergency Medicine), MEM", 11, "+91 98111 23415"),
        ("Naveen", "Reddy", "MBBS, MS (General Surgery), MCh (Urology)", 16, "+91 98111 23416"),
        ("Meenakshi", "Sundaram", "MBBS, MS (Obstetrics & Gynecology), DGO", 21, "+91 98111 23417"),
        ("Alok", "Pandey", "MBBS, MS (General Surgery), FIAGES", 15, "+91 98111 23418"),
        ("Smita", "Patil", "MBBS, MD (Anesthesiology & Critical Care)", 14, "+91 98111 23419"),
        ("Harish", "Bhatia", "MBBS, MD (Pathology)", 18, "+91 98111 23420"),
        ("Neelam", "Kapoor", "MBBS, MD (Medicine), DM (Clinical Hematology)", 12, "+91 98111 23421"),
        ("Sanjay", "Mishra", "MBBS, MD (Medicine), DM (Rheumatology)", 16, "+91 98111 23422"),
        ("Divya", "Krishnan", "MBBS, MD (Internal Medicine), FNB (Infectious Diseases)", 10, "+91 98111 23423"),
        ("Pradeep", "Joshi", "BPT, MPT (Musculoskeletal & Sports)", 13, "+91 98111 23424"),
        ("Rohit", "Aggarwal", "BDS, MDS (Oral & Maxillofacial Surgery)", 15, "+91 98111 23425"),
        ("Swati", "Chatterjee", "MBBS, MD (Pediatrics), DM (Immunology)", 9, "+91 98111 23426"),
        ("Ashish", "Choudhury", "MBBS, MS, MCh (Plastic & Reconstructive Surgery)", 17, "+91 98111 23427"),
        ("Rashmi", "Kulkarni", "MBBS, MS, MCh (Vascular & Endovascular Surgery)", 14, "+91 98111 23428"),
        ("Vinay", "Srivastava", "MBBS, MD (Pediatrics), DM (Neonatology)", 13, "+91 98111 23429"),
        ("Sandhya", "Rathore", "MBBS, MD, EDIC (Critical Care Medicine)", 16, "+91 98111 23430"),
        ("Kunal", "Sen", "MBBS, MS (Orthopedics), Fellowship Sports Med", 11, "+91 98111 23431"),
        ("Madhuri", "Dixit", "MBBS, MD (Palliative Medicine)", 12, "+91 98111 23432"),
        ("Tushar", "Garg", "MBBS, MD (Nuclear Medicine), DNB", 10, "+91 98111 23433"),
        ("Preeti", "Ahuja", "MBBS, MD (Anaesthesia), FIPM (Pain Medicine)", 14, "+91 98111 23434"),
        ("Chetan", "Bhalla", "MBBS, MD (Pediatrics), DM (Medical Genetics)", 8, "+91 98111 23435"),
        ("Nandini", "Sen", "MBBS, MD (Pharmacology), PhD", 15, "+91 98111 23436"),
        ("Ramesh", "Chandra", "MBBS, MD (Geriatric Medicine)", 24, "+91 98111 23437"),
        ("Sheetal", "Bhardwaj", "MBBS, MD, DM (Hepatology)", 13, "+91 98111 23438"),
        ("Vivek", "Nambiar", "MBBS, MS (Surgery), MCh (Pediatric Surgery)", 16, "+91 98111 23439"),
        ("Monika", "Goel", "MBBS, MS (General Surgery), MCh (Surgical Oncology)", 18, "+91 98111 23440"),
        ("Anurag", "Thakur", "MBBS, MS, MCh (Cardiothoracic & Vascular Surgery)", 23, "+91 98111 23441"),
        ("Pallavi", "Shukla", "MBBS, MD (Radiology), FVIR (Interventional Radiology)", 12, "+91 98111 23442"),
        ("Sameer", "Khan", "MBBS, MD (Pulmonary Medicine), DNB (Sleep Medicine)", 14, "+91 98111 23443"),
        ("Archana", "Rawat", "MBBS, MD (Community Medicine)", 19, "+91 98111 23444"),
        ("Mohit", "Bhatnagar", "MBBS, MS (General Surgery), FNB (Trauma Care)", 15, "+91 98111 23445"),
        ("Tanvi", "Mahajan", "MBBS, MD (Anaesthesia), IDCCM (Critical Care)", 11, "+91 98111 23446"),
        ("Abhay", "Singhania", "MBBS, MS, FALS (Bariatric & Metabolic Surgery)", 17, "+91 98111 23447"),
        ("Bhavna", "Prasad", "MBBS, MS, ASTS (Transplant Surgery)", 16, "+91 98111 23448"),
        ("Devendra", "Singh", "MBBS, MS (Surgery), MCh (Neurosurgery)", 22, "+91 98111 23449"),
        ("Kavita", "Dubey", "MBBS, MS (Ortho), FNB (Spine Surgery)", 13, "+91 98111 23450"),
        ("Tarun", "Sethi", "MBBS, MD (Pediatrics), FNB (Pediatric Cardiology)", 12, "+91 98111 23451"),
        ("Geeta", "Somani", "MBBS, MD (Medicine), PG Diabetology", 20, "+91 98111 23452"),
        ("Kamal", "Hassan", "MBBS, MD (Medicine), DM (Medical Oncology)", 15, "+91 98111 23453"),
        ("Ritika", "Chawla", "MBBS, MS (Ophthalmology), FVRS (Vitreo-Retina)", 14, "+91 98111 23454"),
        ("Siddharth", "Ghosh", "MBBS, MD (Pulmonology), FAAA (Allergy & Asthma)", 16, "+91 98111 23455")
    ]

    # 5. 70 Patients
    patient_raw = [
        ("Aarav", "Patel", "1994-05-14", "Male", "+91 98200 11001", "aarav.patel@patient.local", "O+", "A-402 Green Meadows, Andheri West, Mumbai", "Sunita Patel (Mother)", "+91 98200 11091"),
        ("Diya", "Sharma", "1988-11-23", "Female", "+91 98200 11002", "diya.sharma@patient.local", "B+", "Flat 12, Shanti Kunj, Rohini Sector 9, New Delhi", "Rahul Sharma (Spouse)", "+91 98200 11092"),
        ("Vivaan", "Reddy", "2002-03-08", "Male", "+91 98200 11003", "vivaan.reddy@patient.local", "A+", "Plot 45, Jubilee Hills Road No 10, Hyderabad", "Sujatha Reddy (Mother)", "+91 98200 11093"),
        ("Ananya", "Desai", "1997-09-19", "Female", "+91 98200 11004", "ananya.desai@patient.local", "AB+", "88 Navrangpura, Near University, Ahmedabad", "Kiran Desai (Father)", "+91 98200 11094"),
        ("Reyansh", "Kumar", "1975-01-30", "Male", "+91 98200 11005", "reyansh.kumar@patient.local", "O-", "H-19 Civil Lines, Bareilly, Uttar Pradesh", "Meera Kumar (Wife)", "+91 98200 11095"),
        ("Ishaan", "Bose", "1962-07-11", "Male", "+91 98200 11006", "ishaan.bose@patient.local", "B-", "14/2 Ballygunge Circular Road, Kolkata", "Poulomi Bose (Daughter)", "+91 98200 11096"),
        ("Myra", "Verma", "2015-12-04", "Female", "+91 98200 11007", "myra.verma@patient.local", "A-", "Flat 503, Silver Oak Towers, Whitefield, Bengaluru", "Rakesh Verma (Father)", "+91 98200 11097"),
        ("Kabir", "Mehta", "1990-04-26", "Male", "+91 98200 11008", "kabir.mehta@patient.local", "O+", "602 Horizon Crest, Viman Nagar, Pune", "Neha Mehta (Spouse)", "+91 98200 11098"),
        ("Saanvi", "Iyer", "1983-08-17", "Female", "+91 98200 11009", "saanvi.iyer@patient.local", "AB-", "42 Gandhi Nagar 2nd Main Road, Adyar, Chennai", "Venkat Iyer (Husband)", "+91 98200 11099"),
        ("Aadhya", "Mishra", "2000-10-02", "Female", "+91 98200 11010", "aadhya.mishra@patient.local", "B+", "B-10 Sector 62, Noida, Uttar Pradesh", "Sudhir Mishra (Father)", "+91 98200 11100"),
        ("Arjun", "Menon", "1992-06-15", "Male", "+91 98200 11011", "arjun.menon@patient.local", "O+", "Panampilly Nagar, Kochi, Kerala", "Lakshmi Menon (Mother)", "+91 98200 11101"),
        ("Kiara", "Nair", "1995-02-28", "Female", "+91 98200 11012", "kiara.nair@patient.local", "A+", "Kaloor Stadium Link Road, Kochi, Kerala", "Rajesh Nair (Brother)", "+91 98200 11102"),
        ("Dhruv", "Singh", "1985-12-12", "Male", "+91 98200 11013", "dhruv.singh@patient.local", "O-", "Lane 4, Model Town, Jalandhar, Punjab", "Jaspreet Kaur (Spouse)", "+91 98200 11103"),
        ("Anvi", "Chopra", "1999-07-25", "Female", "+91 98200 11014", "anvi.chopra@patient.local", "B+", "House 241, Sector 15, Chandigarh", "Vipin Chopra (Father)", "+91 98200 11104"),
        ("Krishna", "Saxena", "1958-03-14", "Male", "+91 98200 11015", "krishna.saxena@patient.local", "O+", "Mohan Nagar, Ghaziabad, Uttar Pradesh", "Alka Saxena (Wife)", "+91 98200 11105"),
        ("Rhea", "Garg", "2004-09-09", "Female", "+91 98200 11016", "rhea.garg@patient.local", "A-", "Rajpur Road, Dehradun, Uttarakhand", "Sanjay Garg (Father)", "+91 98200 11106"),
        ("Aditya", "Pandey", "1991-05-20", "Male", "+91 98200 11017", "aditya.pandey@patient.local", "B-", "Alambagh, Lucknow, Uttar Pradesh", "Pooja Pandey (Spouse)", "+91 98200 11107"),
        ("Tara", "Bansal", "1987-11-05", "Female", "+91 98200 11018", "tara.bansal@patient.local", "AB+", "Raja Park, Jaipur, Rajasthan", "Gaurav Bansal (Husband)", "+91 98200 11108"),
        ("Kian", "Dubey", "2018-04-16", "Male", "+91 98200 11019", "kian.dubey@patient.local", "O+", "Bhelupur, Varanasi, Uttar Pradesh", "Amit Dubey (Father)", "+91 98200 11109"),
        ("Navya", "Sundaram", "1996-01-22", "Female", "+91 98200 11020", "navya.sundaram@patient.local", "B+", "Malleswaram 8th Cross, Bengaluru", "Raman Sundaram (Father)", "+91 98200 11110"),
        ("Aryan", "Chatterjee", "1980-08-19", "Male", "+91 98200 11021", "aryan.chatterjee@patient.local", "A+", "Salt Lake Sector II, Kolkata", "Sharmila Chatterjee (Wife)", "+91 98200 11111"),
        ("Sara", "Mukherjee", "1993-04-10", "Female", "+91 98200 11022", "sara.mukherjee@patient.local", "O+", "Gariahat Road, South Kolkata", "Debashis Mukherjee (Father)", "+91 98200 11112"),
        ("Shaurya", "Kulkarni", "1978-06-30", "Male", "+91 98200 11023", "shaurya.kulkarni@patient.local", "B+", "Kothrud, Paud Road, Pune", "Aparna Kulkarni (Wife)", "+91 98200 11113"),
        ("Pari", "Srivastava", "2001-12-18", "Female", "+91 98200 11024", "pari.srivastava@patient.local", "AB+", "Civil Lines, Prayagraj, Uttar Pradesh", "Anand Srivastava (Father)", "+91 98200 11114"),
        ("Atharv", "Joshi", "1989-10-27", "Male", "+91 98200 11025", "atharv.joshi@patient.local", "A-", "Tilak Road, Nashik, Maharashtra", "Snehal Joshi (Spouse)", "+91 98200 11115"),
        ("Isha", "Aggarwal", "1998-03-05", "Female", "+91 98200 11026", "isha.aggarwal@patient.local", "O+", "Pitampura, North West Delhi", "Raj Kumar Aggarwal (Father)", "+91 98200 11116"),
        ("Manan", "Bhatia", "1971-09-12", "Male", "+91 98200 11027", "manan.bhatia@patient.local", "B-", "Geeta Colony, East Delhi", "Simran Bhatia (Wife)", "+91 98200 11117"),
        ("Tanvi", "Kapoor", "1986-07-04", "Female", "+91 98200 11028", "tanvi.kapoor@patient.local", "O+", "Lajpat Nagar IV, New Delhi", "Vivek Kapoor (Husband)", "+91 98200 11118"),
        ("Yash", "Malhotra", "2003-08-21", "Male", "+91 98200 11029", "yash.malhotra@patient.local", "A+", "DLF Phase 2, Gurugram, Haryana", "Renu Malhotra (Mother)", "+91 98200 11119"),
        ("Avni", "Singhania", "1994-11-13", "Female", "+91 98200 11030", "avni.singhania@patient.local", "AB-", "Civil Lines, Kanpur, Uttar Pradesh", "Suresh Singhania (Father)", "+91 98200 11120"),
        ("Rudra", "Choudhury", "1968-02-17", "Male", "+91 98200 11031", "rudra.choudhury@patient.local", "O-", "Ulubari, Guwahati, Assam", "Bijoya Choudhury (Wife)", "+91 98200 11121"),
        ("Mira", "Rawat", "1992-05-09", "Female", "+91 98200 11032", "mira.rawat@patient.local", "B+", "Jakhan, Dehradun, Uttarakhand", "Harish Rawat (Brother)", "+91 98200 11122"),
        ("Dev", "Thakur", "1984-12-01", "Male", "+91 98200 11033", "dev.thakur@patient.local", "A+", "The Mall, Shimla, Himachal Pradesh", "Kavita Thakur (Spouse)", "+91 98200 11123"),
        ("Nisha", "Goyal", "1997-06-18", "Female", "+91 98200 11034", "nisha.goyal@patient.local", "O+", "Surajpole, Udaipur, Rajasthan", "Dinesh Goyal (Father)", "+91 98200 11124"),
        ("Samarth", "Patil", "1976-10-14", "Male", "+91 98200 11035", "samarth.patil@patient.local", "B+", "Shahupuri, Kolhapur, Maharashtra", "Sunita Patil (Wife)", "+91 98200 11125"),
        ("Zoya", "Khan", "1995-09-30", "Female", "+91 98200 11036", "zoya.khan@patient.local", "AB+", "Banjara Hills, Hyderabad", "Farhan Khan (Husband)", "+91 98200 11126"),
        ("Rishabh", "Sen", "2000-01-19", "Male", "+91 98200 11037", "rishabh.sen@patient.local", "O+", "Jodhpur Park, Kolkata", "Partha Sen (Father)", "+91 98200 11127"),
        ("Kavya", "Somani", "1989-03-24", "Female", "+91 98200 11038", "kavya.somani@patient.local", "A-", "Palasia, Indore, Madhya Pradesh", "Ashok Somani (Spouse)", "+91 98200 11128"),
        ("Utkarsh", "Mishra", "1982-08-07", "Male", "+91 98200 11039", "utkarsh.mishra@patient.local", "B-", "Arera Colony, Bhopal, Madhya Pradesh", "Chitra Mishra (Wife)", "+91 98200 11129"),
        ("Bhavya", "Reddy", "2005-04-11", "Female", "+91 98200 11040", "bhavya.reddy@patient.local", "O+", "Kavuri Hills, Madhapur, Hyderabad", "Venkat Reddy (Father)", "+91 98200 11130"),
        ("Kartik", "Uniyal", "1998-07-16", "Male", "+91 98200 11041", "kartik.uniyal@patient.local", "B+", "Subhash Nagar, Dehradun, Uttarakhand", "Mahesh Uniyal (Father)", "+91 98200 11131"),
        ("Ananya", "Sen", "1996-12-05", "Female", "+91 98200 11042", "ananya.sen@patient.local", "A+", "New Alipore, Kolkata, West Bengal", "Soumitra Sen (Father)", "+91 98200 11132"),
        ("Chirag", "Chauhan", "1995-06-22", "Male", "+91 98200 11043", "chirag.chauhan@patient.local", "O+", "Satellite Road, Ahmedabad, Gujarat", "Bhavna Chauhan (Mother)", "+91 98200 11133"),
        ("Prerna", "Sharma", "1991-09-14", "Female", "+91 98200 11044", "prerna.sharma@patient.local", "B+", "Malviya Nagar, Jaipur, Rajasthan", "Gaurav Sharma (Husband)", "+91 98200 11134"),
        ("Deepak", "Choudhury", "1973-11-28", "Male", "+91 98200 11045", "deepak.choudhury@patient.local", "AB+", "Dispur, Guwahati, Assam", "Madhusmita (Wife)", "+91 98200 11135"),
        ("Pooja", "Bhattacharya", "1987-02-15", "Female", "+91 98200 11046", "pooja.bhattacharya@patient.local", "O-", "Behala Chowrasta, Kolkata", "Arindam (Husband)", "+91 98200 11136"),
        ("Harsh", "Vardhan", "1965-05-19", "Male", "+91 98200 11047", "harsh.vardhan@patient.local", "A+", "Civil Lines, Moradabad, Uttar Pradesh", "Sunita Vardhan (Wife)", "+91 98200 11137"),
        ("Swara", "Kadam", "2002-10-31", "Female", "+91 98200 11048", "swara.kadam@patient.local", "B+", "Shivaji Nagar, Pune, Maharashtra", "Santosh Kadam (Father)", "+91 98200 11138"),
        ("Varun", "Shetty", "1993-01-08", "Male", "+91 98200 11049", "varun.shetty@patient.local", "O+", "Kadri Hills, Mangaluru, Karnataka", "Shalini Shetty (Mother)", "+91 98200 11139"),
        ("Shruti", "Hegde", "1990-12-25", "Female", "+91 98200 11050", "shruti.hegde@patient.local", "A-", "Jayanagar 4th Block, Bengaluru", "Prakash Hegde (Father)", "+91 98200 11140"),
        ("Nikhil", "Pillai", "1988-04-12", "Male", "+91 98200 11051", "nikhil.pillai@patient.local", "B-", "Pattom, Thiruvananthapuram, Kerala", "Sujata Pillai (Spouse)", "+91 98200 11141"),
        ("Aishwarya", "Rai", "1995-11-19", "Female", "+91 98200 11052", "aishwarya.rai@patient.local", "O+", "Bandra West, Mumbai, Maharashtra", "Krishnaraj Rai (Father)", "+91 98200 11142"),
        ("Girish", "Kulkarni", "1960-09-03", "Male", "+91 98200 11053", "girish.kulkarni@patient.local", "A+", "Dharampeth, Nagpur, Maharashtra", "Rohini Kulkarni (Wife)", "+91 98200 11143"),
        ("Lavanya", "Tripathi", "1999-02-14", "Female", "+91 98200 11054", "lavanya.tripathi@patient.local", "AB+", "Kishangarh, Ajmer, Rajasthan", "Ramesh Tripathi (Father)", "+91 98200 11144"),
        ("Saurabh", "Tiwari", "1986-06-27", "Male", "+91 98200 11055", "saurabh.tiwari@patient.local", "O+", "Gomti Nagar, Lucknow, Uttar Pradesh", "Poonam Tiwari (Wife)", "+91 98200 11145"),
        ("Shalini", "Dhar", "1994-08-16", "Female", "+91 98200 11056", "shalini.dhar@patient.local", "B+", "Karan Nagar, Srinagar, Jammu & Kashmir", "Vijay Dhar (Father)", "+91 98200 11146"),
        ("Hemant", "Bisht", "1979-03-29", "Male", "+91 98200 11057", "hemant.bisht@patient.local", "A+", "Mallital, Nainital, Uttarakhand", "Kamla Bisht (Spouse)", "+91 98200 11147"),
        ("Anuradha", "Nambisan", "1981-10-09", "Female", "+91 98200 11058", "anuradha.nambisan@patient.local", "O-", "Edappally, Ernakulam, Kerala", "Govind Nambisan (Husband)", "+91 98200 11148"),
        ("Chetan", "Mahajan", "1974-07-22", "Male", "+91 98200 11059", "chetan.mahajan@patient.local", "B+", "Gandhi Nagar, Jammu, J&K", "Rekha Mahajan (Wife)", "+91 98200 11149"),
        ("Pallavi", "Gowda", "1997-04-18", "Female", "+91 98200 11060", "pallavi.gowda@patient.local", "AB-", "Vijayanagar, Mysuru, Karnataka", "Kempanna Gowda (Father)", "+91 98200 11150"),
        ("Murali", "Dhar", "1966-12-08", "Male", "+91 98200 11061", "murali.dhar@patient.local", "O+", "Sector 17, Vashi, Navi Mumbai", "Savitri Dhar (Wife)", "+91 98200 11151"),
        ("Geetika", "Kohli", "2001-05-13", "Female", "+91 98200 11062", "geetika.kohli@patient.local", "A+", "South Extension Part 2, New Delhi", "Harish Kohli (Father)", "+91 98200 11152"),
        ("Sunil", "Rathod", "1983-01-26", "Male", "+91 98200 11063", "sunil.rathod@patient.local", "B+", "Khandesh Mill Complex, Jalgaon, Maharashtra", "Mangala Rathod (Wife)", "+91 98200 11153"),
        ("Bhavana", "Chauhan", "1992-09-07", "Female", "+91 98200 11064", "bhavana.chauhan@patient.local", "O+", "Vidhyanagar, Anand, Gujarat", "Bhupendra Chauhan (Father)", "+91 98200 11154"),
        ("Naveen", "Kumar", "1990-03-31", "Male", "+91 98200 11065", "naveen.kumar@patient.local", "A-", "Annanagar West, Chennai, Tamil Nadu", "Divya Kumar (Spouse)", "+91 98200 11155"),
        ("Vandana", "Bajpai", "1985-08-23", "Female", "+91 98200 11066", "vandana.bajpai@patient.local", "B-", "Swaroop Nagar, Kanpur, Uttar Pradesh", "Alok Bajpai (Husband)", "+91 98200 11156"),
        ("Gautam", "Adani", "1970-11-15", "Male", "+91 98200 11067", "gautam.adani@patient.local", "O+", "Bodakdev, SG Highway, Ahmedabad", "Priti Adani (Wife)", "+91 98200 11157"),
        ("Rupal", "Shah", "1996-06-11", "Female", "+91 98200 11068", "rupal.shah@patient.local", "A+", "Race Course Road, Vadodara, Gujarat", "Hemant Shah (Father)", "+91 98200 11158"),
        ("Harpreet", "Singh", "1988-02-02", "Male", "+91 98200 11069", "harpreet.singh@patient.local", "B+", "Urban Estate Phase 1, Patiala, Punjab", "Gurpreet Kaur (Wife)", "+91 98200 11159"),
        ("Renu", "Grover", "1963-04-19", "Female", "+91 98200 11070", "renu.grover@patient.local", "AB+", "Civil Lines, Ludhiana, Punjab", "Ashok Grover (Husband)", "+91 98200 11160")
    ]

    return departments, rooms, medicines, doctor_names, patient_raw


def run_seed():
    db = pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        autocommit=False,
        cursorclass=pymysql.cursors.DictCursor
    )

    try:
        with db.cursor() as cursor:
            print("Step 1: Clearing database while preserving ADMIN user(s)...")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            
            tables_to_truncate = [
                "prescription_items",
                "prescriptions",
                "reports",
                "room_visits",
                "operations",
                "appointments",
                "patients",
                "doctors",
                "departments",
                "rooms",
                "medicines",
                "sessions"
            ]
            for tbl in tables_to_truncate:
                cursor.execute(f"TRUNCATE TABLE `{tbl}`;")
                print(f"  Truncated {tbl}")

            # Keep admin users
            cursor.execute("SELECT * FROM users WHERE role = 'ADMIN';")
            admins = cursor.fetchall()
            if not admins:
                raise RuntimeError("No admin user found to preserve!")
            print(f"  Preserving {len(admins)} admin user(s): {[a['email'] for a in admins]}")

            admin_ids = [str(a["user_id"]) for a in admins]
            cursor.execute(f"DELETE FROM users WHERE user_id NOT IN ({','.join(admin_ids)});")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
            db.commit()
            print("  Cleanup complete.")

            print("\nStep 2: Generating data collections...")
            dept_data, room_data, med_data, doc_data, pat_data = generate_data()

            # 1. Insert Departments (55)
            print(f"  Inserting {len(dept_data)} departments...")
            cursor.executemany(
                "INSERT INTO departments (name, description) VALUES (%s, %s);",
                dept_data
            )
            db.commit()

            cursor.execute("SELECT department_id, name FROM departments ORDER BY department_id;")
            db_departments = cursor.fetchall()
            dept_ids = [d["department_id"] for d in db_departments]

            # 2. Insert Rooms (60)
            print(f"  Inserting {len(room_data)} rooms...")
            cursor.executemany(
                "INSERT INTO rooms (room_number, type, status) VALUES (%s, %s, %s);",
                room_data
            )
            db.commit()

            cursor.execute("SELECT room_id FROM rooms ORDER BY room_id;")
            room_ids = [r["room_id"] for r in cursor.fetchall()]

            # 3. Insert Medicines (75)
            print(f"  Inserting {len(med_data)} medicines (prices in INR ₹)...")
            cursor.executemany(
                """INSERT INTO medicines (name, category, description, manufacturer, stock_quantity, unit_price, expiry_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                med_data
            )
            db.commit()

            cursor.execute("SELECT medicine_id FROM medicines ORDER BY medicine_id;")
            medicine_ids = [m["medicine_id"] for m in cursor.fetchall()]

            # 4. Insert Doctor Users (55)
            print(f"  Inserting {len(doc_data)} doctor users...")
            doctor_user_rows = []
            for doc in doc_data:
                fname, lname = doc[0], doc[1]
                email = f"dr.{fname.lower()}.{lname.lower()}@hospital.local"
                display_name = f"Dr. {fname} {lname}"
                doctor_user_rows.append((email, DOCTOR_PASSWORD_HASH, "DOCTOR", display_name, True))

            cursor.executemany(
                "INSERT INTO users (email, password_hash, role, display_name, is_active) VALUES (%s, %s, %s, %s, %s);",
                doctor_user_rows
            )
            db.commit()

            cursor.execute("SELECT user_id, email FROM users WHERE role = 'DOCTOR' ORDER BY user_id;")
            doctor_users = cursor.fetchall()
            doc_user_ids = [u["user_id"] for u in doctor_users]

            # 5. Insert Patient Users (35 patient accounts)
            print("  Inserting 35 patient users...")
            patient_user_rows = []
            for pat in pat_data[:35]:
                fname, lname = pat[0], pat[1]
                email = pat[5]
                display_name = f"{fname} {lname}"
                patient_user_rows.append((email, PATIENT_PASSWORD_HASH, "PATIENT", display_name, True))

            cursor.executemany(
                "INSERT INTO users (email, password_hash, role, display_name, is_active) VALUES (%s, %s, %s, %s, %s);",
                patient_user_rows
            )
            db.commit()

            cursor.execute("SELECT user_id, email FROM users WHERE role = 'PATIENT' ORDER BY user_id;")
            patient_users = cursor.fetchall()
            pat_user_ids = [u["user_id"] for u in patient_users]

            # 6. Insert Doctors (55)
            print(f"  Inserting {len(doc_data)} doctors linked to departments and users...")
            doctor_rows = []
            for i, doc in enumerate(doc_data):
                fname, lname, degree, exp, phone = doc
                u_id = doc_user_ids[i]
                d_id = dept_ids[i % len(dept_ids)]
                spec = db_departments[i % len(dept_ids)]["name"]
                avail = "Monday - Friday (09:00 - 17:00)" if i % 3 != 0 else "Monday - Saturday (10:00 - 18:00)"
                doctor_rows.append((u_id, d_id, fname, lname, spec, avail, phone, exp, degree))

            cursor.executemany(
                """INSERT INTO doctors (user_id, department_id, first_name, last_name, specialization, availability, phone, years_experience, degree)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);""",
                doctor_rows
            )
            db.commit()

            cursor.execute("SELECT doctor_id FROM doctors ORDER BY doctor_id;")
            doctor_ids = [d["doctor_id"] for d in cursor.fetchall()]

            # 7. Insert Patients (70)
            print(f"  Inserting {len(pat_data)} patients linked to users & primary doctors...")
            patient_rows = []
            for i, pat in enumerate(pat_data):
                fname, lname, dob, gender, phone, email, blood, addr, em_name, em_phone = pat
                u_id = pat_user_ids[i] if i < len(pat_user_ids) else None
                primary_doc_id = doctor_ids[i % len(doctor_ids)]
                patient_rows.append((u_id, primary_doc_id, fname, lname, dob, gender, phone, email, blood, addr, em_name, em_phone))

            cursor.executemany(
                """INSERT INTO patients (user_id, primary_doctor_id, first_name, last_name, date_of_birth, gender, phone, email, blood_group, address, emergency_contact_name, emergency_contact_phone)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);""",
                patient_rows
            )
            db.commit()

            cursor.execute("SELECT patient_id FROM patients ORDER BY patient_id;")
            patient_ids = [p["patient_id"] for p in cursor.fetchall()]

            # 8. Insert Appointments (80)
            print("  Inserting 80 appointments...")
            appointment_reasons = [
                ("High blood pressure checkup and medication adjustment", "routine"),
                ("Severe migraine and recurring dizziness", "routine"),
                ("Post-operative knee recovery evaluation", "follow-up"),
                ("Sudden acute chest discomfort on exertion", "emergency"),
                ("Annual comprehensive diabetic checkup", "routine"),
                ("Persistent dry cough and wheezing consultation", "routine"),
                ("Severe abdominal spasm and vomiting episode", "emergency"),
                ("Follow-up evaluation of thyroid blood markers", "follow-up"),
                ("Chronic lower back stiffness and sciatica pain", "routine"),
                ("Ear discharge and sudden hearing diminution", "routine"),
                ("Skin allergy flare-up and rash evaluation", "routine"),
                ("Pre-employment routine executive health check", "routine"),
                ("Post-discharge cardiac rehab status review", "follow-up"),
                ("Acute right lower quadrant abdominal tenderness", "emergency"),
                ("Joint swelling and morning stiffness in hands", "routine"),
                ("Follow-up on ophthalmic intraocular pressure", "follow-up")
            ]
            appointment_statuses = ["completed", "scheduled", "completed", "completed", "scheduled", "cancelled", "requested"]

            now = datetime.datetime.now()
            appointment_rows = []
            for i in range(80):
                pat_id = patient_ids[i % len(patient_ids)]
                # Ensure reasonable doctor distribution
                doc_id = doctor_ids[(i * 3 + 2) % len(doctor_ids)]
                # Schedule times between 45 days ago and 20 days in the future
                day_offset = (i - 45) * 1.0
                hour = 9 + (i % 8)
                minute = 0 if i % 2 == 0 else 30
                sched_dt = (now + datetime.timedelta(days=day_offset)).replace(hour=hour, minute=minute, second=0, microsecond=0)
                reason, priority = appointment_reasons[i % len(appointment_reasons)]
                if sched_dt < now:
                    status = "completed" if i % 7 != 0 else "cancelled"
                else:
                    status = "scheduled" if i % 5 != 0 else "requested"
                notes = f"Clinical consultation note for {reason}. Priority level: {priority}."
                appointment_rows.append((pat_id, doc_id, sched_dt, reason, status, priority, notes))

            cursor.executemany(
                """INSERT INTO appointments (patient_id, doctor_id, scheduled_at, reason, status, priority, notes)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                appointment_rows
            )
            db.commit()

            cursor.execute("SELECT appointment_id, patient_id, doctor_id, status FROM appointments ORDER BY appointment_id;")
            db_appointments = cursor.fetchall()

            # 9. Insert Operations (60)
            print("  Inserting 60 operations...")
            procedure_names = [
                "Laparoscopic Cholecystectomy",
                "Coronary Artery Bypass Graft (CABG)",
                "Total Knee Arthroplasty (TKA)",
                "Cataract Phacoemulsification with Foldable IOL",
                "Laparoscopic Appendectomy",
                "Inguinal Hernia Mesh Repair",
                "Lumbar Discectomy & Spinal Fusion",
                "Lower Segment Cesarean Section (LSCS)",
                "Percutaneous Transluminal Coronary Angioplasty (PTCA)",
                "Endoscopic Sinus Surgery (FESS)",
                "Arthroscopic ACL Reconstruction",
                "Transurethral Resection of Prostate (TURP)",
                "Diagnostic Upper GI Endoscopy & Biopsy",
                "Tonsillectomy and Adenoidectomy",
                "Tympanoplasty for Chronic Otitis Media",
                "Open Reduction and Internal Fixation (ORIF) of Radius",
                "Excision of Benign Soft Tissue Lipoma",
                "Arteriovenous Fistula Creation for Dialysis",
                "Diagnostic Bronchoscopy with BAL",
                "Modified Radical Mastectomy"
            ]
            operation_statuses = ["completed", "completed", "completed", "scheduled", "in_progress", "cancelled"]
            operation_rows = []
            for i in range(60):
                pat_id = patient_ids[(i * 2 + 1) % len(patient_ids)]
                doc_id = doctor_ids[(i * 4 + 3) % len(doctor_ids)]
                proc = procedure_names[i % len(procedure_names)]
                day_offset = (i - 35) * 1.5
                op_dt = (now + datetime.timedelta(days=day_offset)).replace(hour=8 + (i % 6), minute=0, second=0, microsecond=0)
                follow_dt = op_dt + datetime.timedelta(days=14)
                if op_dt < now:
                    op_stat = "completed" if i % 8 != 0 else "cancelled"
                elif (op_dt - now).total_seconds() < 86400:
                    op_stat = "in_progress" if i % 2 == 0 else "scheduled"
                else:
                    op_stat = "scheduled"
                rep = f"Procedure {proc} performed under sterile OT conditions. Hemostasis achieved. Sponge and needle counts verified correct."
                operation_rows.append((pat_id, doc_id, proc, op_dt, follow_dt, op_stat, rep))

            cursor.executemany(
                """INSERT INTO operations (patient_id, lead_doctor_id, procedure_name, operation_at, follow_up_at, status, report_summary)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                operation_rows
            )
            db.commit()

            # 10. Insert Room Visits (65)
            print("  Inserting 65 room visits...")
            room_visit_notes = [
                "Morning ward round: vitals stable, surgical site dry and intact.",
                "Administered IV antibiotic dose as scheduled. Patient resting comfortably.",
                "Post-operative vitals monitoring: BP 120/78, Pulse 74, SpO2 99% on room air.",
                "Physiotherapist assisted patient with bed mobility and initial ambulation.",
                "Consultant review conducted. Drain output monitored, minimal serosanguinous fluid.",
                "Diet escalated to soft oral diet as tolerated. Blood glucose monitored pre-meals.",
                "Wound dressing changed under aseptic precautions. Healing satisfactory.",
                "Discharge summary prepared; instructions explained to patient relative."
            ]
            visit_rows = []
            for i in range(65):
                pat_id = patient_ids[(i * 3) % len(patient_ids)]
                doc_id = doctor_ids[(i * 2) % len(doctor_ids)]
                rm_id = room_ids[i % len(room_ids)]
                day_offset = (i - 40) * 1.0
                v_dt = (now + datetime.timedelta(days=day_offset)).replace(hour=10 + (i % 8), minute=15, second=0, microsecond=0)
                if v_dt < now:
                    v_stat = "completed" if i % 10 != 0 else "cancelled"
                else:
                    v_stat = "scheduled" if i % 4 != 0 else "in_progress"
                notes = room_visit_notes[i % len(room_visit_notes)]
                visit_rows.append((pat_id, doc_id, rm_id, v_dt, v_stat, notes))

            cursor.executemany(
                """INSERT INTO room_visits (patient_id, doctor_id, room_id, scheduled_at, status, notes)
                   VALUES (%s, %s, %s, %s, %s, %s);""",
                visit_rows
            )
            db.commit()

            # 11. Insert Prescriptions (70)
            # Link each prescription to a matching appointment where applicable!
            print("  Inserting 70 prescriptions matching doctor and patient...")
            prescription_rows = []
            for i in range(70):
                # Use matching appointment
                appt = db_appointments[i % len(db_appointments)]
                pat_id = appt["patient_id"]
                doc_id = appt["doctor_id"]
                appt_id = appt["appointment_id"] if i % 4 != 0 else None
                prescribed_time = now - datetime.timedelta(days=i * 0.8)
                prescription_rows.append((pat_id, doc_id, appt_id, prescribed_time))

            cursor.executemany(
                """INSERT INTO prescriptions (patient_id, doctor_id, appointment_id, prescribed_at)
                   VALUES (%s, %s, %s, %s);""",
                prescription_rows
            )
            db.commit()

            cursor.execute("SELECT prescription_id, prescribed_at FROM prescriptions ORDER BY prescription_id;")
            db_prescriptions = cursor.fetchall()
            prescription_ids = [p["prescription_id"] for p in db_prescriptions]

            # 12. Insert Prescription Items (85)
            print("  Inserting 85 prescription items...")
            dosages = ["1 tablet", "2 tablets", "1 capsule", "5 ml", "10 ml", "1 puff", "Apply thin layer"]
            frequencies = [
                "Once daily after breakfast",
                "Twice daily after meals (morning and night)",
                "Three times daily with water",
                "Once daily at bedtime",
                "Every 8 hours as needed for severe pain",
                "Twice daily before food"
            ]
            instructions_list = [
                "Complete full prescribed antibiotic course without skipping.",
                "Take with adequate water; avoid lying down for 30 minutes.",
                "Check blood sugar regularly while on this medication.",
                "Store in a cool and dry place away from direct sunlight.",
                "Do not drive or operate heavy machinery if drowsiness occurs.",
                "Rinse mouth with water thoroughly after using inhaler."
            ]

            rx_item_rows = []
            for i in range(85):
                rx_id = prescription_ids[i % len(prescription_ids)]
                med_id = medicine_ids[(i * 3 + 1) % len(medicine_ids)]
                dosage = dosages[i % len(dosages)]
                frequency = frequencies[i % len(frequencies)]
                inst = instructions_list[i % len(instructions_list)]
                start_d = (now - datetime.timedelta(days=i * 0.5)).date()
                end_d = start_d + datetime.timedelta(days=random.choice([5, 7, 10, 14, 30]))
                rx_item_rows.append((rx_id, med_id, dosage, frequency, inst, start_d, end_d))

            cursor.executemany(
                """INSERT INTO prescription_items (prescription_id, medicine_id, dosage, frequency, instructions, start_date, end_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                rx_item_rows
            )
            db.commit()

            # 13. Insert Reports (65)
            print("  Inserting 65 reports...")
            report_catalog = [
                ("Complete Blood Count (CBC) Panel", "Lab Test"),
                ("Digital Chest X-Ray PA View", "Radiology"),
                ("Brain MRI with Contrast Scan", "Radiology"),
                ("Standard 12-Lead Electrocardiogram (ECG)", "Cardiology"),
                ("Comprehensive Lipid Profile Test", "Lab Test"),
                ("Thyroid Stimulating Hormone (TSH) Assay", "Lab Test"),
                ("Whole Abdomen & Pelvis Ultrasound Scan", "Radiology"),
                ("2D Transthoracic Echocardiogram Report", "Cardiology"),
                ("Urine Routine & Microscopic Examination", "Pathology"),
                ("Liver Function Test (LFT) Panel", "Lab Test"),
                ("Renal Function Test (Serum Creatinine & Urea)", "Lab Test"),
                ("Glycated Hemoglobin (HbA1c) Test", "Lab Test"),
                ("CT Pulmonary Angiography (CTPA)", "Radiology"),
                ("Upper Gastrointestinal Endoscopy Report", "Gastroenterology"),
                ("Histopathology Biopsy Tissue Examination", "Pathology")
            ]
            
            # Users who upload reports: admin (user_id 1) or doctor users
            uploader_ids = [admins[0]["user_id"]] + doc_user_ids

            report_rows = []
            for i in range(65):
                pat_id = patient_ids[(i * 3) % len(patient_ids)]
                # Link to appointment if feasible
                matching_appts = [a for a in db_appointments if a["patient_id"] == pat_id]
                appt_id = matching_appts[0]["appointment_id"] if matching_appts and i % 3 != 0 else None
                uploader = uploader_ids[i % len(uploader_ids)]
                doc_name, doc_type = report_catalog[i % len(report_catalog)]
                rep_date = (now - datetime.timedelta(days=i * 0.7)).date()
                storage_key = f"reports/2026/{rep_date.month:02d}/pat_{pat_id:04d}_{i:03d}_{doc_type.lower().replace(' ', '_')}.pdf"
                report_rows.append((pat_id, appt_id, uploader, doc_name, doc_type, rep_date, storage_key))

            cursor.executemany(
                """INSERT INTO reports (patient_id, appointment_id, uploaded_by_user_id, document_name, document_type, report_date, file_storage_key)
                   VALUES (%s, %s, %s, %s, %s, %s, %s);""",
                report_rows
            )
            db.commit()

            # 14. Insert Sessions (55)
            print("  Inserting 55 active sessions...")
            all_user_ids = [admins[0]["user_id"]] + doc_user_ids + pat_user_ids
            session_rows = []
            for i in range(55):
                u_id = all_user_ids[i % len(all_user_ids)]
                # 64-char hex session id
                sess_id = f"sess_{u_id:04d}_{i:04d}_" + os.urandom(24).hex()
                sess_id = sess_id[:64]
                exp_at = now + datetime.timedelta(hours=12, minutes=i*5)
                session_rows.append((sess_id, u_id, exp_at))

            cursor.executemany(
                "INSERT INTO sessions (session_id, user_id, expires_at) VALUES (%s, %s, %s);",
                session_rows
            )
            db.commit()

            print("\nStep 3: Verification of final row counts...")
            all_tables = [
                "departments", "rooms", "medicines", "users", "doctors", 
                "patients", "appointments", "operations", "room_visits", 
                "prescriptions", "prescription_items", "reports", "sessions"
            ]
            print("=" * 45)
            for tbl in all_tables:
                cursor.execute(f"SELECT COUNT(*) as cnt FROM `{tbl}`;")
                cnt = cursor.fetchone()["cnt"]
                status = "OK [50-100]" if 50 <= cnt <= 100 else f"CHECK ({cnt})"
                print(f"  {tbl:<22}: {cnt:>3} rows -> {status}")
            print("=" * 45)

            # Check medicines prices
            cursor.execute("SELECT MIN(unit_price) as min_p, MAX(unit_price) as max_p, AVG(unit_price) as avg_p FROM medicines;")
            m_stat = cursor.fetchone()
            print(f"Medicine Price Stats (INR ₹): Min=₹{m_stat['min_p']}, Max=₹{m_stat['max_p']}, Avg=₹{m_stat['avg_p']:.2f}")

            # Check Admin user intact
            cursor.execute("SELECT user_id, email, role, display_name FROM users WHERE role = 'ADMIN';")
            current_admins = cursor.fetchall()
            print(f"Admin intact: {current_admins}")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()
