
from matplotlib import pyplot as plt
# import cv2
import numpy as np
import os
import nibabel as nib
import argparse
from PIL import Image


def load_and_visualise_nifti(nifti_path, fixed_img, binary_template_mask=None, threshold=None):
    # print("nifti_path" , nifti_path)
    nifti_img = nib.load(nifti_path)

    # Get the shape of the array
    array = nifti_img.get_fdata()
    # print(array.shape)
    # if binary_template_mask is not None:
    #     array = array * binary_template_mask
    if threshold is not None:
        array = np.where(array < threshold, 0, array)
    

    np.unique(array), array.min(), array.max()

    # convert to float type
    fixed_img = fixed_img.astype(np.float32)
    plt.imshow(fixed_img, cmap='Greys_r')   
    plt.imshow(array.transpose(1,2,0)[:,:,0], cmap='jet', alpha=0.3)
    plt.xticks([])
    plt.yticks([])
    plt.tight_layout()
        
    plt.colorbar(label='Intensity')


def generate_visualisation(folder_path, p_threshold=0.99):
    
    print(folder_path)
    background_image = Image.open(folder_path + "/ref_img.png")
    background_image = np.array(background_image)
    col_count = 3
    row_count = 1

    binary_template_mask = nib.load(folder_path + '/template_sdf.nii.gz').get_fdata()

    plt.figure(figsize=(15,4))
    plt.subplot(row_count,col_count,1)
    nifti_path = folder_path + '/diffPValue_tstat1.nii.gz'

    # check if file exitst
    if not os.path.exists(nifti_path):
        print("File not found", nifti_path)
        return
    load_and_visualise_nifti(nifti_path, background_image, binary_template_mask)
    plt.title('All p-values, unmasked')#, y=-0.15)

    plt.subplot(row_count,col_count,2)
    nifti_path = folder_path + '/diffPValue_vox_corrp_tstat1.nii.gz'
    load_and_visualise_nifti(nifti_path,background_image, binary_template_mask)
    plt.title('All p-values, with mask')#, y=-0.15)

    plt.subplot(row_count,col_count,3)
    nifti_path = folder_path + '/diffPValue_vox_corrp_tstat1.nii.gz'
    load_and_visualise_nifti(nifti_path,background_image , binary_template_mask,  threshold = p_threshold)
    plt.title(f'Significant p-values < {round(1-p_threshold, 3)}')#, y=-0.15)

    plt.savefig(folder_path + f"/heatmap_{p_threshold}.png")
    plt.savefig(folder_path + f"_heatmap_{p_threshold}.png")

    # plt.show()
    plt.close()

def save_nifti(image_array, filename):
    nifti_img = nib.Nifti1Image(image_array, affine=np.eye(4))
    nib.save(nifti_img, filename)
    # print("NIfTI image saved: ." + filename)


def visualise_groups(folder_path):
    sdf_array = nib.load(folder_path + '/4D_sdf.nii.gz').get_fdata()[0]
    sdf_array_binary = np.where(sdf_array < 0, 1, 0)

    # read txt file with group counts
    with open(folder_path + '/groups_count.txt', 'r') as f:
        group_counts = f.read().split(',')

    group1_count = int(group_counts[0])
    group2_count = int(group_counts[1])

    group1 = sdf_array_binary[:,:, :group1_count]
    group2 = sdf_array_binary[:,:,group1_count:]

    # # first group1_count index are set non-zero as (10) and rest as (20)
    group1 = np.where(group1 == 1, 10, 0)
    group2 = np.where(group2 == 1, 20, 0)

    # concat both groups
    combined = np.concatenate((group1, group2), axis=2)

    # convert to unit8 types
    combined = combined.astype(np.uint8)
    save_nifti(combined, folder_path + '/group_visualisation.nii.gz')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate visualisation from folder path.')
    parser.add_argument('folder_path', type=str, help='Path to the folder')
    # args.p_threshold)
    parser.add_argument('p_threshold', type=float, help='P threshold', default=0.99)
    args = parser.parse_args()
    
    generate_visualisation(args.folder_path, args.p_threshold)
    visualise_groups(args.folder_path)