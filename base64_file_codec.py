"""Encode/decode local files as strict Base64 with bounded input size."""
from __future__ import annotations
import argparse
import base64
import binascii
import os
from pathlib import Path
import tempfile

MAX_BYTES=64*1024*1024
MAX_ENCODED_BYTES=4*((MAX_BYTES+2)//3)
MAX_DECODE_INPUT_BYTES=2*MAX_BYTES
WHITESPACE=b" \t\r\n"
def encode(data:bytes)->bytes:
    if len(data)>MAX_BYTES: raise ValueError("binary input exceeds 64 MiB limit")
    return base64.b64encode(data)
def decode(data:bytes)->bytes:
    if len(data)>MAX_DECODE_INPUT_BYTES: raise ValueError("encoded input exceeds 128 MiB limit")
    compact=data.translate(None,WHITESPACE)
    if len(compact)>MAX_ENCODED_BYTES: raise ValueError("decoded payload exceeds 64 MiB limit")
    try: result=base64.b64decode(compact,validate=True)
    except (binascii.Error,ValueError) as exc: raise ValueError("input is not valid Base64") from exc
    if base64.b64encode(result)!=compact: raise ValueError("input is not canonical Base64")
    if len(result)>MAX_BYTES: raise ValueError("decoded payload exceeds 64 MiB limit")
    return result

def convert_file(source:Path,destination:Path,mode:str)->None:
    if source.resolve()==destination.resolve(): raise ValueError("source and destination must be different paths")
    if mode not in {"encode","decode"}: raise ValueError("mode must be encode or decode")
    size=source.stat().st_size
    limit=MAX_BYTES if mode=="encode" else MAX_DECODE_INPUT_BYTES
    if size>limit: raise ValueError(f"input exceeds {limit//(1024*1024)} MiB limit")
    data=source.read_bytes(); result=encode(data) if mode=="encode" else decode(data)
    destination.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix=destination.name+".",suffix=".tmp",dir=destination.parent)
    try:
        with os.fdopen(fd,"wb") as stream: stream.write(result)
        os.replace(temp,destination)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def main():
    parser=argparse.ArgumentParser(description="Encode binary files to Base64 or decode Base64 text to bytes.")
    parser.add_argument("mode",choices=("encode","decode")); parser.add_argument("source",type=Path); parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    try: convert_file(args.source,args.destination,args.mode)
    except (OSError,ValueError) as exc: print(f"error: {exc}"); return 2
    print(f"Wrote {args.destination}"); return 0

if __name__=="__main__": raise SystemExit(main())
