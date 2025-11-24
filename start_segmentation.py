import napari
import pandas as pd
import nibabel as nib
import numpy as np
from pathlib import Path

# --- CONFIGURATION ---
BIDS_ROOT = Path('.')  # The folder running the script
DERIVATIVES_DIR = BIDS_ROOT / 'derivatives' / 'mask'

def get_mask_path(subject_id, filename):
    """
    Smart finder: checks both 'sub-XXX/anat/' and 'sub-XXX/' 
    inside the derivatives folder.
    """
    # Option A: Standard BIDS (derivatives/mask/sub-001/anat/file.nii.gz)
    path_a = DERIVATIVES_DIR / subject_id / 'anat' / filename
    
    # Option B: Flat BIDS (derivatives/mask/sub-001/file.nii.gz)
    path_b = DERIVATIVES_DIR / subject_id / filename
    
    if path_a.exists():
        return path_a
    elif path_b.exists():
        return path_b
    else:
        return None

def edit_patient(subject_id):
    print(f"\n--- Loading {subject_id} ---")
    
    # 1. Define Filenames
    t2_filename = f"{subject_id}_T2w.nii.gz"
    mask_filename = f"{subject_id}_desc-mask_PVS.nii.gz"
    
    # 2. Find Paths
    t2_path = BIDS_ROOT / subject_id / 'anat' / t2_filename
    mask_path = get_mask_path(subject_id, mask_filename)

    # 3. Validation
    if not t2_path.exists():
        print(f"  [Error] Raw T2 file missing: {t2_path}")
        return
    
    if mask_path is None:
        print(f"  [Error] Mask file missing in derivatives for {subject_id}")
        return

    print(f"  > Found Mask: .../{mask_path.parent.name}/{mask_path.name}")

    # 4. Load Images
    t2_nii = nib.load(str(t2_path))
    mask_nii = nib.load(str(mask_path))
    
    t2_data = t2_nii.get_fdata()
    mask_data = mask_nii.get_fdata().astype(int)

    # 5. Launch Viewer
    viewer = napari.Viewer(title=f"Editing: {subject_id}")
    
    # Raw Image
    viewer.add_image(t2_data, name='T2w', colormap='gray')
    
    # --- FIX STARTS HERE ---
    # Add Mask (Labels) WITHOUT the color argument
    labels_layer = viewer.add_labels(
        mask_data, 
        name='PVS Mask', 
        opacity=0.6
    )

    # Set the color mapping explicitly AFTER creation
    # This tells napari: "Make label 1 appear Red"
    labels_layer.color = {1: 'red'}
    # --- FIX ENDS HERE ---

    # 6. Auto-Select Tools
    viewer.layers.selection.active = labels_layer
    labels_layer.mode = 'paint'
    labels_layer.selected_label = 1
    labels_layer.brush_size = 2

    print(f"  > Window Open. Edit mask for {subject_id}...")
    
    # BLOCK until closed
    napari.run()

    # 7. Save Logic
    new_mask_data = labels_layer.data.astype(np.uint8)
    
    save_q = input(f"  > Save changes to {mask_filename}? (y/n): ")
    if save_q.lower() == 'y':
        new_nii = nib.Nifti1Image(new_mask_data, mask_nii.affine, mask_nii.header)
        nib.save(new_nii, str(mask_path))
        print("  > Saved.")
    else:
        print("  > Changes discarded.")

def main():
    participants_file = BIDS_ROOT / 'participants.tsv'
    if not participants_file.exists():
        print("Error: participants.tsv not found in current folder.")
        return

    df = pd.read_csv(participants_file, sep='\t')
    # Filter for subjects that actually exist in the folder to avoid errors
    all_subs = df['participant_id'].tolist()
    
    for sub in all_subs:
        edit_patient(sub)
        
        cont = input("\nProceed to next patient? (y/n): ")
        if cont.lower() != 'y':
            print("Exiting.")
            break

if __name__ == "__main__":
    main()