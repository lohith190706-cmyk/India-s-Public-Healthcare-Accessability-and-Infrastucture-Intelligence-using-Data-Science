"""
verify_notebook_execution.py - Executes all notebook code cells sequentially in an isolated namespace
to guarantee that the entire notebook runs from start to finish without any errors.
"""

import os
import sys
import nbformat as nbf
import traceback

def verify_all_cells(notebook_path: str = "notebooks/Phase1_Data_Cleaning_EDA.ipynb"):
    print(f"[*] Reading notebook from: {notebook_path}")
    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    # Isolated execution namespace
    exec_scope = {"__name__": "__main__"}

    # We change directory to notebooks/ so that relative paths match the notebook's environment
    original_cwd = os.getcwd()
    os.chdir("notebooks")
    print(f"[*] Changed working directory to: {os.getcwd()}")

    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    print(f"[*] Total code cells to verify: {len(code_cells)}")

    success_count = 0
    errors = []

    for idx, cell in enumerate(code_cells, start=1):
        src = cell.source
        print(f"  Executing Cell {idx:02d}...", end=" ")
        try:
            exec(src, exec_scope)
            print("✓ PASSED")
            success_count += 1
        except Exception as e:
            print("✗ FAILED")
            err_msg = traceback.format_exc()
            errors.append((idx, str(e), err_msg))
            print(f"    Error: {e}")

    os.chdir(original_cwd)
    print(f"\n[*] Restored working directory to: {os.getcwd()}")
    print("=" * 60)
    print(f"EXECUTION SUMMARY: {success_count}/{len(code_cells)} code cells passed successfully.")
    if errors:
        print(f"FAILURES DETECTED: {len(errors)}")
        for cell_idx, err_brief, err_tb in errors:
            print(f"\nCell {cell_idx} Failed:\n{err_tb}")
        sys.exit(1)
    else:
        print("✓ ALL CODE CELLS EXECUTED WITH ZERO ERRORS!")
        print("=" * 60)

if __name__ == "__main__":
    verify_all_cells()
