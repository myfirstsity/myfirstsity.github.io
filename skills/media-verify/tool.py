#!/usr/bin/env python3
"""Проверка медиафайла: размер, sha256, размеры PNG/JPEG, дубль по хэшу.
tool.py check file [known_hashes.txt] | --selftest"""
import sys,hashlib,pathlib,struct
def dims(data):
    if data[:8]==b"\x89PNG\r\n\x1a\n": return struct.unpack(">II",data[16:24])
    if data[:2]==b"\xff\xd8":
        i=2
        while i<len(data)-9:
            if data[i]!=0xFF: i+=1; continue
            m=data[i+1]
            if m in (0xC0,0xC2): return struct.unpack(">HH",data[i+5:i+9])[::-1]
            i+=2+struct.unpack(">H",data[i+2:i+4])[0]
    return None
def check(path):
    data=pathlib.Path(path).read_bytes(); return len(data),hashlib.sha256(data).hexdigest(),dims(data)
if __name__=="__main__":
    if "--selftest" in sys.argv:
        import tempfile,zlib
        # минимальный PNG 2x3
        def chunk(t,d): c=t+d; return struct.pack(">I",len(d))+c+struct.pack(">I",zlib.crc32(c)&0xffffffff)
        png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",2,3,8,2,0,0,0))+chunk(b"IEND",b"")
        p=tempfile.mktemp(suffix=".png"); pathlib.Path(p).write_bytes(png)
        n,h,d=check(p); assert d==(2,3) and len(h)==64; print(f"selftest OK png={d} sha256={h[:12]}"); raise SystemExit
    n,h,d=check(sys.argv[2]); print(f"bytes={n} dims={d} sha256={h}")
    if len(sys.argv)>3 and h in pathlib.Path(sys.argv[3]).read_text(): print("ДУБЛЬ по хэшу")
