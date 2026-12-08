"""Export EVERY sample of the stage sound banks S/S*.BIN at its real playback rate -> work/audio/vab2/Sxx_nn.wav
(+ index.json: bank, sample, rate, seconds, programs/tones that use it).

A VAB = header (programs, tones, sample sizes) + a separate sample body item in the same pack. Playback rate of a
tone keyed at note K: 44100 * 2^((K - center)/12 + fine/1536) Hz; this game keys every tone at its min note
(min = max), e.g. center 84, key 60 -> 11,025 Hz. (The first export, 2026-12-07, assumed 22,050 Hz: double speed.)
  python -I tools/vabx.py
"""
import glob
import json
import os
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import walk
from vag import decode_block

OUT = "work/audio/vab2"


def main():
    os.makedirs(OUT, exist_ok=True)
    index = []
    for p in sorted(glob.glob("work/disc/S/*.BIN")):
        bank = os.path.basename(p)[:3]
        raw = open(p, "rb").read()
        L = []
        walk(raw, p, out=L)
        cnt = struct.unpack_from("<I", raw)[0]
        offs = list(struct.unpack_from(f"<{cnt}I", raw, 4)) + [len(raw)]
        items = [raw[offs[i]:offs[i + 1]] for i in range(cnt)]
        for _, k, d in L:
            if k != "VAB":
                continue
            nprog, ntones, nvags = struct.unpack_from("<HHH", d, 0x12)
            tones = {}
            for pr in range(nprog):
                for t in range(16):
                    o = 0x20 + 0x800 + (pr * 16 + t) * 0x20
                    _, _, _, _, center, fine, mn, mx = struct.unpack_from("<8B", d, o)
                    vag = struct.unpack_from("<H", d, o + 0x16)[0]
                    if vag:
                        rate = 44100 * 2 ** ((mn - center) / 12 + fine / 1536)
                        tones.setdefault(vag, []).append((pr, t, round(rate)))
            hdr = 0x20 + 0x800 + nprog * 16 * 0x20
            sizes = [struct.unpack_from("<H", d, hdr + 2 * i)[0] * 8 for i in range(1, nvags + 1)]
            body = [it for it in items if abs(len(it) - sum(sizes)) < 64]
            if not body:
                print(p, "no sample body")
                continue
            pos = 0
            for i, s in enumerate(sizes):
                blk = body[0][pos:pos + s]
                pos += s
                pcm, s1, s2 = [], 0, 0
                for j in range(0, len(blk) - 15, 16):
                    s1, s2 = decode_block(blk[j:j + 16], s1, s2, pcm)
                use = tones.get(i + 1, [])
                rate = use[0][2] if use else 11025
                if rate < 5000:          # instrument tones keyed over a range (music): rate is meaningless; any speech
                    rate = 11025         # in them would be at the voices' rate
                name = f"{bank}_{i:02d}"
                w = wave.open(f"{OUT}/{name}.wav", "wb")
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(struct.pack(f"<{len(pcm)}h", *[max(-32768, min(32767, v)) for v in pcm]))
                w.close()
                index.append({"name": name, "bank": bank, "vag": i + 1, "rate": rate, "sec": round(len(pcm) / rate, 2),
                              "tones": use, "rates": sorted({u[2] for u in use})})
    json.dump(index, open(f"{OUT}/index.json", "w"), indent=0)
    print(len(index), "samples")


if __name__ == "__main__":
    main()
