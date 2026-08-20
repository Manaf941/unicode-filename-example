# unicode-filename-example
Example repository with a unicode filename: 🫪.py

A toy Flask app with intentionally vulnerable endpoints (SQL injection and
OS command injection), used to test whether a security scanner correctly
handles source files with unicode filenames.

Run:

```
pip install flask
python "🫪.py"
```

Endpoints:
- `GET /user?username=alice` — SQL injection sink
- `GET /ping?host=127.0.0.1` — OS command injection sink
