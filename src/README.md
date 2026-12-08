# src/

- `detection/` — Nesne tespiti modeli (YOLO) yukleme ve cikarim kodu.
  (`detect.py`: tek karede tespit, `--save` ile isaretli kare kaydi.)
- `tracking/` — ByteTrack tabanli (Ultralytics'e gomulu `model.track()`)
  takip ve ardisik kare dogrulama mantigi.
  (`verifier.py`: framework-bagimsiz `TemporalVerifier`; `track.py`:
  tespit+takip+dogrulama CLI'si.)
- `alert/` — Olay bildirimi, yuz bulanıklastirma, olay kaydi. (henuz bos)
- `api/` — FastAPI/WebSocket sunucusu, guvenlik paneline veri akisi. (henuz bos)
- `utils/` — Ortak yardimci fonksiyonlar (config okuma, loglama, vb.).
