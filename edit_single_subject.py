import napari
import nibabel as nib
import numpy as np
from pathlib import Path
import sys

# --- CONFIGURATION ---
BIDS_ROOT = Path('.')  # Must be run from the folder containing 'participants.tsv'
DERIVATIVES_DIR = BIDS_ROOT / 'derivatives' / 'mask'

def get_mask_path(subject_id, filename):
    """
    Looks for the mask in both:
    1. derivatives/mask/sub-XXX/anat/ (Standard)
    2. derivatives/mask/sub-XXX/      (Flat)
    """
    # Check Standard BIDS location
    path_a = DERIVATIVES_DIR / subject_id / 'anat' / filename
    if path_a.exists():
        return path_a

    # Check Flat location
    path_b = DERIVATIVES_DIR / subject_id / filename
    if path_b.exists():
        return path_b
        
    return None

def edit_single_subject(user_input):
    # 1. Clean up the input (Subject ID)
    # If user accidentally types "sub-001/" or "sub-001 ", clean it.
    subject_id = user_input.strip().rstrip('/')
    
    print(f"\n--- Searching for {subject_id} ---")

    # 2. Define Filenames
    t2_filename = f"{subject_id}_T2w.nii.gz"
    mask_filename = f"{subject_id}_desc-mask_PVS.nii.gz"

    # 3. Locate Files
    # Raw T2 is usually in sub-XXX/anat/
    t2_path = BIDS_ROOT / subject_id / 'anat' / t2_filename
    mask_path = get_mask_path(subject_id, mask_filename)

    # 4. Validate existence
    if not t2_path.exists():
        print(f"  [ERROR] Could not find T2 scan at: {t2_path}")
        print("  Make sure you are running this script from the BIDS root folder.")
        return

    if mask_path is None:
        print(f"  [ERROR] Could not find PVS Mask in derivatives for {subject_id}")
        return

    print(f"  > Found Image: {t2_path.name}")
    print(f"  > Found Mask:  {mask_path}")

    # 5. Load Data
    t2_nii = nib.load(str(t2_path))
    mask_nii = nib.load(str(mask_path))
    
    t2_data = t2_nii.get_fdata()
    mask_data = mask_nii.get_fdata().astype(int)

    # 6. Launch Napari
    viewer = napari.Viewer(title=f"Editing Single Subject: {subject_id}")

    # Layer 1: Anatomy
    viewer.add_image(t2_data, name='T2w', colormap='gray')

    # Layer 2: Mask (with Color Fix)
    labels_layer = viewer.add_labels(
        mask_data, 
        name='PVS Mask', 
        opacity=0.6
    )
    # Apply color explicitly after creation to avoid TypeError
    labels_layer.color = {1: 'red'}

    # 7. Setup Tools
    viewer.layers.selection.active = labels_layer
    labels_layer.mode = 'paint'
    labels_layer.selected_label = 1
    labels_layer.brush_size = 2

    print(f"  > Ready! Window is open for {subject_id}.")
    print("  > Close the window when you are finished to SAVE.")
    
    # Block until closed
    napari.run()

    # 8. Save Logic
    new_mask_data = labels_layer.data.astype(np.uint8)
    
    save_q = input(f"  > Save changes to {mask_filename}? (y/n): ")
    if save_q.lower() == 'y':
        # Overwrite file using original spatial info
        new_nii = nib.Nifti1Image(new_mask_data, mask_nii.affine, mask_nii.header)
        nib.save(new_nii, str(mask_path))
        print("  > File updated successfully.")
    else:
        print("  > Changes discarded.")

if __name__ == "__main__":
    # Check if user provided ID in command line argument
    if len(sys.argv) > 1:
        # Example: python edit_single_subject.py sub-005
        subj_arg = sys.argv[1]
        edit_single_subject(subj_arg)
    else:
        # Interactive Mode
        print("------------------------------------------------")
        target = input("Enter Subject ID (e.g. sub-001): ")
        if target:
            edit_single_subject(target)
        else:
            print("No ID entered. Exiting.")