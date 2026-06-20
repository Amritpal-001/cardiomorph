

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage import measure
import nibabel as nib
import seaborn as sns
from scipy.stats import ttest_ind,  f_oneway, wilcoxon



import sys
sys.path.append('D:/pipeline/src')

from pyFeature.shape import *
from pyFeature.border import *
from pyFeature.line2d import *

from src.cardiac_phenotype import select_large_blob, get_centroid, get_points
from src.cardiac_phenotype import get_heart_chamber_cords, get_surface_cords, get_surface_stats, plot_surface_cords
from src.cardiac_phenotype import get_cardiac_metrics


def multiple_testing_correction(pvalues, correction_type="FDR"):
    """
    Consistent with R - print
    correct_pvalues_for_multiple_testing([0.0, 0.01, 0.029, 0.03, 0.031, 0.05,
                                          0.069, 0.07, 0.071, 0.09, 0.1])
    """
    from numpy import array, empty
    pvalues = array(pvalues)
    sample_size = pvalues.shape[0]
    qvalues = empty(sample_size)
    if correction_type == "Bonferroni":
        # Bonferroni correction
        qvalues = sample_size * pvalues
    elif correction_type == "Bonferroni-Holm":
        # Bonferroni-Holm correction
        values = [(pvalue, i) for i, pvalue in enumerate(pvalues)]
        values.sort()
        for rank, vals in enumerate(values):
            pvalue, i = vals
            qvalues[i] = (sample_size-rank) * pvalue
    elif correction_type == "FDR":
        # Benjamini-Hochberg, AKA - FDR test
        values = [(pvalue, i) for i, pvalue in enumerate(pvalues)]
        values.sort()
        values.reverse()
        new_values = []
        for i, vals in enumerate(values):
            rank = sample_size - i
            pvalue, index = vals
            new_values.append((sample_size/rank) * pvalue)
        for i in range(0, int(sample_size)-1):
            if new_values[i] < new_values[i+1]:
                new_values[i+1] = new_values[i]
        for i, vals in enumerate(values):
            pvalue, index = vals
            qvalues[index] = new_values[i]
    return qvalues


import pandas as pd
import nibabel as nib
import matplotlib.pyplot as plt

def process_dataset(dataset_name, var_name, varvalue = 'normal', max_scans = -1, exclude_file=None):
    dataset_path = f'D:/data/radiomics_output/tb_datasets/{dataset_name}'
    df = pd.read_csv(f"D:/data/radiomics/tb_datasets/{dataset_name}/data.csv")

    # remove rows with missing values
    df = df.dropna(subset=['fname'])

    # # filter out only if fname present in the dataset_path + registerd_126_Affine +  * _output.nii.gz
    # df = df[df['fname'].apply(lambda x: x.replace('/mnt/d/', 'D:/') in dataset_path + '/registered_126_Affine/' + x.split('/')[-1].replace('.nii.gz', '_output.nii.gz') )]

    print("Total scans", len(df))

    healthy_img_list = df['fname'][df[var_name] == varvalue].to_list()
    if exclude_file:
        healthy_img_list = [x for x in healthy_img_list if x != exclude_file]
    
    tb_img_list = df['fname'][df[var_name] != varvalue].to_list()
    
    healthy_img_list = healthy_img_list[:max_scans]
    tb_img_list = tb_img_list[:max_scans]

    
    
    
    total_list = healthy_img_list + tb_img_list
    total_list = [x.replace('/mnt/d/', 'D:/') for x in total_list]

    # print(total_list)
    
    print("Group 1", len(healthy_img_list), "Group 2", len(tb_img_list),  "Total scans" , len(total_list))
    
    return total_list , healthy_img_list, tb_img_list

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import f_oneway

