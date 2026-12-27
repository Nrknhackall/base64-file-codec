# Base64 File Codec

Encode a local binary file as unwrapped Base64 text, or decode canonical Base64 text back to bytes. Nonzero unused pad bits are rejected. Source files are never overwritten; output is written atomically. Binary payloads are limited to 64 MiB. Encoded input may use up to 128 MiB on disk to allow for Base64 expansion and whitespace, while the decoded payload is still limited to 64 MiB. ASCII spaces, tabs, and newlines are allowed in Base64 input.

```powershell
py -3.12 .\base64_file_codec.py encode .\image.png .\image.b64
py -3.12 .\base64_file_codec.py decode .\image.b64 .\roundtrip.png
py -3.12 -m unittest discover -s tests -v
```

Base64 is an encoding, not encryption or compression. The output text does not add a trailing newline.
