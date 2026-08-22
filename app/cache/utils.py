import hashlib
import json


def build_filter_cache_key(prefix: str, filter_data: dict) -> str:
    clean_filters = {k: v for k, v in filter_data.items() if v is not None}

    sorted_json = json.dumps(clean_filters, sort_keys=True, default=str)

    hash_str = hashlib.md5(sorted_json.encode()).hexdigest()

    return f"{prefix}:{hash_str}"
