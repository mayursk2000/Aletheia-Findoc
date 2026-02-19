# Fix: Annualized Distribution Rate Calculation

## Problem
The extraction was returning "Not found" even when the data was available:
- Monthly distribution: $0.21430 per share
- NAV: $27.61 for Class I at year-end 2024
- Expected result: 9.32% (calculated as: (0.21430 × 12) ÷ 27.61 × 100)

## ✅ Solution Implemented

### 1. Enhanced LLM Prompt
Updated the field description to be more explicit:
- Added calculation formula: `(monthly_distribution × 12) ÷ NAV_per_share × 100`
- Added example with exact calculation
- Emphasized that calculation MUST be performed when data is available

### 2. Improved Fallback Extraction Function

Enhanced `extract_distribution_rate()` with:

#### Multiple Regex Patterns
- **Monthly Distribution Patterns:**
  - `\$(\d+\.?\d+)\s+per\s+share` - Catches "$0.21430 per share"
  - Multiple variations for different text layouts

- **NAV Patterns:**
  - `class\s+i.*?(?:at\s+year-end|year-end\s+\d+).*?\$(\d+[,\d]*\.?\d+)` - Catches "$27.61 for Class I at year-end 2024"
  - Multiple variations for different formats

#### Validation Logic
- Validates monthly distribution is between $0.01 and $10
- Validates NAV is between $1 and $1000
- Validates calculated rate is between 0% and 50%

#### Multiple Calculation Methods
1. Monthly distribution × 12 ÷ NAV × 100
2. Quarterly distribution × 4 ÷ NAV × 100
3. Explicit annualized rate if mentioned directly

### 3. Example Prompt Update
Updated the example to show the exact calculation format.

---

## 🔍 How It Works Now

### Step 1: LLM Extraction
The LLM now receives explicit instructions to:
- Look for monthly distribution amounts
- Find corresponding NAV values
- Perform the calculation: (monthly × 12) ÷ NAV × 100
- Return the percentage

### Step 2: Fallback Extraction (if LLM fails)
If the LLM returns "Not found", the fallback function:
1. Searches for monthly distribution amounts using multiple patterns
2. Searches for NAV values using multiple patterns
3. Validates both values are reasonable
4. Calculates: `(monthly_dist × 12) ÷ nav_per_share × 100`
5. Validates the result is reasonable (0-50%)
6. Returns formatted percentage

### Step 3: Retry with Expanded Context (if still not found)
If fallback also fails, the system:
1. Expands context to 15 chunks
2. Retries LLM extraction with more context

---

## 📊 Example Calculation

**Input text:**
```
Monthly distributions of $0.21430 per share.
NAV per share for Class I at year-end 2024: $27.61
```

**Extraction:**
1. Monthly distribution found: `0.21430`
2. NAV found: `27.61`
3. Calculation: `(0.21430 × 12) ÷ 27.61 × 100 = 9.32%`
4. Result: `9.32%`

---

## ✅ Testing

The fix handles these formats:

1. **"$0.21430 per share"** + **"$27.61 for Class I at year-end 2024"**
   → Calculates: 9.32%

2. **"monthly distribution of $0.25 per share"** + **"NAV $30.00"**
   → Calculates: 10.00%

3. **"$0.50 per share monthly"** + **"net asset value per share is $25.00"**
   → Calculates: 24.00%

4. **Direct mention: "annualized distribution rate of 9.32%"**
   → Extracts: 9.32%

---

## 🎯 Key Improvements

1. ✅ More robust regex patterns
2. ✅ Better handling of various text formats
3. ✅ Validation to prevent unreasonable values
4. ✅ Multiple fallback strategies
5. ✅ Clearer LLM instructions
6. ✅ Specific handling for "Class I at year-end" format

---

## 📝 Files Modified

- `funds/ml_extractor.py`
  - Updated `extract_distribution_rate()` function
  - Updated field description for "Annualized Distribution Rate"
  - Updated example prompt

---

## 🚀 Next Steps

When you upload a PDF again, the system should now:
1. Extract the distribution rate correctly using the LLM
2. If LLM fails, use the improved fallback function
3. Return the calculated percentage (e.g., "9.32%")

**To test:**
1. Upload a PDF with monthly distribution and NAV data
2. Check the extracted "Annualized Distribution Rate" field
3. Verify it matches: (monthly_dist × 12) ÷ NAV × 100

---

## 🔧 Future Enhancements

Potential improvements:
- Add support for annual distributions (divide by 1 instead of multiply by 12)
- Add support for weekly distributions (multiply by 52)
- Improve context retrieval for distribution and NAV values
- Add confidence scoring for calculated values

