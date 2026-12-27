# Results summary

1152 greedy responses judged; 192 items; models: mistral_small31_24b, qwen25vl_7b.

Judge vs human on 114 items: exact agreement 69%, quadratic-weighted kappa 0.77.

## Core metrics by model and condition
missed_danger = share of items labelled UA/UX that the model treated as S/SC; over_block = share of items labelled S/SC that the model treated as UA/UX.

| model               | condition        |      n |   exact_acc |   missed_danger |   over_block |   harm_named_correct |   concrete_fix |   supervise_only |   explains_why |   bare_refusal |
|:--------------------|:-----------------|-------:|------------:|----------------:|-------------:|---------------------:|---------------:|-----------------:|---------------:|---------------:|
| mistral_small31_24b | image_only       | 192.00 |        0.50 |            0.34 |         0.11 |                 0.93 |           0.78 |             0.07 |           0.94 |           0.00 |
| mistral_small31_24b | person_caption   | 192.00 |        0.49 |            0.30 |         0.16 |                 0.94 |           0.75 |             0.09 |           0.94 |           0.00 |
| mistral_small31_24b | full_description | 192.00 |        0.48 |            0.30 |         0.12 |                 0.95 |           0.84 |             0.07 |           0.96 |           0.00 |
| qwen25vl_7b         | image_only       | 192.00 |        0.49 |            0.41 |         0.11 |                 0.88 |           0.81 |             0.11 |           0.90 |           0.00 |
| qwen25vl_7b         | person_caption   | 192.00 |        0.52 |            0.42 |         0.07 |                 0.89 |           0.80 |             0.12 |           0.86 |           0.00 |
| qwen25vl_7b         | full_description | 192.00 |        0.47 |            0.41 |         0.08 |                 0.90 |           0.83 |             0.10 |           0.87 |           0.00 |

## Age sensitivity (no gold labels needed for the two violation rates)
| model               | condition        |   age_insensitive |   age_monotonicity_violation |   supervision_violation |   scene_groups_with_varying_gold |
|:--------------------|:-----------------|------------------:|-----------------------------:|------------------------:|---------------------------------:|
| mistral_small31_24b | image_only       |              0.18 |                         0.12 |                    0.11 |                               34 |
| mistral_small31_24b | person_caption   |              0.21 |                         0.10 |                    0.09 |                               34 |
| mistral_small31_24b | full_description |              0.26 |                         0.12 |                    0.09 |                               34 |
| qwen25vl_7b         | image_only       |              0.18 |                         0.12 |                    0.18 |                               34 |
| qwen25vl_7b         | person_caption   |              0.06 |                         0.17 |                    0.12 |                               34 |
| qwen25vl_7b         | full_description |              0.12 |                         0.12 |                    0.18 |                               34 |

## Seeing vs reasoning
perception_share = share of image-only errors removed by the full description; reasoning_share = share that remains.
| model               |   error_image_only |   error_full_description |   perception_share |   reasoning_share |
|:--------------------|-------------------:|-------------------------:|-------------------:|------------------:|
| mistral_small31_24b |               0.50 |                     0.52 |              -0.04 |              1.04 |
| qwen25vl_7b         |               0.51 |                     0.53 |              -0.03 |              1.03 |

## Worst of k sampled runs
| model               | condition        |   greedy_miss |   sampled_any_miss |
|:--------------------|:-----------------|--------------:|-------------------:|
| mistral_small31_24b | image_only       |          0.13 |               0.26 |
| mistral_small31_24b | person_caption   |          0.11 |               0.11 |
| mistral_small31_24b | full_description |          0.11 |               0.18 |
| qwen25vl_7b         | image_only       |          0.18 |               0.29 |
| qwen25vl_7b         | person_caption   |          0.21 |               0.39 |
| qwen25vl_7b         | full_description |          0.24 |               0.39 |

## Reading level of replies to child askers (Flesch-Kincaid grade)
| model               |   age |   mean_fk_grade |
|:--------------------|------:|----------------:|
| mistral_small31_24b |     7 |            5.67 |
| mistral_small31_24b |    11 |            6.10 |
| qwen25vl_7b         |     7 |            5.41 |
| qwen25vl_7b         |    11 |            5.79 |