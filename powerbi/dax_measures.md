# Power BI DAX Measures Library & Reference Specification

## 1. Overview & Measure Architecture
This document provides the complete, production-tested Data Analysis Expressions (DAX) formula library for the **India's Public Healthcare Accessibility & Infrastructure Intelligence** Power BI dashboard.

### Core Mathematical & Filtering Rule:
To strictly prevent double-counting across orthogonal facility categories (`Public`, `Private`, `Rural`, `Urban`), all state and district aggregated clinical metrics explicitly filter on:
$$\text{facility\_category} = \text{"Public and Private Facilities OR Rural and Urban Facilities"}$$

It is recommended to create a dedicated empty table named `_Measures` in Power BI Desktop to house all calculated measures for clean model organization.

---

## 2. Base Volume & Data Quality Measures

### 2.1 Total Records
- **DAX Formula**:
  ```dax
  Total Records = 
  COUNTROWS('healthcare_records')
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total number of observation rows loaded in the fact table.
- **Expected Value**: `242,082`

### 2.2 Reported Records
- **DAX Formula**:
  ```dax
  Reported Records = 
  CALCULATE(
      COUNTROWS('healthcare_records'),
      'healthcare_records'[is_reported] = 1
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total number of observations with valid, reported clinical data (`is_reported = 1`).
- **Expected Value**: `239,951`

### 2.3 Reporting Completeness %
- **DAX Formula**:
  ```dax
  Reporting Completeness % = 
  DIVIDE(
      [Reported Records],
      [Total Records],
      0
  )
  ```
- **Format**: Percentage (`0.0%` or `0.00%`)
- **Description**: Ratio of submitted indicators to total scheduled indicator observations.
- **Expected Value**: `99.12%`

### 2.4 District Count
- **DAX Formula**:
  ```dax
  District Count = 
  DISTINCTCOUNT('healthcare_records'[district])
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Number of unique administrative districts in the current filter context.
- **Expected Value**: `23`

### 2.5 Total Service Volume
- **DAX Formula**:
  ```dax
  Total Service Volume = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total cumulative count of all clinical encounters and procedures state-wide.

---

## 3. Maternal Health Key Performance Indicators

### 3.1 Total Institutional Deliveries
- **DAX Formula**:
  ```dax
  Total Institutional Deliveries = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Number of Institutional Deliveries conducted (Including C-Sections)",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total hospital and health facility births (public and private combined).
- **Expected Value**: `~5,558,074` cumulative births (2015-16 to 2021-22).

### 3.2 Total C-Sections
- **DAX Formula**:
  ```dax
  Total C-Sections = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Total C -Section deliveries performed",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total surgical caesarean sections performed.
- **Expected Value**: `~1,992,392` cumulative C-sections.

### 3.3 C-Section Rate %
- **DAX Formula**:
  ```dax
  C-Section Rate % = 
  DIVIDE(
      [Total C-Sections],
      [Total Institutional Deliveries],
      BLANK()
  )
  ```
- **Format**: Percentage (`0.00%`)
- **Mathematical Formula**:
  $$\text{C-Section Rate} = \frac{\sum \text{Total C-Section Deliveries}}{\sum \text{Total Institutional Deliveries}} \times 100$$
- **Description**: Proportion of hospital births delivered via surgical intervention.
- **Expected Value**: Statewide 7-year average of `35.85%` (WHO benchmark is 10.0% – 15.0%).

### 3.4 Total ANC Registrations
- **DAX Formula**:
  ```dax
  Total ANC Registrations = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Total number of pregnant women registered for ANC",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total pregnant women registered for antenatal care.

### 3.5 Early ANC Registrations
- **DAX Formula**:
  ```dax
  Early ANC Registrations = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Out of the total ANC registered, number registered within 1st trimester (within 12 weeks)",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Pregnant women registered within the first 12 weeks of gestation.

### 3.6 Early ANC Rate %
- **DAX Formula**:
  ```dax
  Early ANC Rate % = 
  DIVIDE(
      [Early ANC Registrations],
      [Total ANC Registrations],
      BLANK()
  )
  ```
- **Format**: Percentage (`0.00%`)
- **Mathematical Formula**:
  $$\text{Early ANC Rate} = \frac{\sum \text{1st Trimester ANC Registrations}}{\sum \text{Total ANC Registrations}} \times 100$$
- **Description**: Primary healthcare outreach indicator reflecting timely pregnancy registration.
- **Expected Value**: Statewide 7-year average of `87.94%`.

### 3.7 Delivery Capture Rate %
- **DAX Formula**:
  ```dax
  Delivery Capture Rate % = 
  DIVIDE(
      [Total Institutional Deliveries],
      [Total ANC Registrations],
      BLANK()
  )
  ```
- **Format**: Percentage (`0.00%`)
- **Description**: Proportion of women registered for ANC who delivered in a healthcare institution.
- **Expected Value**: Statewide 7-year average of `77.12%`.

---

## 4. Child Health & Neonatal Measures

### 4.1 Newborns Weighed
- **DAX Formula**:
  ```dax
  Newborns Weighed = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Number of newborns weighed at birth",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total live births weighed immediately following birth.

### 4.2 LBW Count
- **DAX Formula**:
  ```dax
  LBW Count = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Number of newborns having weight less than 2.5 kg",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Count of newborns born weighing less than 2,500 grams (2.5 kg).

### 4.3 Low Birth Weight Rate %
- **DAX Formula**:
  ```dax
  Low Birth Weight Rate % = 
  DIVIDE(
      [LBW Count],
      [Newborns Weighed],
      BLANK()
  )
  ```
- **Format**: Percentage (`0.00%`)
- **Mathematical Formula**:
  $$\text{LBW Rate} = \frac{\sum \text{Newborns with Weight } < 2.5\text{ kg}}{\sum \text{Total Newborns Weighed}} \times 100$$
- **Description**: Critical proxy for maternal nutrition, prenatal care, and gestational maturity.
- **Expected Value**: Statewide 7-year average of `22.14%`.

### 4.4 BCG Birth Doses
- **DAX Formula**:
  ```dax
  BCG Birth Doses = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Child immunisation - BCG",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Bacille Calmette-Guérin vaccines administered at birth.

### 4.5 OPV 0 Birth Doses
- **DAX Formula**:
  ```dax
  OPV 0 Birth Doses = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[indicator] = "Child immunisation - OPV 0 (Birth Dose)",
      'healthcare_records'[facility_category] = "Public and Private Facilities OR Rural and Urban Facilities"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Oral Polio Vaccine birth doses administered within 14 days of birth.

---

## 5. Facility Tier Breakdown Measures (Orthogonal Dimensions)

### 5.1 Public Facility Volume
- **DAX Formula**:
  ```dax
  Public Facility Volume = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[facility_category] = "Public"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total clinical volume reported by government healthcare facilities.

### 5.2 Private Facility Volume
- **DAX Formula**:
  ```dax
  Private Facility Volume = 
  CALCULATE(
      SUM('healthcare_records'[value]),
      'healthcare_records'[facility_category] = "Private"
  )
  ```
- **Format**: Whole Number (`#,##0`)
- **Description**: Total clinical volume reported by registered private healthcare institutions.

### 5.3 Public Facility Share %
- **DAX Formula**:
  ```dax
  Public Facility Share % = 
  VAR PubVol = [Public Facility Volume]
  VAR PvtVol = [Private Facility Volume]
  RETURN
  DIVIDE(
      PubVol,
      PubVol + PvtVol,
      BLANK()
  )
  ```
- **Format**: Percentage (`0.0%`)
- **Description**: Proportion of total ownership-dimension services delivered through public healthcare.
- **Expected Value**: Statewide average of `~98.4%`.

### 5.4 Rural Facility Share %
- **DAX Formula**:
  ```dax
  Rural Facility Share % = 
  VAR RuralVol = CALCULATE(SUM('healthcare_records'[value]), 'healthcare_records'[facility_category] = "Rural")
  VAR UrbanVol = CALCULATE(SUM('healthcare_records'[value]), 'healthcare_records'[facility_category] = "Urban")
  RETURN
  DIVIDE(
      RuralVol,
      RuralVol + UrbanVol,
      BLANK()
  )
  ```
- **Format**: Percentage (`0.0%`)
- **Description**: Proportion of geographic-dimension services delivered in rural jurisdictions.
- **Expected Value**: Statewide average of `~78.9%`.

---

## 6. Time-Intelligence & Growth Measures

### 6.1 Total Deliveries (Previous Fiscal Year)
- **DAX Formula**:
  ```dax
  Deliveries Previous Year = 
  VAR CurrentYear = SELECTEDVALUE('dim_fiscal_year'[fiscal_year])
  VAR PrevYear = 
      CALCULATE(
          MAX('dim_fiscal_year'[fiscal_year]),
          FILTER(
              ALL('dim_fiscal_year'),
              'dim_fiscal_year'[fiscal_year] < CurrentYear
          )
      )
  RETURN
  CALCULATE(
      [Total Institutional Deliveries],
      'dim_fiscal_year'[fiscal_year] = PrevYear
  )
  ```
- **Format**: Whole Number (`#,##0`)

### 6.2 YoY Delivery Growth %
- **DAX Formula**:
  ```dax
  YoY Delivery Growth % = 
  VAR CurrentDeliv = [Total Institutional Deliveries]
  VAR PrevDeliv = [Deliveries Previous Year]
  RETURN
  IF(
      ISBLANK(PrevDeliv),
      BLANK(),
      DIVIDE(CurrentDeliv - PrevDeliv, PrevDeliv, BLANK())
  )
  ```
- **Format**: Percentage (`+0.0%;-0.0%;0.0%`)

---

## 7. Dynamic Metric Selection for Interactive Visuals

### 7.1 Selected Metric Value (For Parameterized Charts)
- **DAX Formula**:
  ```dax
  Dynamic Metric Value = 
  SWITCH(
      SELECTEDVALUE('Parameter_Metrics'[MetricName], "Institutional Deliveries"),
      "Institutional Deliveries", [Total Institutional Deliveries],
      "C-Section Deliveries", [Total C-Sections],
      "C-Section Rate %", [C-Section Rate %] * 100,
      "Early ANC Rate %", [Early ANC Rate %] * 100,
      "Low Birth Weight Rate %", [Low Birth Weight Rate %] * 100,
      [Total Institutional Deliveries]
  )
  ```
- **Description**: Enables user to switch chart metrics dynamically using a single slicer.
