# İlk model değerlendirmesi (yolov8n, ari-dasci)

> Bu belge, `configs/config.yaml`'daki "Değerlendirme planı" hedeflerine
> karşı yapılan ilk ölçümdür. Burada verilen sonuçlar gerçek egitimle
> elde edilmiştir (bkz. altta "Nasıl üretildi"); ancak tek bir veri
> kaynağına ve kontrollü olmayan bir donanıma dayanır, bu nedenle
> TÜBİTAK 2209-A önerisindeki nihai doğrulama olarak değerlendirilmemelidir.

## Özet

| | Hedef (config.yaml) | Elde edilen |
|---|---|---|
| mAP@0.5 (genel) | ≥ 0.85 | **0.903** ✅ |

Hedef aşıldı, ancak bkz. "Sınırlamalar" — bu, kontrollü okul ortamı
deneyi değil, açık bir veri setindeki val bölünmesi üzerindeki
sonuçtur.

## Model ve eğitim ayarları

- **Model:** YOLOv8n (COCO ön-eğitimli, fine-tune)
- **Veri seti:** `ari-dasci/OD-WeaponDetection` — Pistol detection (3000
  görüntü) + Knife_detection (2078 görüntü), toplam 5078 görüntü
  (bkz. `docs/dataset.md`)
- **Sınıf eşlemesi:** `pistol → firearm`, `knife → knife`
- **Bölünme:** %85 train (4317) / %15 val (761), `seed=42`
- **Epoch:** 30, **görüntü boyutu:** 384×384, **batch:** 16
- **Donanım:** CPU-only (GPU yok) — bu yüzden `yolov8n` ve 384 px
  seçildi (proje önerisindeki birincil seçim `yolov8s`'ten daha hızlı)
- **Toplam eğitim süresi:** ~3 saat 36 dakika (bir kısmı OneDrive
  senkronizasyonuyla CPU çekişmesi yüzünden yavaşladı, bkz. commit
  geçmişi)

## Sonuçlar (val bölünmesi, 761 görüntü / 872 nesne)

| Sınıf | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|
| **Genel** | 0.907 | 0.831 | **0.903** | 0.634 |
| firearm | 0.889 | 0.785 | 0.863 | 0.660 |
| knife | 0.926 | 0.878 | 0.943 | 0.608 |

Eğitim eğrisi tutarlı bir şekilde yükseldi (epoch 1: mAP50=0.457 →
epoch 30: 0.905), platoya girmeden tamamlandı; daha fazla epoch'un
sonucu bir miktar daha iyileştirebileceğine işaret eder.

Gerçek ağırlıklarla elle doğrulama: `src/detection/detect.py` ile bir
val görüntüsünde `firearm` sınıfı %93-94 güvenle doğru tespit edildi.

## Sınırlamalar — henüz ÖLÇÜLMEDİ

- **Yanlış alarm sayısı / gerçek dünya FPS'i:** Bu olçüm sadece statik
  görüntüler üzerinde; `src/tracking`'deki ardışık kare doğrulamasının
  (3-5 kare) yanlış alarmları ne kadar azalttığı, etiketli bir video
  (veya canlı kamera) olmadan ölçülemedi.
- **Uçtan uca uyarı gecikmesi:** `src/alert` + `src/api` zincirinin
  gerçek bir video akışındaki gecikmesi olçülmedi.
- **Kontrollü okul ortamı deneyi:** README'nin öngördüğü, güvenli
  maketlerle yapılan laboratuvar deneyi (bkz. "Değerlendirme planı")
  henüz yapılmadı; buradaki val seti ari-dasci'nin kendi ayırdığı
  görüntülerden oluşuyor, okul kamerası açısını/ışığını yansıtmıyor.
- **Tek veri kaynağı:** Sadece ari-dasci kullanıldı; farklı açı/mesafe/
  çözünürlükte (örn. gerçek CCTV görüntüsü) genelleme bilinmiyor.

## Nasıl üretildi (tekrarlanabilirlik)

```bash
python scripts/download_ari_dasci_dataset.py
python scripts/prepare_ari_dasci_dataset.py --val-ratio 0.15 --seed 42
python scripts/train_model.py --epochs 30 --imgsz 384 --batch 16 \
    --device cpu --model yolov8n.pt --name ari_dasci_yolov8n_v1
```

Tam epoch-bazlı metrikler: `models/runs/ari_dasci_yolov8n_v1/results.csv`
(bu klasör `.gitignore` ile versiyon kontrolüne dahil değildir).

## Önerilen sonraki adımlar

1. Etiketli bir test videosuyla (veya kontrollü laboratuvar
   kaydıyla) `src/tracking` + `src/alert` zincirinin yanlış alarm
   oranını ve gecikmesini ölçmek.
2. GPU'lu bir ortamda `yolov8s` ile (proje önerisindeki birincil
   seçim) karşılaştırmalı bir eğitim.
3. İkinci bir veri kaynağı (örn. gerçek CCTV görüntüsü) ekleyip
   genellemeyi test etmek.
