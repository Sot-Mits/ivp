# IVP2026 - A raft of otters

Analogue clock face reader for the BCS2710A Image and Video Processing
course at Maastricht University (2026).

## Setup

    just venv

or use the Docker image:

    just docker-build

## Data

Get the competition data from Kaggle (needs the Kaggle CLI and
competition access):

    just download-data

First time only: get your API token at Kaggle -> Settings -> API and
save it to ~/.kaggle/access_token (or export KAGGLE_API_TOKEN).

data/ is not tracked by git. The archive unpacks to:

    train/                 100 labelled images
    test/                  150 unlabelled images
    train.csv              labels for the train set
    test.csv               file list for the test set
    submission_example.csv

## Usage

    just run data/test                 # predictions for kaggle, writes submission.csv
    just score                         # train score, no files touched
    just test

To write predictions elsewhere use the positional form, eg

    just run data/train /tmp/train_preds.csv

Predictions are written as a csv with a header row:

    ID,time
    photo1.jpg,10:46

## Approach

Classical image processing only (as required). The pipeline:

1. convert to gray and blur
2. find the clock face with hough circles, fallback to the biggest blob
3. assume the clock face is upright
4. measure the longest dark radial run per ray, the strongest runs are hands
5. longest run is the minute hand, the hour hand best fits the 30h + m/2 model

## Members

Gabriel Boroica, Hana Qi, Sotiris Mitsopoulos

## Report

compiled report in report/groupX.pdf

## Results

final train run: 0.34 average score (just score)

## Error cases

- busy or dark backgrounds break the circle detection
- faces without a strong 12 marker keep their tilt
- shadows and text become extra line candidates
