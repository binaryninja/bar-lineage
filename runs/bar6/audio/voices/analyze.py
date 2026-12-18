import librosa, numpy as np, sys, glob
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else "*/preview*.mp3")):
    y, sr = librosa.load(f, sr=22050)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=500, sr=sr)
    f0 = f0[vf]
    rms = librosa.feature.rms(y=y)[0]
    voiced_frac = (rms > 0.02).mean()
    print(f"{f:28s} dur={len(y)/sr:5.1f}s f0med={np.nanmedian(f0):6.1f}Hz f0range(10-90)={np.nanpercentile(f0,10):5.0f}-{np.nanpercentile(f0,90):5.0f} active={voiced_frac:.2f}")
