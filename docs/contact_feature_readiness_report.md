# Contact Feature Readiness Report

## Summary

Per-subject/window readiness

```text
subject_id  window  exists  row_match  nan_count  inf_count  required_columns_ok near_constant_features  split_alignment_ok                                                                                                                                                                                                                                                                                             feature_columns
    user01      20    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user01      30    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user01      40    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user02      20    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user02      30    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user02      40    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user03      20    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user03      30    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
    user03      40    True       True          0          0                 True                                       True window_id,normalized_entropy_mean,normalized_entropy_std,normalized_entropy_max,normalized_entropy_min,cop_x_mean,cop_y_mean,cop_x_std,cop_y_std,cop_path_length,cop_range_x,cop_range_y,contact_area_std,contact_area_max,contact_ratio_mean,top1_ratio_mean,top1_ratio_std,top2_ratio_mean,top2_ratio_std
```

## Blocking Issues

- No blocking issues detected for `user01/user02/user03` contact feature files.

## Notes

- This script checks availability, row alignment with `meta.csv`, NaN/inf, required contact feature groups, near-constant features, and split-aligned `window_id` order.
- No contact model training is run here.
