# Installation Guide

## Current Status

✅ Core packages installed:
- streamlit 
- pandas
- numpy
- transformers
- plotly
- matplotlib

⚠️ Missing (due to Windows Long Path limitation):
- pytorch (torch)
- finnhub-python  
- yfinance
- scikit-learn

## Quick Fix Options

### Option 1: Enable Windows Long Paths (Recommended)

1. Open PowerShell as **Administrator**
2. Run this command:
   ```powershell
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
                    -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
   ```
3. Restart your terminal
4. Install remaining packages:
   ```powershell
   cd financial-sentiment-transformers
   pip install torch finnhub-python yfinance scikit-learn seaborn --user
   ```

### Option 2: Install Manually

Install the missing packages one by one:

```powershell
cd financial-sentiment-transformers

# Install PyTorch (CPU version - smaller footprint)
pip install torch --index-url https://download.pytorch.org/whl/cpu --user

# Install other packages
pip install finnhub-python yfinance scikit-learn seaborn --user
```

### Option 3: Use Conda/Miniconda (Alternative)

If pip continues to have issues:

```bash
# Create conda environment
conda create -n finsentiment python=3.11
conda activate finsentiment

# Install from requirements
conda install pytorch pandas numpy
pip install -r requirements.txt
```

## Verification

After installation, verify with:

```powershell
python -c "import torch, streamlit, transformers, finnhub; print('All packages OK!')"
```

## Running the Dashboard

Once all packages are installed:

```powershell
streamlit run src/dashboard/app.py
```

The dashboard will open at `http://localhost:8501`

## Common Issues

### "streamlit: command not found"
The Scripts folder is not in PATH. Run directly:
```powershell
python -m streamlit run src/dashboard/app.py
```

### Import Errors
Ensure you're in the correct directory:
```powershell
cd c:\Users\2005060900194\brahim\financial-sentiment-transformers
```

## Need Help?

If issues persist, you can:
1. Try the CPU-only PyTorch version (lighter)
2. Use Python virtual environment
3. Contact support with error messages
