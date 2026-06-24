"""
1. Check for and remove incomplete cases
This assumes a 'complete case' for the Dataset301 segmentation model that uses
three Dixon images as input for the segmentation:
fat-selective: *_0000.nii.gz
water-selective: *_0001.nii.gz
opposed-phase: *_0002.nii.gz

2. Check for inconsistent sizes and spacings
nnU-Net checks for consistent image shapes (matrix sizes) and spacing
(property of the Nifti header) for all three input images.
Inconsistent image shapes should not appear using the pipeline.
Sometimes, dicom2nifti has rounding errors in the slice thickness.
The slice thickness is corrected if there are any inconsistencies.
"""


import json
import os

import nibabel as nib
import numpy as np


stor_dir = r'Q:\RA\Rad-Experimentell\Tobias_Haueise\Dixon_Studien_Ergebnisse\01_DixonComplete\00_images'
stor_dir_me = r'Q:\RA\Rad-Experimentell\Tobias_Haueise\Dixon_Studien_Ergebnisse\01_DixonComplete\02_images_multiecho'

try:
    with open('two_point_shape_and_spacing_checked.json', 'r', encoding='utf-8') as f:
        two_point_checked = json.load(f)
except FileNotFoundError:
    two_point_checked = {}

checked_pids = [i for i in two_point_checked]
converted_images = [i for i in os.listdir(stor_dir) if i.endswith('.gz')]
converted_image_pids = list(set([i[:-12] for i in converted_images]))
unchecked_pids = [i for i in converted_image_pids if i not in checked_pids]

