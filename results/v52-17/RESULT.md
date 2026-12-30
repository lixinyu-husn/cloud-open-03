# Cloud Result: v52-17

- status: **failed**
- finished: 2026-12-30T03:30:50+00:00
- duration: 0.05s
- files: 1

## Files
- `job.py` (10828 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-03/cloud-open-03/results/v52-17/job.py", line 199, in <module>
    SPEC = {"domain": "news_nyt", "category": "text", "base": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "kind": "xml_item", "path": "", "regex": "", "fields": {}, "queries": ["world"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                              ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```