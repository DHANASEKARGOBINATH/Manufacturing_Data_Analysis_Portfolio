# Manufacturing Production Data Analysis Portfolio

## Project goal
Analyze sample CNC/manufacturing production data using Python and Pandas.

## Requirements
- Windows 10/11
- Python 3.10+ (Anaconda is also fine)
- pandas, numpy, matplotlib

## Setup (Windows PowerShell)
```powershell
cd "C:\path\to\Manufacturing_Data_Analysis_Portfolio"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install pandas numpy matplotlib
python analysis.py
```

If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Files
- data/manufacturing_production.csv: synthetic demo dataset (500 records)
- analysis.py: complete analysis script
- outputs/: generated summaries, cleaned data, charts and key findings

## KPI definitions
- Availability = Runtime / Planned Production Time * 100
- Quality = Good Quantity / Total Produced Quantity * 100
- Performance = (Produced Quantity * Ideal Cycle Time) / Runtime Seconds * 100
- OEE = Availability * Performance * Quality / 10,000

Important: This is a portfolio training project using simulated data. For a real factory, confirm ideal cycle time, planned production time, shift calendar, and the site's OEE definition with the production team. Performance values above 100% should be investigated rather than silently accepted.
