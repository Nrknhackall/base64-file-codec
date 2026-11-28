import base64
import tempfile
import unittest
from pathlib import Path
from base64_file_codec import convert_file, decode, encode

class CodecTests(unittest.TestCase):
    def test_binary_round_trip(self):
        data=bytes(range(256)); self.assertEqual(decode(encode(data)),data)
    def test_empty_round_trip(self): self.assertEqual(decode(encode(b"")),b"")
    def test_known_encoding(self): self.assertEqual(encode(b"hello"),b"aGVsbG8=")
    def test_whitespace_accepted(self): self.assertEqual(decode(b"aGVs\r\nbG8=\n"),b"hello")
    def test_invalid_char_rejected(self):
        with self.assertRaisesRegex(ValueError,"valid Base64"): decode(b"abc!")
    def test_invalid_padding_rejected(self):
        with self.assertRaises(ValueError): decode(b"a===")
    def test_source_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"bin"; dest=Path(tmp)/"b64"; original=b"\x00\x01\xff"; src.write_bytes(original); convert_file(src,dest,"encode"); self.assertEqual(src.read_bytes(),original); self.assertEqual(dest.read_bytes(),base64.b64encode(original))
    def test_file_decode_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"text.b64"; out=Path(tmp)/"decoded.bin"; src.write_bytes(b"AQID\n"); convert_file(src,out,"decode"); self.assertEqual(out.read_bytes(),b"\x01\x02\x03")
    def test_same_path_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"same"; p.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError,"different paths"): convert_file(p,p,"encode")
    def test_invalid_mode_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"in"; p.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError,"mode must"): convert_file(p,Path(tmp)/"out","other")

if __name__=="__main__": unittest.main()
