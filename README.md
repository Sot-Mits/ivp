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
    sample_submission.csv

## Usage

    just run data/test out=submission.csv
    just evaluate
    just submit
    just test

Predictions are written as a csv with a header row:

    ID,time
    photo1.jpg,10:46

## Approach

Classical image processing only. The pipeline:

1. convert to gray and blur
2. find the clock face with hough circles, fallback to the biggest blob
3. straighten the clock using the tick marks
4. extract hands with canny and hough lines, keep the longest two
5. convert hand angles to a 12h time, longest hand is the minute hand

## Members

Gabriel Boroica, Hana Qi, Sotiris

## Report

compiled report in report/groupX.pdf

## Results

final train run: 0.51 average score (just evaluate)

submitted to kaggle

## Error cases

- busy or dark backgrounds break the circle detection
- faces without a strong 12 marker keep their tilt
- shadows and text become extra line candidates
