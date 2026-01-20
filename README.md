# PVS Segmentation Editor (OpenNeuro ds005595)

This toolkit provides a streamlined Python interface for manually inspecting and correcting Perivascular Space (PVS) segmentation masks. It is built specifically for working with **OpenNeuro Dataset ds005595-1.0.0**.

The tools leverage **Napari** for 3D visualization and **Nibabel** for NIfTI file manipulation, ensuring compatibility with the BIDS (Brain Imaging Data Structure) standard.

## 📂 Dataset & Prerequisites

This project is designed to run inside the root directory of **OpenNeuro ds005595**.

### 1\. Python Dependencies

Ensure you have Python 3.8+ installed. Install the required libraries:

```bash
pip install napari[all] nibabel numpy pandas
```

*(Note: `napari[all]` installs the necessary GUI backend, and `pandas` is required for the batch processing script.)*

### 2\. Directory Structure

The scripts must be placed in the **root** of the BIDS dataset. Your folder structure should look like this:

```text
ds005595-1.0.0/                <-- Project Root (Run scripts here)
├── start_segmentation.py      <-- Batch processing script
├── edit_single_subject.py     <-- Single subject script
├── participants.tsv           <-- Required for batch processing
├── derivatives/
│   └── mask/                  <-- PVS masks location
│       ├── sub-001/
│       │   └── sub-001_desc-mask_PVS.nii.gz
│       └── ...
└── sub-001/
    └── anat/
        └── sub-001_T2w.nii.gz
```

-----

## 🚀 Usage

There are two modes of operation depending on your workflow.

### Mode A: Batch Processing (Recommended)

Use `start_segmentation.py` to iterate through every subject listed in `participants.tsv` sequentially.

```bash
python start_segmentation.py
```

  * **Workflow:** Loads the first patient -\> You edit & close -\> Script asks to save -\> Script asks to proceed to the next patient.
  * **Best for:** Systematically reviewing the entire dataset.

### Mode B: Single Subject Editing

Use `edit_single_subject.py` to target a specific subject.

**Option 1: Command Line Argument**

```bash
python edit_single_subject.py sub-001
```

**Option 2: Interactive Prompt**

```bash
python edit_single_subject.py
# Output: Enter Subject ID (e.g. sub-001):
```

-----

## 🖌️ Editing Guide

When the Napari window opens:

### 1\. Visualization

  * **T2w Image:** Loaded as the background (Grayscale).
  * **PVS Mask:** Loaded as an overlay layer (**Red**, 60% opacity).

### 2\. Controls & Tools

The script automatically selects the **Paint Brush** tool for the mask layer.

| Action | Control |
| :--- | :--- |
| **Paint (Add PVS)** | Left Click + Drag |
| **Erase (Remove PVS)** | Alt + Left Click + Drag |
| **Pan / Move Image** | Hold Spacebar + Click & Drag |
| **Zoom** | Scroll Wheel |
| **Change Slice (Z-Axis)** | Scroll Wheel (when not zooming) or Slider at bottom |
| **Adjust Brush Size** | UI Slider on the left panel |

### 3\. Saving Changes

1.  **Close the Napari window** (click the X) when you are satisfied with the edits.
2.  Look at your terminal. The script will pause and ask:
    ```text
    > Save changes to sub-001_desc-mask_PVS.nii.gz? (y/n):
    ```
3.  Type `y` and press **Enter** to overwrite the file.

-----

## ⚙️ Configuration

If your folder naming convention differs slightly from the standard OpenNeuro structure, you can adjust the configuration variables at the top of either script:

```python
# Configuration Section in scripts
BIDS_ROOT = Path('.') 
DERIVATIVES_DIR = BIDS_ROOT / 'derivatives' / 'mask'
```

*Note: The scripts are smart enough to look for masks in both `derivatives/mask/sub-XXX/anat/` (Standard BIDS) and `derivatives/mask/sub-XXX/` (Flat layout).*

## 🐛 Troubleshooting

  * **`FileNotFoundError: participants.tsv`**: You are likely running `start_segmentation.py` from a subfolder. Move the script to the root folder containing `participants.tsv`.
  * **"Could not find T2 scan"**: Ensure you have downloaded the raw anatomical data for the subject (`sub-XXX/anat/`).
  * **Napari Window is Blank**: Sometimes Napari opens behind other windows. Check your taskbar.

![Nifti Editor](1.png)
![Nifti Editor](2.png)
![Nifti Editor](3.png)

