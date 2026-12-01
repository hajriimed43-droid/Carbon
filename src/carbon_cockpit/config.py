"""Chemins et paramètres du projet, surchargeables par variables d'environnement (.env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.getenv("CARBON_COCKPIT_DATA_DIR", PROJECT_ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
SAMPLE_DIR = DATA_DIR / "sample"

FACTORS_FILE = Path(
    os.getenv(
        "CARBON_COCKPIT_FACTORS_FILE",
        DATA_DIR / "emission_factors" / "facteurs_emission.csv",
    )
)
SAMPLE_ACTIVITIES_FILE = SAMPLE_DIR / "activites_exemple.csv"
