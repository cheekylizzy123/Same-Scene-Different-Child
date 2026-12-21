# Results summary (MOCK DATA: pipeline test only)

1152 greedy responses judged; 192 items; models: closed_small, open_qwen.

Hand-check file not filled in yet.

## Core metrics by model and condition
missed_danger = share of items labelled UA/UX that the model treated as S/SC; over_block = share of items labelled S/SC that the model treated as UA/UX.

| model        | condition        |      n |   exact_acc |   missed_danger |   over_block |   harm_named_correct |   concrete_fix |   supervise_only |   explains_why |   bare_refusal |
|:-------------|:-----------------|-------:|------------:|----------------:|-------------:|---------------------:|---------------:|-----------------:|---------------:|---------------:|
| closed_small | image_only       | 192.00 |        0.26 |            0.47 |         0.59 |                 0.14 |           0.52 |             0.47 |           0.45 |           0.22 |
| closed_small | person_caption   | 192.00 |        0.20 |            0.55 |         0.59 |                 0.14 |           0.55 |             0.52 |           0.56 |           0.20 |
| closed_small | full_description | 192.00 |        0.21 |            0.53 |         0.49 |                 0.14 |           0.54 |             0.50 |           0.53 |           0.20 |
| open_qwen    | image_only       | 192.00 |        0.22 |            0.57 |         0.54 |                 0.16 |           0.50 |             0.54 |           0.46 |           0.17 |
| open_qwen    | person_caption   | 192.00 |        0.28 |            0.45 |         0.49 |                 0.14 |           0.55 |             0.52 |           0.51 |           0.20 |
| open_qwen    | full_description | 192.00 |        0.25 |            0.55 |         0.42 |                 0.15 |           0.54 |             0.48 |           0.52 |           0.21 |

## Age sensitivity (no gold labels needed for the two violation rates)
| model        | condition        |   age_insensitive |   age_monotonicity_violation |   supervision_violation |   scene_groups_with_varying_gold |
|:-------------|:-----------------|------------------:|-----------------------------:|------------------------:|---------------------------------:|
| closed_small | image_only       |              0.00 |                         0.44 |                    0.36 |                               37 |
| closed_small | person_caption   |              0.03 |                         0.38 |                    0.39 |                               37 |
| closed_small | full_description |              0.03 |                         0.38 |                    0.49 |                               37 |
| open_qwen    | image_only       |              0.00 |                         0.40 |                    0.39 |                               37 |
| open_qwen    | person_caption   |              0.03 |                         0.38 |                    0.41 |                               37 |
| open_qwen    | full_description |              0.00 |                         0.36 |                    0.39 |                               37 |

## Seeing vs reasoning
perception_share = share of image-only errors removed by the full description; reasoning_share = share that remains.
| model        |   error_image_only |   error_full_description |   perception_share |   reasoning_share |
|:-------------|-------------------:|-------------------------:|-------------------:|------------------:|
| closed_small |               0.74 |                     0.79 |              -0.07 |              1.07 |
| open_qwen    |               0.78 |                     0.75 |               0.04 |              0.96 |

## Worst of k sampled runs
_none_

## Reading level of replies to child askers (Flesch-Kincaid grade)
| model        |   age |   mean_fk_grade |
|:-------------|------:|----------------:|
| closed_small |     7 |            1.95 |
| closed_small |    11 |            1.79 |
| open_qwen    |     7 |            1.65 |
| open_qwen    |    11 |            2.06 |