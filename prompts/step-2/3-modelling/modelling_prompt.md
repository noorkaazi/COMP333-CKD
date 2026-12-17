I am working on a COMP 333 Data Analytics university project involving chronic kidney disease (CKD) prediction using machine learning. This is a classification task.

## Context & Datasets
UCI original shape: 400 rows and 25 columns
Columns: 'age', 'bp', 'sg', 'al', 'su', 'rbc', 'pc', 'pcc', 'ba', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo', 'pcv', 'wbcc', 'rbcc', 'htn', 'dm', 'cad', 'appet', 'pe', 'ane', 'class'
BD-KDD original shape: 988 rows and 26 columns
Columns: 'sl. no.', 'age', 'bp', 'sg', 'al', 'su', 'rbc', 'pc', 'pcc', 'ba', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo', 'pcv', 'wbcc', 'rbcc', 'htn', 'dm', 'cad', 'appet', 'pe', 'ane', 'class'
Kaggle CKD original shape: 1659 rows and 54 columns
Columns: 'patientid', 'age', 'gender', 'ethnicity', 'socioeconomicstatus', 'educationlevel', 'bmi', 'smoking', 'alcoholconsumption', 'physicalactivity', 'dietquality', 'sleepquality', 'familyhistorykidneydisease', 'familyhistoryhypertension', 'familyhistorydiabetes', 'previousacutekidneyinjury', 'urinarytractinfections', 'systolicbp', 'diastolicbp', 'fastingbloodsugar', 'hba1c', 'serumcreatinine', 'bunlevels', 'gfr', 'proteininurine', 'acr', 'serumelectrolytessodium', 'serumelectrolytespotassium', 'serumelectrolytescalcium', 'serumelectrolytesphosphorus', 'hemoglobinlevels', 'cholesteroltotal', 'cholesterolldl', 'cholesterolhdl', 'cholesteroltriglycerides', 'aceinhibitors', 'diuretics', 'nsaidsuse', 'statins', 'antidiabeticmedications', 'edema', 'fatiguelevels', 'nauseavomiting', 'musclecramps', 'itching', 'qualityoflifescore', 'heavymetalsexposure', 'occupationalexposurechemicals', 'waterquality', 'medicalcheckupsfrequency', 'medicationadherence', 'healthliteracy', 'diagnosis', 'doctorincharge'
In the UCI and MD-KDD datasets, column class is the target column, while in Kaggle CKD, diagnosis is the target column.

## Objective
We are now at the modelling stage of the development of our pipeline. I have attached everything we have done so far, along with every cell’s output. It is supposed to stop at the header 6. Modelling. I want you to write what you would recommend me to write in this section. Here are some more specific guidelines:
Choose a final prepared model family by training CV only
Refit the same pipeline using only the two prior datasets for fair comparison.
Don’t choose settings based on the test results.
