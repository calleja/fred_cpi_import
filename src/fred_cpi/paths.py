"""Single source of truth for project-level locations (secrets, env file, DuckDB file).

Imported by: basic_get_requests (env file, checkpoint), fetch_credentials and db_connector
(secrets.yaml), data_store_classes (DuckDB file), main (DuckDB file).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# src/vori_api/paths.py -> parents[0] = vori_api, [1] = src, [2] = project root (editable install).
# A non-editable install puts the code in site-packages, where parents[2] is wrong, so set VORI_HOME there.
# VORI_HOME must come from the real environment (it is needed to find the .env file itself).
PROJECT_ROOT = Path(os.environ.get("VORI_HOME", Path(__file__).resolve().parents[2]))

SECRETS_DIR = PROJECT_ROOT / "secrets"
ENV_FILE = SECRETS_DIR / ".env"             # VORI_API_KEY and per-machine settings (VORI_DB_PATH, VORI_CHECKPOINT_FILE)
SECRETS_YAML = SECRETS_DIR / "secrets.yaml"  # VM / MySQL credentials

# Load the per-machine .env HERE, before any VORI_* variable is read below. Variables already set in the real
# environment (systemd, cron, shell) win over the file.
load_dotenv(ENV_FILE)

# Default keeps the original location (~/vori_trans.db). Set VORI_DB_PATH (absolute path, parent folder must exist)
# in secrets/.env or the real environment to relocate it, e.g. on the droplet.
# DB_PATH = Path(os.environ.get("VORI_DB_PATH", Path.home() / "vori_trans.db"))
