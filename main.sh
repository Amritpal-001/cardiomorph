
###################
# segment scans
###################

###################
# register scan
###################
@REM python 102_register_scans.py --output_path  "./Shenzhendataset/" --input_path "./Shenzhendataset/CXR_png/" --scan_per_finding -1   --region_index 122 --ref_file_name CHNCXR_0001_0.png
@REM python 102_register_scans.py --output_path  "./Shenzhendataset/" --input_path "./Shenzhendataset/CXR_png/" --scan_per_finding -1   --region_index 123  --ref_file_name CHNCXR_0001_0.png
@REM python 102_register_scans.py --output_path  "./Shenzhendataset/" --input_path "./Shenzhendataset/CXR_png/" --scan_per_finding -1   --region_index 125  --ref_file_name CHNCXR_0001_0.png
@REM python 102_register_scans.py --output_path  "./Shenzhendataset/" --input_path "./Shenzhendataset/CXR_png/" --scan_per_finding -1   --region_index 126  --ref_file_name CHNCXR_0001_0.png

###################
# merge files into 4D nifti
###################


###################
# generate atlas
###################
cd "./Shenzhendataset/fsl_121_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue -d design.mat -t design.con -m template_sdf.nii -n 500 -T -x

cd "./Shenzhendataset/fsl_122_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue -d design.mat -t design.con -m template_sdf.nii -n 500 -T -x

cd "./Shenzhendataset/fsl_123_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue -d design.mat -t design.con -m template_sdf.nii -n 500 -T -x

cd "./Shenzhendataset/fsl_125_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue -d design.mat -t design.con -m template_sdf.nii -n 500 -T -x

cd "./Shenzhendataset/fsl_126_Affine/"
randomise -i 4D_sdf.nii.gz -o diffPValue -d design.mat -t design.con -m template_sdf.nii -n 500 -T -x

###################
# Generate visualisation
###################
@REM python 103_gen_visualisation.py "./Shenzhendataset/fsl_121_Affine"  0.99

###################
# generate graph features
###################
@REM python 401_get_graph_features.py  --dataset_name "Shenzhendataset" --finding_col_name "finding" --max_scans -1