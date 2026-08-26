def get_storage_quota(drive) -> dict:
    quota = drive.about().get(fields="storageQuota,user(emailAddress)").execute()
    storage = quota.get("storageQuota", {})
    limit = int(storage.get("limit", 0) or 0)
    usage = int(storage.get("usage", 0) or 0)
    return {
        "email": quota.get("user", {}).get("emailAddress", ""),
        "limit_bytes": limit,
        "usage_bytes": usage,
        "free_bytes": max(limit - usage, 0) if limit else 0,
        "percent_used": round(usage / limit * 100, 1) if limit else None,
        "limit_gb": round(limit / 1_073_741_824, 2),
        "usage_gb": round(usage / 1_073_741_824, 2),
    }

