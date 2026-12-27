import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import base64_file_codec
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
    def test_nonzero_base64_pad_bits_rejected(self):
        for value in (b"Zh==",b"Zm9="):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError,"canonical Base64"):
                decode(value)
    def test_file_decode_rejects_noncanonical_input_without_replacing_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"input.b64"; dest=Path(tmp)/"output.bin"
            src.write_bytes(b"Zh=="); dest.write_bytes(b"keep")
            with self.assertRaisesRegex(ValueError,"canonical Base64"):
                convert_file(src,dest,"decode")
            self.assertEqual(dest.read_bytes(),b"keep")
    def test_maximum_binary_payload_round_trips_through_file_codec(self):
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
            base64_file_codec, MAX_BYTES=3, MAX_ENCODED_BYTES=4, MAX_DECODE_INPUT_BYTES=6
        ):
            source=Path(tmp)/"binary"; encoded=Path(tmp)/"encoded"; decoded=Path(tmp)/"decoded"
            source.write_bytes(b"abc")
            convert_file(source,encoded,"encode")
            self.assertEqual(encoded.read_bytes(),base64.b64encode(b"abc"))
            convert_file(encoded,decoded,"decode")
            self.assertEqual(decoded.read_bytes(),b"abc")
    def test_decoded_payload_limit_is_enforced(self):
        with patch.multiple(base64_file_codec, MAX_BYTES=3, MAX_ENCODED_BYTES=4, MAX_DECODE_INPUT_BYTES=8):
            with self.assertRaisesRegex(ValueError,"64 MiB limit"):
                decode(base64.b64encode(b"abcd"))
    def test_encoded_input_raw_size_is_bounded(self):
        with patch.multiple(base64_file_codec, MAX_BYTES=3, MAX_ENCODED_BYTES=4, MAX_DECODE_INPUT_BYTES=6):
            with self.assertRaisesRegex(ValueError,"128 MiB limit"):
                decode(b" "*7)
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
