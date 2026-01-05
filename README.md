# Props AI

Props AI is a Flask-based web application that applies regression models to NBA player statistics to generate basic performance predictions.

## Overview
The application dynamically pulls player game data at runtime and applies pre-trained scikit-learn regression models to estimate outcomes based on recent performance trends.

This project was built as an exploratory machine learning application focused on:
- Data ingestion
- Model application
- Backend logic
- Web-based interaction

## Tech Stack
- Python
- Flask
- scikit-learn
- SQLite
- HTML / CSS / JavaScript

## Data & Models
To keep the repository lightweight and secure:
- Large datasets are **pulled dynamically at runtime**
- Trained model artifacts and raw data files are **excluded from version control**
- The `.gitignore` reflects this design choice

## API Status
Some endpoints in this project are no longer actively maintained and may not reflect the current data structure.

The repository is provided for **code structure and logic reference**, not as a production-ready service.

## Notes
This project is no longer under active development but is included as a learning-focused example of applying machine learning models within a web application.
