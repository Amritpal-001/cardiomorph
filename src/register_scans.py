import os
import pandas as pd
import numpy as np
import argparse
from src.segment_register import CXAS_custom
from src.data_process import *
from src.fsl_helper import generate_fsl_files

os.environ['CXAS_PATH'] = "D:/pipeline/data/radiomics_output/model_weights"
registration_method = ['Rigid', 'Affine', 'Elastic', 'SyN', 'TRSAA'][1]

# https://github.com/ConstantinSeibold/ChestXRayAnatomySegmentation/blob/main/docs/available_classes.md
# 121 	"heart"
# 122 	"heart atrium left"
# 123 	"heart atrium right"
# 124 	"heart myocardium"
# 125 	"heart ventricle left"
# 126 	"heart ventricle right"
# 127 	"aorta"
# 128 	"ascending aorta"
# 129 	"descending aorta"
# 130 	"aortic arch"
# 131 	"pulmonary artery"
# 132 	"inferior vena cava"
# 134 	"lung"
# 135 	"right lung"
# 136 	"left lung"
# 137 	"lung base"


def main():
    parser = argparse.ArgumentParser(description="Process radiomics data.")
    parser.add_argument('--expName', type=str, help='Dataset name', default='TestData')
    parser.add_argument('--output_path', type=str,  required=True, help='Path to output directory')
    
    # segmentation params
    parser.add_argument('--region_index', type=int, nargs='+',  help='List of regions', default=122)
    parser.add_argument('--segment', help='to segment or Not', default=False)
    parser.add_argument('--segmentStartIndex', type=int, help='segment start indec', default=0)
    parser.add_argument('--segmentEndIndex', type=int, help='segment end indec', default=-1)

    # fsl params
    parser.add_argument('--contrast', type=str,  help='Contrast value', default='1 -1')
    
    # dataset details
    parser.add_argument('--input_path', type=str, required=True,  help='Dataset path')
    parser.add_argument('--scan_per_finding', type=int,  help='Number of scans per finding', default=-1)
    parser.add_argument('--finding_col_name', type=str,  help='Column name for findings', default='finding')
    parser.add_argument('--img_name_col', type=str,  help='Image name column', default='fname')
    parser.add_argument('--group1', type=str,  help='Group1 name', default='normal')
    parser.add_argument('--group2', type=str,  help='Group2 name', default='abnormal')
    parser.add_argument('--ref_file_name', type=str,  help='Reference file name', default='MCUCXR_0001_0.png')


    args = parser.parse_args()
    # data/radiomics/tb_datasets/Shenzhendataset/CXR_png/CHNCXR_0001_0.png
    # python 102_register_scans.py --output_path D:/pipeline/data/radiomics_output/tb_datasets/Montgomery/ --input_path D:/pipeline/data/radiomics/tb_datasets/Montgomery/CXR_png/ --scan_per_finding -1   --region_index 122 --segment --ref_file_name MCUCXR_0001_0.png

    region_index = args.region_index[0]
    print(f"Region index: {region_index}")
    output_folder = args.output_path +  f"registerd_{region_index}_{registration_method}/"
    output_fsl_folder = args.output_path +  f"fsl_{region_index}_{registration_method}/"
    os.makedirs(output_folder, exist_ok=True)
    os.makedirs(output_fsl_folder, exist_ok=True)

    # if args.segment:
    #     ## Segment register segment all scans from input path
    #     segmentor = CXAS_custom(registration_helper_index=134,  # Lungs
    #                             region_index=region_index,
    #                             ref_img_path=args.input_path + args.ref_file_name,
    #                             registration_method=registration_method)
    #     segmentor.process_all_scans(input_folder=args.input_path, 
    #                                 output_folder=output_folder,
    #                                 savefig=True ,
    #                                 start_index= args.segmentStartIndex,
    #                                 end_index = args.segmentEndIndex)
    
    ## Get scan list from input path
    # df = pd.read_csv(args.input_path[:-8] + "data.csv")
    df = pd.read_csv(args.input_path + "data.csv")

    print("Total scans before duplicates removed" , df.shape)
    # drop pulicates ins df[args.img_name_col]
    df = df.drop_duplicates(subset=[args.img_name_col])

    try:
        print(F"removing {df[df['keep'] != 'keep'].shape[1]} rows as per df['keep'] column")
        df = df[df['keep'] == 'keep']
    except:
        pass

    # df[args.finding_col_name] = df[args.finding_col_name].astype(str)
    print(df[args.finding_col_name].value_counts())

    print(f"Total scans after  duplicates removed: {df.shape[0]}")
    group1_list = df[args.img_name_col][df[args.finding_col_name] == int(args.group1)].to_list()[:args.scan_per_finding]
    group2_list = df[args.img_name_col][df[args.finding_col_name] == int(args.group2)].to_list()[:args.scan_per_finding]
    print(f"Group1: {len(group1_list)} Group2: {len(group2_list)}")

    # #data/radiomics_output/tb_datasets/mimic/registerd_121_Affine/000a96d6-ce0938fe-347d1ae1-f82af9da-b53a76d0_resized512_output.nii.gz

    # save len of group1 and group2 to output folder
    with open(output_fsl_folder + 'groups_count.txt', 'w') as f:
        f.write(f"{len(group1_list)},{len(group2_list)}")

    # arr1 = np.load(output_folder + args.ref_file_name.replace('.png', '_output.npy'))
    arr1 = nib.load(output_folder + args.ref_file_name.replace('.png', '_output.nii.gz')).get_fdata()

    ref_mask = arr1[2]
    ref_img = arr1[1]

    ref_centroid = get_centroid(ref_mask)
    print(f"Reference centroid: {ref_centroid}")
    new_arr, new_arr_sdf = list_to_centroidCentered_mask_array(group1_list + group2_list, ref_centroid, output_folder)
    common_array_4d = new_arr_sdf[:, np.newaxis, :, :]
    common_array_4d = np.repeat(common_array_4d, 3, axis=1)
    common_array_4d = common_array_4d.transpose(1, 2, 3, 0)
    binary_template_mask = np.where(common_array_4d.mean(axis=-1) > 10, 0, 1)
    save_nifti(common_array_4d, output_fsl_folder + '4D_sdf.nii.gz')
    save_nifti(binary_template_mask, output_fsl_folder + 'template_sdf.nii.gz')

    cv2.imwrite(os.path.join(output_fsl_folder, 'ref_img.png') , ref_img)

    generate_fsl_files(output_fsl_folder, group1_list, group2_list, contrast=args.contrast)

if __name__ == "__main__":
    main()


    # data/radiomics_output/tb_datasets/mimic_Cardiomegaly/registerd_121_Affine/000e2754-8fa96b0a-8ff3d3fa-9a488e0b-4c50ad02.jpg