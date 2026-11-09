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

data/ is not tracked by git. The archive unpacks to:

    train/                 100 labelled images
    test/                  150 unlabelled images
    train.csv              labels for the train set
    test.csv               file list for the test set
    sample_submission.csv

## Usage

    just run data/test -o submission.csv
    just evaluate
    just submit
    just test

Predictions are written as a csv with a header row:

    ID,time
    photo1.jpg,10:46

## Approach

Classical image processing only. The pipeline runs hough circle
detection, cropping and straightening, edge and line extraction,
then converts hand angles to a 12h time with a disambiguation
step. Details in docs/notes.md.

## Members

Gabriel Boroica, Hana Qi, Sotiris

## Results

to be added once we can run on the train set
