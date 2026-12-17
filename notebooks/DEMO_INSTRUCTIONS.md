# Jupyter Notebook Live Demonstration Guide

**Project:** India's Public Healthcare Accessibility & Infrastructure Intelligence Using Data Science  
**Demo Notebook:** `notebooks/Healthcare_Intelligence_Project_Demo.ipynb`

---

## 1. Prerequisites & Installation

Ensure you have **Python 3.10+** installed. Open a terminal (PowerShell or Command Prompt) in the project root directory `D:\Healthcare_Intelligence`.

### If Using a Virtual Environment (Optional)
If your environment uses a virtual environment (e.g., `.venv` or `venv`), activate it first:
```powershell
# For PowerShell:
.\venv\Scripts\Activate.ps1
```
*(Skip this step if you are using your system/global Python installation where packages are already installed.)*

### Install Required Packages
```powershell
pip install -r requirements.txt
```
*(Key libraries used in the demo: `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`, `jupyter`, `nbformat`.)*

---

## 2. Launching Jupyter Notebook

From the project root (`D:\Healthcare_Intelligence`), run:
```powershell
cd D:\Healthcare_Intelligence
jupyter notebook
```
Your default web browser will open the Jupyter file explorer.

*(Alternatively, you can open `D:\Healthcare_Intelligence` in **VS Code** and open the `.ipynb` file directly.)*

---

## 3. Opening & Presenting the Notebook

1. In the Jupyter browser window, click on the **`notebooks/`** folder.
2. Open **`Healthcare_Intelligence_Project_Demo.ipynb`**.
3. **Recommended Execution Order:**
   - Execute cells **sequentially from Section 1 to Section 12** (`Shift + Enter` to run each cell and advance).
   - Because the notebook uses `pathlib` to locate `PROJECT_ROOT`, it works reliably whether Jupyter was launched from `D:\Healthcare_Intelligence` or `D:\Healthcare_Intelligence\notebooks`.

### How to Rerun All Cells Live
If you want to clear previous outputs and execute the entire notebook from start to finish during your presentation:
- **Classic Jupyter Notebook:** Click **`Kernel`** $\to$ **`Restart & Run All`**
- **JupyterLab:** Click **`Kernel`** $\to$ **`Restart Kernel and Run All Cells...`**
- **VS Code:** Click **`Restart`** $\to$ **`Run All`** in the top notebook toolbar.

---

## 4. Notebook Section Overview (For Your Faculty Walkthrough)

| Section | Topic | Key Highlights to Point Out |
| :--- | :--- | :--- |
| **Section 1** | Project Introduction | Problem statement, AIKosh HMIS source, workflow |
| **Section 2** | Import Libraries | Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, `pathlib` |
| **Section 3** | Dataset Loading | Raw `243,540 x 13` dataset, `head(10)`, `tail(5)`, `info()`, `describe()` |
| **Section 4** | Exploratory Data Analysis | 6 charts: missing values, yearly records, top districts, indicator distributions, completeness |
| **Section 5** | Data Cleaning | Removes `1,458` exact duplicates, maps 34 district variants $\to$ 23 LGD districts, preserves `NaN` with `is_reported` |
| **Section 6** | Statistical Analysis | Mean (`38,387.01`) vs Median (`318.00`), extreme right-skewness (`19.64`) |
| **Section 7** | District-Wise Analysis | Top/Bottom 10 deliveries, C-section %, LBW %, Early ANC % |
| **Section 8** | Year-Wise Trends | Longitudinal delivery & ANC trends + 2017–18 HMIS schema expansion note |
| **Section 9** | Feature Engineering | `23 x 23` normalized feature matrix (rates, shares, `Log10` transforms) |
| **Section 10** | ML Clustering | StandardScaler, K-Means (`k=3`), Silhouette (`0.4282`), Davies-Bouldin (`0.7717`), PCA 2D plot, Cluster Profiles |
| **Section 11** | Project Findings | Observed results vs. interpretations + $N=23$ sample limitation |
| **Section 12** | Final Conclusion | Summary of Data Science & ML impact on public health planning |

---

## 5. Common Errors & Quick Solutions

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| **`FileNotFoundError: data/raw/output.csv`** | Notebook was opened from an unexpected working directory outside the project. | Launch Jupyter from `D:\Healthcare_Intelligence` or `D:\Healthcare_Intelligence\notebooks`, and run Section 2 first. |
| **`ModuleNotFoundError: No module named 'seaborn'` (or `sklearn`)** | Jupyter is using a different Python kernel than the one where packages were installed. | Run `pip install -r requirements.txt` or switch the kernel in **Kernel $\to$ Change kernel**. |
| **Charts not showing inline** | Matplotlib backend issue in older environments. | Ensure Section 2 runs first; restart the kernel and run all cells. |
| **Long execution or `NameError`** | Running a later section before running Section 2/3/5. | Always run cells in order from top to bottom, or use **Kernel $\to$ Restart & Run All**. |
