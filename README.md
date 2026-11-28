# Base64 File Codec

Encode a local binary file as unwrapped Base64 text, or decode Base64 text back to bytes. Source files are never overwritten; output is written atomically. Input is limited to 64 MiB. ASCII spaces, tabs, and newlines are allowed in Base64 input.

```powershell
py -3.12 .\base64_file_codec.py encode .\image.png .\image.b64
py -3.12 .\base64_file_codec.py decode .\image.b64 .\roundtrip.png
py -3.12 -m unittest discover -s tests -v
```

Base64 is an encoding, not encryption or compression. The output text does not add a trailing newline.
