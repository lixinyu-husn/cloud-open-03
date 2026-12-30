# Cloud Result: v52-47

- status: **failed**
- finished: 2026-12-30T03:42:08+00:00
- duration: 0.05s
- files: 1

## Files
- `job.py` (10957 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-03/cloud-open-03/results/v52-47/job.py", line 199, in <module>
    SPEC = {"domain": "software_quay", "category": "software", "base": "https://quay.io/api/v1/repository?query={q}&limit=100", "kind": "json_path", "path": "repositories", "regex": {"id": "name", "title": "name", "summary": "description", "url": "namespace"}, "fields": {}, "queries": ["ai", "ml", "data"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": "v51 400，云端重试"}
                                                                                                                                                                                                                                                                                                                                         ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```