def analyze_cardiac_metrics(dataset_name, healthy_img_list, tb_img_list, dataset_path):
    # Get cardiac metrics
    healthy_metrics = get_cardiac_metrics(healthy_img_list, 0, len(healthy_img_list), dataset_path)
    tb_metrics = get_cardiac_metrics(tb_img_list, 0, len(tb_img_list), dataset_path)

    # Create DataFrames
    healthy_metrics_df = pd.DataFrame(healthy_metrics)
    healthy_metrics_df['status'] = 'healthy'
    tb_metrics_df = pd.DataFrame(tb_metrics)
    tb_metrics_df['status'] = 'tb'

    # Save DataFrames to CSV
    print("Dataset", dataset_name)
    healthy_metrics_df.to_csv(f'D:/data/radiomics_output/tb_datasets/{dataset_name}/healthy_cardiac_metrics.csv', index=False)
    tb_metrics_df.to_csv(f'D:/data/radiomics_output/tb_datasets/{dataset_name}/tb_cardiac_metrics.csv', index=False)

    # # Load DataFrames from CSV
    # healthy_metrics_df = pd.read_csv(f'D:/pipeline/data/radiomics_output/tb_datasets/{dataset_name}/healthy_cardiac_metrics.csv')
    # tb_metrics_df = pd.read_csv(f'D:/pipeline/data/radiomics_output/tb_datasets/{dataset_name}/tb_cardiac_metrics.csv')

    # Define metrics
    metrics = ['anterior_area', 'anterior_perimeter',
               'inferior_area', 'inferior_perimeter',
               'left_area', 'left_perimeter',
               'right_area', 'right_perimeter',
               'upper_area', 'upper_perimeter']

    # Perform statistical tests
    p_value_list = []
    for metric in metrics:
        stat, p = f_oneway(healthy_metrics_df[metric], tb_metrics_df[metric])
        p_value_list.append(p)

    # Combine DataFrames
    all_metrics_df = pd.concat([healthy_metrics_df, tb_metrics_df])

    # Correct p-values for multiple testing
    corrected_p_value_list = multiple_testing_correction(p_value_list, 'FDR')

    # Plot results
    plt.figure(figsize=(30, 15))
    index = 1
    for metric, p in zip(metrics, corrected_p_value_list):
        # if p > 0.05:
        #     print(metric, "Not significant", p)
        # else:
            print(metric, "---- ", round(p, 4))
            plt.subplot(4, 6, index)
            # sns.violinplot(y=metric, hue='status', split=True, data=all_metrics_df, inner="quart", label=['Healthy', "TB"]  , color = ['blue', 'red'])
            sns.violinplot(y=metric, x="status", hue='status', split=True, data=all_metrics_df, inner="quart", palette=["#3498db", "#e74c3c"])
            # add p-value
            plt.text(0.8, 0.8, f'p = {round(p, 4)}', horizontalalignment='center', verticalalignment='center', transform=plt.gca().transAxes)

            plt.title(metric)
            plt.legend([], [], frameon=False)
            index += 1

    plt.tight_layout()
    # save the plot
    plt.savefig(f'D:/data/radiomics_output/tb_datasets/{dataset_name}/cardiac_metrics_sig_level.png')
    all_metrics_df.to_csv(f'D:/data/radiomics_output/tb_datasets/{dataset_name}/all_cardiac_metrics.csv', index=False)

    # plt.show()

    return all_metrics_df



import argparse

def main():
    parser = argparse.ArgumentParser(description='Process cardiac metrics for a dataset.')
    parser.add_argument('--dataset_name', type=str, required=True, help='Name of the dataset')
    parser.add_argument('--finding_col_name', type=str, required=True, help='Name of the finding column')
    parser.add_argument('--varvalue', type=str, help='Group main class value', default='normal')
    parser.add_argument('--max_scans', type=int, default=50, help='Maximum number of scans to process')

    args = parser.parse_args()

    dataset_name = args.dataset_name
    finding_col_name = args.finding_col_name
    varvalue = args.varvalue
    max_scans = args.max_scans

    dataset_path = f'D:/data/radiomics_output/tb_datasets/{dataset_name}'

    total_list, healthy_img_list, tb_img_list = process_dataset(dataset_name, finding_col_name, varvalue = varvalue, max_scans=max_scans)
    all_metrics_df = analyze_cardiac_metrics(dataset_name, healthy_img_list, tb_img_list, dataset_path)

if __name__ == "__main__":
    main()
