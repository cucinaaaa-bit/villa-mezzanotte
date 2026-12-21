#!/usr/bin/env python3
"""Genera la narrazione cinematografica noir in Italiano con DiegoNeural (Edge Neural TTS), assemblando paragrafi con pause calibrate."""
import asyncio, pathlib, subprocess, tempfile
import edge_tts

ROOT = pathlib.Path(__file__).resolve().parent.parent

SEGMENTS = [
    ("Signore e signori... benvenuti a Villa Mezzanotte.", "-10%", "-8Hz", 0.9),
    ("È la notte del trentuno dicembre. Una bufera di neve ha isolato la casa: le strade sono chiuse, i telefoni sono muti... e in salone l'enorme albero di Natale è ancora acceso, carico di palline di vetro rosso che, alla luce del camino, sembrano gocce di sangue.", "-7%", "-6Hz", 1.0),
    ("Il padrone di casa, Lorenzo Conti — ex enologo, e collezionista dei segreti più sporchi di ciascuno di voi — vi ha convocati tutti qui per l'ultimo brindisi dell'anno.", "-7%", "-6Hz", 0.7),
    ("Una vecchia leggenda racconta che chiunque muoia tra queste mura prima dell'Epifania... resti intrappolato a fissare i vivi, nascosto tra i rami dell'albero.", "-10%", "-8Hz", 1.1),
    ("Alle ventitré e quattordici, qualcuno stacca il quadro elettrico in lavanderia. La casa sprofonda nel buio assoluto per due minuti... mentre nell'oscurità continua a suonare soltanto il vecchio carillon dell'albero.", "-8%", "-6Hz", 0.9),
    ("Quando alle ventitré e sedici torna la luce... Lorenzo è riverso sul divano del salone, con il calice ancora stretto in mano, e le labbra livide.", "-11%", "-8Hz", 1.1),
    ("Per tutta la sera vi siete mossi tra Salone, Cucina, Bagno, Terrazzo e Lavanderia. Ed è proprio in queste cinque stanze che sono rimaste le prove.", "-6%", "-5Hz", 0.8),
    ("Tutti pensano che il veleno sia stato versato durante il blackout... Sbagliano.", "-12%", "-9Hz", 0.9),
    ("Tra voi, seduti a questa tavola, ci sono un Assassino... e un Complice consapevole. Avete tempo fino a mezzanotte per smascherarli... prima dell'ultimo brindisi.", "-10%", "-8Hz", 0.5),
]

async def synth_all(voice: str, out_mp3: pathlib.Path):
    import wave, struct
    with tempfile.TemporaryDirectory() as td:
        td_path = pathlib.Path(td)
        pcm_chunks = []
        sample_rate = 24000
        for idx, (txt, rate, pitch, pause_s) in enumerate(SEGMENTS):
            seg_mp3 = td_path / f"seg_{idx}.mp3"
            seg_wav = td_path / f"seg_{idx}.wav"
            comm = edge_tts.Communicate(txt, voice=voice, rate=rate, pitch=pitch)
            await comm.save(str(seg_mp3))
            subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{sample_rate}", "-c", "1", str(seg_mp3), str(seg_wav)], check=True)
            with wave.open(str(seg_wav), "rb") as wf:
                frames = wf.readframes(wf.getnframes())
                pcm_chunks.append(frames)
            # Add dramatic silence between paragraphs
            silence_samples = int(sample_rate * pause_s)
            pcm_chunks.append(b"\x00\x00" * silence_samples)

        full_wav = td_path / "full.wav"
        with wave.open(str(full_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(b"".join(pcm_chunks))

        out_m4a = out_mp3.with_suffix(".m4a")
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(full_wav), str(out_m4a)], check=True)
        print("Creato:", out_m4a, out_m4a.stat().st_size, "bytes")

async def main():
    await synth_all("it-IT-DiegoNeural", ROOT / "docs" / "intro.m4a")
    await synth_all("it-IT-IsabellaNeural", ROOT / "docs" / "intro_f.m4a")

if __name__ == "__main__":
    asyncio.run(main())
