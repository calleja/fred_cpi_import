import yaml
from fred_cpi import paths


def config_dict(yaml_path=paths.SECRETS_YAML):
    ''' contents of secrets.yaml file:
    VM_USER: 
    VM_URL: 
    VM_PASSWORD: 
    DB_USER: 
    DB_PASSWORD: 
    HOST: 
    PORT: 
    DATABASE:  '''

    SSH_KEYS = ("VM_URL", "VM_USER", "VM_PASSWORD", "DB_USER", "DB_PASSWORD", "HOST", "PORT", "DATABASE")
    with open(yaml_path, "r") as file:
        data = yaml.safe_load(file) or {}
    return {key: data.get(key) for key in SSH_KEYS}

