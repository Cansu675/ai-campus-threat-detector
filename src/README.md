# src/

- `detection/` — Nesne tespiti modeli (YOLO) yukleme ve cikarim kodu.
  (`detect.py`: tek karede tespit, `--save` ile isaretli kare kaydi.)
- `tracking/` — ByteTrack tabanli (Ultralytics'e gomulu `model.track()`)
  takip ve ardisik kare dogrulama mantigi.
  (`verifier.py`: framework-bagimsiz `TemporalVerifier`; `track.py`:
  tespit+takip+dogrulama CLI'si.)
- `alert/` — Olay bildirimi, yuz bulanıklastirma, olay kaydi.
  (`face_blur.py`: YuNet tabanli yuz bulaniklastirma — model
  `scripts/download_face_model.py` ile indirilir; `incident.py`:
  dogrulanmis olaylarin kaydi (`Incident`/`IncidentRecorder`);
  `monitor.py`: tespit+takip+dogrulama+kayit CLI'si. `--show` canli
  bir pencere acar; `--stream` (`--api-url` ile) her kareyi tespit
  kutulariyla panele gonderir.)
- `api/` — FastAPI/WebSocket sunucusu, guvenlik paneline veri ve
  canli video akisi. (`server.py`: `POST /events` ile olay alir,
  config.yaml'daki `dashboard_ws_path` uzerinden baglı panellere
  yayinlar; `POST /frame` ile gelen kareleri `/ws/video` uzerinden
  canli yayinlar (gecmis tutulmaz); `/` adresinde `static/index.html`
  panel sayfasini sunar. Calistirma: `uvicorn src.api.server:app`.
  `src/alert/monitor.py --api-url ... --stream` ile birlikte
  kullanilir. Panel CCTV tarzinda: kamera listesi (ileride coklu
  kamera icin yer tutucularla), video uzerinde REC/saat overlay'i,
  silah/bicak tespitinde kirmizi uyari bandi + sesli bildirim.)
- `utils/` — Ortak yardimci fonksiyonlar (config okuma, loglama, vb.).