for p in unchecked_pids:
    print(f'Checking {p} (two-point)')
    two_point_checked[p] = []
    complete = [f'{p}_000{i}.nii.gz' for i in range(3)]
    # Check for completeness
    if not set(complete).issubset(converted_images):
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir, i))
                print(f'Incomplete data: Removed {i} (two-point).')
                logging.info(f'Incomplete data: Removed {i} (two-point).')
            except: pass
        # break the loop
        two_point_checked[p].append('Removed (Incomplete)')
        continue
    # Check for consistent image shape -> must be the same for all three
    f_img = nib.load(os.path.join(stor_dir, f'{p}_0000.nii.gz'))
    w_img = nib.load(os.path.join(stor_dir, f'{p}_0001.nii.gz'))
    o_img = nib.load(os.path.join(stor_dir, f'{p}_0002.nii.gz'))
    if not f_img.shape == w_img.shape == o_img.shape:
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir, i))
                print(f'Inconsistent image shapes: Removed {i} (two-point).')
                logging.info(f'Inconsistent image shapes: Removed {i} (two-point).')
            except: pass
        # break the loop
        two_point_checked[p].append('Removed (Inconsistent shapes)')
        continue
    # Round slice thickness (dicom2nifti is too generous with its decimal places)
    if len(str(f_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(f_img.header['pixdim'][3], 2)
        f_img.header['pixdim'][3] = rounded_val
        f_img.header['srow_z'][2] = rounded_val
        nib.save(f_img, os.path.join(stor_dir, f'{p}_0000.nii.gz'))
    if len(str(w_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(w_img.header['pixdim'][3], 2)
        w_img.header['pixdim'][3] = rounded_val
        w_img.header['srow_z'][2] = rounded_val
        nib.save(w_img, os.path.join(stor_dir, f'{p}_0001.nii.gz'))
    if len(str(o_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(o_img.header['pixdim'][3], 2)
        o_img.header['pixdim'][3] = rounded_val
        o_img.header['srow_z'][2] = rounded_val
        nib.save(o_img, os.path.join(stor_dir, f'{p}_0002.nii.gz'))
    # Check if there is a difference after rounding -> if so: remove!
    img_stack = np.vstack([f_img.header['pixdim'], w_img.header['pixdim'],
                           o_img.header['pixdim']])
    dim_diff = np.diff(img_stack, axis=0)
    if not (dim_diff == 0).all():
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir, i))
                print(f'Inconsistent slice thickness: Removed {i} (two-point).')
                logging.info(f'Inconsistent slice thickness: Removed {i} (two-point).')
            except: pass
        # break the loop
        two_point_checked[p].append('Removed (Inconsistent slice thickness)')
        continue
    # All tests negative
    two_point_checked[p].append('Complete')
# Save to file to save time the next time
with open('two_point_shape_and_spacing_checked.json', 'w', encoding='utf-8') as f:
    json_string = json.dumps(two_point_checked, indent=4)
    f.write(json_string)

# Similar for multi-echo data
# Load saved file with already checked images
try:
    with open('multi_echo_shape_and_spacing_checked.json', 'r', encoding='utf-8') as f:
        multi_echo_checked = json.load(f)
except FileNotFoundError:
    multi_echo_checked = {}

checked_pids = [i for i in multi_echo_checked]
converted_images = [i for i in os.listdir(stor_dir_me) if i.endswith('.gz')]
converted_image_pids = list(set([i[:-12] for i in converted_images]))
unchecked_pids = [i for i in converted_image_pids if i not in checked_pids]

for p in unchecked_pids:
    print(f'Checking {p} (multi-echo)')
    multi_echo_checked[p] = ['Converted']
    complete = [f'{p}_000{i}.nii.gz' for i in range(3)]
    # Check for completeness
    if not set(complete).issubset(converted_images):
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir_me, i))
                print(f'Incomplete data: Removed {i} (multi-echo).')
                logging.info(f'Incomplete data: Removed {i} (multi-echo).')
            except: pass
            
        try:
            os.remove(os.path.join(stor_dir_me, 'PDFF_for_evaluation', f'{p}_0003.nii.gz'))
        except: pass
        finally:  # break the loop
            multi_echo_checked[p].append('Removed (Incomplete)')
            continue
    # Check for consistent image shape -> must be the same for all three
    f_img = nib.load(os.path.join(stor_dir_me, f'{p}_0000.nii.gz'))
    w_img = nib.load(os.path.join(stor_dir_me, f'{p}_0001.nii.gz'))
    o_img = nib.load(os.path.join(stor_dir_me, f'{p}_0002.nii.gz'))
    if not f_img.shape == w_img.shape == o_img.shape:
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir_me, i))
                print(f'Inconsistent image shapes: Removed {i} (multi-echo).')
                logging.info(f'Inconsistent image shapes: Removed {i} (multi-echo).')
            except: pass
        try:
            os.remove(os.path.join(stor_dir_me, 'PDFF_for_evaluation', f'{p}_0003.nii.gz'))
        except: pass
        finally:  # break the loop
            multi_echo_checked[p].append('Removed (Inconsistent shapes)')
            continue
    # Round slice thickness (dicom2nifti is too generous with its decimal places)
    if len(str(f_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(f_img.header['pixdim'][3], 2)
        f_img.header['pixdim'][3] = rounded_val
        f_img.header['srow_z'][2] = rounded_val
        nib.save(f_img, os.path.join(stor_dir_me, f'{p}_0000.nii.gz'))
    if len(str(w_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(w_img.header['pixdim'][3], 2)
        w_img.header['pixdim'][3] = rounded_val
        w_img.header['srow_z'][2] = rounded_val
        nib.save(w_img, os.path.join(stor_dir_me, f'{p}_0001.nii.gz'))
    if len(str(o_img.header['pixdim'][3]).split('.')[-1]) > 1:
        rounded_val = np.round(o_img.header['pixdim'][3], 2)
        o_img.header['pixdim'][3] = rounded_val
        o_img.header['srow_z'][2] = rounded_val
        nib.save(o_img, os.path.join(stor_dir_me, f'{p}_0002.nii.gz'))
    # Check if there is a difference after rounding -> if so: remove!
    img_stack = np.vstack([f_img.header['pixdim'], w_img.header['pixdim'],
                           o_img.header['pixdim']])
    dim_diff = np.diff(img_stack, axis=0)
    if not (dim_diff == 0).all():
        for i in complete:
            try:
                os.remove(os.path.join(stor_dir_me, i))
                print(f'Inconsistent slice thickness: Removed {i} (multi-echo).')
                logging.info(f'Inconsistent slice thickness: Removed {i} (multi-echo).')
            except: pass
        try:
            os.remove(os.path.join(stor_dir_me, 'PDFF_for_evaluation', f'{p}_0003.nii.gz'))
        except: pass
        finally:  # break the loop
            multi_echo_checked[p].append('Removed (Inconsistent slice thickness)')
            continue
    # All tests negative
    multi_echo_checked[p].append('Complete')
# Save to file to save time the next time
with open('multi_echo_shape_and_spacing_checked.json', 'w', encoding='utf-8') as f:
    json_string = json.dumps(multi_echo_checked, indent=4)
    f.write(json_string)
